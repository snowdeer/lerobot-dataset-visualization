# Data Model: LeRobot Dataset Visualization

**Phase**: 1 | **Date**: 2026-06-14 | **Research**: [research.md](research.md)

---

## 엔티티 목록

### 1. `LocalDataset`

로컬 `backend/datasets/` 디렉토리에 저장된 LeRobot 데이터셋.

| 필드 | 타입 | 출처 | 설명 |
|------|------|------|------|
| `name` | string | 디렉토리 이름 | 데이터셋 식별자 (e.g. `lerobot/so100_strawberry_grape`) |
| `episode_count` | int | `meta/info.json → total_episodes` | 총 에피소드 수 |
| `fps` | float | `meta/info.json → fps` | 초당 프레임 수 |
| `robot_type` | string | `meta/info.json → robot_type` | 로봇 종류 (e.g. `so100`) |
| `camera_keys` | string[] | `meta/info.json → features` 에서 `dtype == "video"` 인 키들 | 사용 가능한 카메라 목록 |
| `action_dim` | int | `meta/info.json → features.action.shape[0]` | action 벡터 차원 수 |
| `action_names` | string[] \| null | `meta/info.json → features.action.names` | 각 action 차원 이름 |
| `state_dim` | int | `meta/info.json → features.observation.state.shape[0]` | state 벡터 차원 수 |
| `state_names` | string[] \| null | `meta/info.json → features.observation.state.names` | 각 state 차원 이름 |
| `chunks_size` | int | `meta/info.json → chunks_size` | 청크당 에피소드 수 (파일 경로 계산에 사용) |

**파일 경로 규칙**:
```
parquet: {dataset_root}/data/chunk-{episode_index // chunks_size:03d}/episode_{episode_index:06d}.parquet
video:   {dataset_root}/videos/chunk-{episode_index // chunks_size:03d}/{camera_key}/episode_{episode_index:06d}.mp4
```

---

### 2. `Episode`

데이터셋 내의 단일 로봇 동작 기록. `meta/episodes.jsonl`의 각 줄에서 파싱.

| 필드 | 타입 | 출처 | 설명 |
|------|------|------|------|
| `episode_index` | int | `episodes.jsonl → episode_index` | 에피소드 고유 번호 (0-based) |
| `length` | int | `episodes.jsonl → length` | 에피소드 총 프레임 수 |
| `tasks` | string[] | `episodes.jsonl → tasks` | 에피소드 태스크 설명 |
| `duration_sec` | float | `length / dataset.fps` | 에피소드 재생 시간 (초) |

---

### 3. `SensorData`

에피소드 parquet 파일에서 읽은 시계열 수치 데이터. API 응답 전용 객체.

| 필드 | 타입 | 출처 | 설명 |
|------|------|------|------|
| `fps` | float | 데이터셋 메타 | 초당 프레임 수 |
| `total_frames` | int | parquet 행 수 | 전체 프레임 수 |
| `timestamps` | float[] | parquet `timestamp` 컬럼 | 각 프레임의 타임스탬프 (초) |
| `action` | `SeriesBatch` | parquet `action` 컬럼 | action 시계열 데이터 |
| `observation_state` | `SeriesBatch` | parquet `observation.state` 컬럼 | 상태 시계열 데이터 |

#### `SeriesBatch` (중첩 타입)

| 필드 | 타입 | 설명 |
|------|------|------|
| `names` | string[] | 각 차원의 이름 (없으면 `["dim_0", "dim_1", ...]`) |
| `data` | float[][] | shape `[n_dims][n_frames]` — 차원별 시계열 배열 |

**전치 이유**: ECharts 시리즈 1개 = 1개 차원의 전체 프레임 데이터 → 차원 우선 정렬이 효율적.

---

### 4. `HuggingFaceDataset`

HuggingFace Hub에 공개된 LeRobot 데이터셋. API 응답 전용.

| 필드 | 타입 | 출처 | 설명 |
|------|------|------|------|
| `id` | string | HF Hub API | `{author}/{dataset_name}` 형태 repo ID |
| `author` | string | HF Hub API | 데이터셋 작성자 |
| `downloads` | int \| null | HF Hub API | 총 다운로드 수 |
| `created_at` | string \| null | HF Hub API | 생성일 (ISO 8601) |

---

### 5. `DownloadJob`

다운로드 작업 상태. 백엔드 인메모리 (`dict[str, DownloadJob]`).

| 필드 | 타입 | 설명 |
|------|------|------|
| `job_id` | string (UUID4) | 작업 고유 ID |
| `repo_id` | string | 다운로드 대상 HF repo ID |
| `status` | enum | `pending` · `downloading` · `complete` · `error` |
| `progress` | float (0.0–1.0) | 다운로드 진행률 |
| `error` | string \| null | 오류 시 메시지 |

---

## 엔티티 관계

```
LocalDataset  ──1:N──  Episode
                          │
                          └── (episode_index) → SensorData (parquet 읽기)
                          └── (episode_index + camera_key) → Video file (mp4)

HuggingFaceDataset  ──(다운로드)──→  LocalDataset 생성
DownloadJob  ──(추적)──→  HuggingFaceDataset 다운로드 작업
```

---

## 프론트엔드 Pinia 스토어 상태

```typescript
// stores/appStore.ts
interface AppState {
  // 로컬 데이터셋
  localDatasets: LocalDatasetSummary[]   // 사이드바 목록
  selectedDataset: LocalDatasetInfo | null

  // 에피소드
  episodes: EpisodeSummary[]
  selectedEpisode: EpisodeSummary | null

  // 시각화
  sensorData: SensorData | null
  isPlaying: boolean
  currentTime: number                    // 현재 재생 위치 (초)

  // 다운로드
  downloadJobs: Record<string, DownloadJob>
}
```
