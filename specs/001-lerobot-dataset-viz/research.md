# Research: LeRobot Dataset Visualization

**Phase**: 0 | **Date**: 2026-06-14 | **Plan**: [plan.md](plan.md)

---

## 1. LeRobot Dataset v3.0 파일 구조

**Decision**: `meta/info.json`을 직접 파싱하여 데이터셋 메타데이터 획득.
에피소드 목록은 `meta/episodes.jsonl` (줄당 JSON 1개). 파일 경로는 `info.json`의
`data_path` / `video_path` 템플릿 문자열로 구성.

**디렉토리 레이아웃**:

```
{dataset_root}/
├── meta/
│   ├── info.json           # fps, features, 경로 템플릿, 통계 등
│   ├── episodes.jsonl      # 에피소드별 메타데이터 (index, length, tasks)
│   └── stats.json          # 컬럼별 mean/std/min/max
├── data/
│   └── chunk-{NNN}/
│       ├── episode_{NNNNNN}.parquet
│       └── ...
└── videos/
    └── chunk-{NNN}/
        └── {camera_key}/
            ├── episode_{NNNNNN}.mp4
            └── ...
```

**`meta/info.json` 주요 필드**:

```json
{
  "codebase_version": "v3.0",
  "fps": 30,
  "data_path": "data/chunk-{episode_chunk:03d}/episode_{episode_index:06d}.parquet",
  "video_path": "videos/chunk-{episode_chunk:03d}/{video_key}/episode_{episode_index:06d}.mp4",
  "features": {
    "action":            { "dtype": "float32", "shape": [6], "names": ["joint_0", ..., "joint_5"] },
    "observation.state": { "dtype": "float32", "shape": [6], "names": ["joint_0", ..., "joint_5"] },
    "observation.images.top": { "dtype": "video", "shape": [480, 640, 3] },
    "timestamp":         { "dtype": "float32", "shape": [1] },
    "frame_index":       { "dtype": "int64",   "shape": [1] },
    "episode_index":     { "dtype": "int64",   "shape": [1] },
    "next.done":         { "dtype": "bool",    "shape": [1] },
    "index":             { "dtype": "int64",   "shape": [1] }
  },
  "total_episodes": 50,
  "chunks_size": 1000,
  "robot_type": "so100"
}
```

**청크 인덱스 계산**: `episode_chunk = episode_index // chunks_size`

**`meta/episodes.jsonl` 예시**:
```jsonl
{"episode_index": 0, "tasks": ["Put bottle on plate."], "length": 300}
{"episode_index": 1, "tasks": ["Put bottle on plate."], "length": 285}
```

**Alternatives considered**:
- `LeRobotDataset` 클래스 직접 사용 → 전체 데이터셋을 메모리에 로드하는 구조라 API 서빙에 부적합
- `datasets` 허깅페이스 라이브러리 → 불필요한 의존성 추가

---

## 2. Parquet 센서 데이터 읽기

**Decision**: `pyarrow.parquet.read_table()` — 필요한 컬럼만 선택하여 읽기.

**읽기 대상 컬럼**: `timestamp`, `action`, `observation.state`
(이미지 컬럼은 parquet에 존재하지 않음 — v3.0에서는 비디오 파일로 분리됨)

**컬럼 타입**:
- `timestamp`: `float32` scalar → Python `float` 리스트
- `action`: `FixedSizeList<float32>` 또는 `List<float32>` → Python `list[list[float]]`
- `observation.state`: 동일

**변환 전략**: 프론트엔드 ECharts에서 차트 시리즈별로 데이터를 필요로 하므로,
`[n_frames][n_dims]` 형태를 `[n_dims][n_frames]` 으로 전치하여 반환.

```python
import pyarrow.parquet as pq

table = pq.read_table(path, columns=["timestamp", "action", "observation.state"])
timestamps = table["timestamp"].to_pylist()
action_rows = table["action"].to_pylist()          # [[f0_d0,f0_d1,...], [f1_d0,...], ...]
action_cols = list(map(list, zip(*action_rows)))   # [[d0_f0,d0_f1,...], [d1_f0,...], ...]
```

**Alternatives considered**:
- pandas `read_parquet` → pandas 의존성 추가, FixedSizeList 처리 동일
- lerobot dataset 로딩 → 전체 에피소드를 torch Tensor로 변환, JSON 직렬화 비효율

---

## 3. 비디오 스트리밍

**Decision**: FastAPI `FileResponse` (Range 요청 자동 지원) — mp4 파일을 직접 서빙.

브라우저 `<video>` 엘리먼트는 Range 요청(`Range: bytes=X-Y`)으로 임의 위치 탐색을 한다.
FastAPI의 `FileResponse`는 `Accept-Ranges` 헤더와 206 Partial Content를 자동 처리한다.

```python
from fastapi.responses import FileResponse

@router.get("/video/{dataset}/{episode}/{camera}")
async def get_video(dataset: str, episode: int, camera: str):
    path = resolve_video_path(dataset, episode, camera)
    return FileResponse(path, media_type="video/mp4")
```

프론트엔드에서는 `<video :src="videoUrl" controls>` 로 직접 연결. URL은
`/api/video/{dataset}/{episode}/{camera}` 형태.

**Alternatives considered**:
- `StaticFiles` 마운트 → 경로 보안 제어 어려움 (데이터셋 이름에 `/` 포함 가능)
- ffmpeg 트랜스코딩 → 불필요한 복잡도 추가

---

## 4. HuggingFace Hub 데이터셋 목록

**Decision**: `huggingface_hub.list_datasets(filter="lerobot")` API 사용.

```python
from huggingface_hub import list_datasets

def search_lerobot_datasets(search: str = "", limit: int = 50):
    datasets = list(list_datasets(filter="lerobot", search=search, limit=limit))
    return [{"id": d.id, "author": d.author, "downloads": d.downloads} for d in datasets]
```

결과는 응답 시 캐싱(in-memory TTL 5분)하여 중복 API 호출 방지.

**Alternatives considered**:
- HF Hub HTTP API 직접 호출 → `huggingface_hub` 라이브러리가 이미 래퍼 제공
- 웹 스크래핑 → 불안정

---

## 5. 다운로드 진행 상태 관리

**Decision**: FastAPI `BackgroundTasks` + 인메모리 딕셔너리 (`job_id → DownloadState`).

```python
jobs: dict[str, DownloadState] = {}

@router.post("/download")
async def start_download(body: DownloadRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid4())
    jobs[job_id] = DownloadState(status="pending")
    background_tasks.add_task(run_download, job_id, body.repo_id)
    return {"job_id": job_id}
```

다운로드는 `huggingface_hub.snapshot_download()` 사용 (lerobot 공식 다운로드 방식).
`tqdm` 콜백으로 진행률 추적.

프론트엔드는 2초 폴링으로 `/api/download/{job_id}/status` 조회.

**Alternatives considered**:
- WebSocket 푸시 → 더 복잡, PoC에서는 폴링으로 충분
- Celery + Redis → PoC 과잉 설계

---

## 6. 프론트엔드 차트 라이브러리

**Decision**: Apache ECharts + `vue-echarts` 래퍼.

- `markLine`으로 현재 재생 위치 수직선 표시
- `dataZoom`으로 시간 축 줌/팬
- 수만 개 포인트도 WebGL 렌더링으로 처리 (`echarts-gl` 옵션 있음)
- Vue 3 + TypeScript 공식 지원

**Alternatives considered**:
- Chart.js / vue-chartjs → 대용량 데이터 렌더링 성능 ECharts 대비 낮음
- D3.js → 저수준, 구현 비용 과다
- Plotly → 번들 크기 크고 Vue 바인딩 비공식

---

## 7. 재생 동기화 전략

**Decision**: `requestAnimationFrame` 루프에서 `video.currentTime` 읽어 ECharts `markLine` 업데이트.

```typescript
function startSyncLoop(video: HTMLVideoElement, chart: ECharts) {
  const tick = () => {
    chart.setOption({ series: [{ markLine: { data: [{ xAxis: video.currentTime }] } }] })
    if (!video.paused && !video.ended) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
```

차트 클릭 시 `video.currentTime = clickedTimestamp` 로 탐색.
다중 카메라의 경우 모든 `<video>` 엘리먼트에 동일한 `currentTime` 설정.

**Alternatives considered**:
- `timeupdate` 이벤트 → ~4Hz 발화, 차트 업데이트 부드럽지 않음
- 별도 타이머 → 비디오와 드리프트 발생 가능

---

## 8. 프론트엔드 UX 스켈레톤

```
┌─────────────────────────────────────────────────────────────┐
│  [사이드바 280px]        │  [메인 콘텐츠 flex-1]            │
│                          │                                   │
│  ● 로컬 데이터셋 목록    │  [데이터셋 미선택]               │
│    ─────────────         │    → WelcomeView (안내 메시지)   │
│    □ dataset_a           │                                   │
│    □ dataset_b           │  [데이터셋 선택, 에피소드 미선택]│
│    □ dataset_c           │    → EpisodeListView              │
│                          │    (에피소드 번호 · 길이 · task)  │
│  ─────────────           │                                   │
│  [HF 다운로드 버튼]      │  [에피소드 선택]                 │
│    → DownloadPanel       │    → VisualizationView           │
│      (검색·목록·진행)    │    ┌────────────────────────┐    │
│                          │    │ VideoGrid              │    │
│                          │    │ [cam0] [cam1] [cam2]   │    │
│                          │    ├────────────────────────┤    │
│                          │    │ SensorChart (action)   │    │
│                          │    │ SensorChart (obs.state)│    │
│                          │    ├────────────────────────┤    │
│                          │    │ ▶ Play │ ⏸ Pause │ ⏹  │    │
│                          │    │ ════════●══════════    │    │
│                          │    └────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

**레이아웃 원칙**:
- 전체 너비 `100vw`, 사이드바 `280px` 고정, 메인 `flex: 1`
- VisualizationView: 비디오 영역 위 → 차트 영역 아래 → 컨트롤 최하단
- 카메라 여러 개: `flex-wrap` 그리드, 각 비디오 `max-height: 240px`
- action·observation.state 차트: 별도 `<SensorChart>` 컴포넌트 2개 수직 배치

---

## 9. 의존성 목록

### Backend (`pyproject.toml`)
```toml
[project]
dependencies = [
  "fastapi>=0.115",
  "uvicorn[standard]>=0.30",
  "pyarrow>=16",
  "huggingface-hub>=0.24",
  "lerobot>=0.1",
  "python-multipart>=0.0.9",
]
```

### Frontend (`package.json`)
```json
{
  "dependencies": {
    "vue": "^3.4",
    "vue-router": "^4.3",
    "pinia": "^2.1",
    "echarts": "^5.5",
    "vue-echarts": "^7.0",
    "axios": "^1.7"
  },
  "devDependencies": {
    "vite": "^5.3",
    "@vitejs/plugin-vue": "^5.0",
    "typescript": "^5.5",
    "vue-tsc": "^2.0"
  }
}
```
