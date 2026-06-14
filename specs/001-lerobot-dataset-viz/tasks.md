---
description: "LeRobot Dataset Visualization 구현 태스크 목록"
---

# Tasks: LeRobot Dataset Visualization

**Input**: `specs/001-lerobot-dataset-viz/` 의 설계 문서들

**Prerequisites**: plan.md ✅ spec.md ✅ research.md ✅ data-model.md ✅ contracts/api.md ✅

**Tests**: 명시적으로 요청되지 않아 테스트 태스크는 포함하지 않음.

**Organization**: US1(로컬 탐색) → US2(시각화) → US3(HF 다운로드) 우선순위 순.

---

## Format: `[ID] [P?] [Story?] Description — 파일경로`

- **[P]**: 병렬 실행 가능 (다른 파일, 의존성 없음)
- **[Story]**: 속하는 유저 스토리 (US1, US2, US3)
- 모든 태스크에 정확한 파일 경로 포함

---

## Phase 1: Setup (프로젝트 초기화)

**목적**: 백엔드·프론트엔드 프로젝트 뼈대 생성

- [X] T001 백엔드 uv 프로젝트 초기화 및 pyproject.toml 의존성 설정 (fastapi, uvicorn, pyarrow, huggingface-hub, lerobot) — `backend/pyproject.toml`
- [X] T002 [P] 프론트엔드 Vite + Vue 3 + TypeScript 프로젝트 생성 및 package.json 의존성 설정 (echarts, vue-echarts, pinia, vue-router, axios) — `frontend/package.json`

---

## Phase 2: Foundational (공통 인프라)

**목적**: 모든 유저 스토리에 공통으로 필요한 백엔드·프론트엔드 기반 구조

**⚠️ CRITICAL**: 이 Phase가 완료되기 전까지 어떤 유저 스토리 작업도 시작하지 않는다.

- [X] T003 백엔드 FastAPI 앱 진입점 및 CORS 미들웨어 설정 (개발환경 localhost:5173 허용) — `backend/main.py`
- [X] T004 [P] 백엔드 환경 설정 — DATASETS_DIR 경로 상수 정의 — `backend/app/config.py`
- [X] T005 [P] 백엔드 Pydantic 응답 스키마 전체 정의 (LocalDatasetSummary, LocalDatasetInfo, EpisodeSummary, EpisodeListResponse, SensorData, SeriesBatch, HubDataset, DownloadJob) — `backend/app/schemas/models.py`
- [X] T006 백엔드 API 라우터 통합 및 /api prefix 등록 — `backend/app/api/router.py`
- [X] T007 [P] 프론트엔드 TypeScript 공통 타입 정의 (LocalDatasetSummary, LocalDatasetInfo, EpisodeSummary, SensorData, SeriesBatch, HubDataset, DownloadJob) — `frontend/src/types/index.ts`
- [X] T008 [P] 프론트엔드 Axios 인스턴스 및 API 함수 뼈대 생성 (baseURL: http://localhost:8000/api) — `frontend/src/api/client.ts`
- [X] T009 [P] 프론트엔드 Pinia 스토어 뼈대 — selectedDataset, episodes, selectedEpisode, sensorData, isPlaying, currentTime, downloadJobs 상태 정의 — `frontend/src/stores/appStore.ts`
- [X] T010 [P] 프론트엔드 Vue Router 설정 — WelcomeView, EpisodeListView, VisualizationView 3개 라우트 등록 — `frontend/src/router/index.ts`
- [X] T011 프론트엔드 App.vue 루트 레이아웃 — 사이드바(280px 고정) + 메인 콘텐츠(flex-1) 구조, 전체 너비 100vw — `frontend/src/App.vue`
- [X] T012 [P] 프론트엔드 전역 CSS — box-sizing reset, body margin 0, 기본 폰트, 스크롤바 스타일 — `frontend/src/assets/main.css`

**Checkpoint**: 백엔드 `uvicorn main:app --reload` 기동 확인 + 프론트엔드 `npm run dev` 기동 확인

---

## Phase 3: User Story 1 - 로컬 Dataset · Episode 탐색 및 선택 (Priority: P1) 🎯 MVP

**Goal**: 로컬 datasets/ 디렉토리의 데이터셋을 탐색하고 에피소드를 선택하는 흐름 완성

**Independent Test**: `backend/datasets/`에 샘플 LeRobot v3.0 데이터셋을 수동 배치한 뒤,
브라우저에서 접속하여 데이터셋 목록 → 에피소드 목록 → 에피소드 선택 3단계를 클릭만으로 완료할 수 있어야 함.

### US1 백엔드 구현

- [X] T013 [US1] 백엔드 데이터셋 서비스 — datasets/ 디렉토리 스캔, meta/info.json 파싱, camera_keys 추출 — `backend/app/services/dataset_service.py`
- [X] T014 [US1] 백엔드 에피소드 서비스 — meta/episodes.jsonl 읽기, 페이지네이션, duration_sec 계산 — `backend/app/services/episode_service.py`
- [X] T015 [US1] 백엔드 로컬 데이터셋 API 엔드포인트 3개 구현 — GET /datasets/local, GET /datasets/local/{name}, GET /datasets/local/{name}/episodes — `backend/app/api/local_datasets.py`

### US1 프론트엔드 구현

- [X] T016 [P] [US1] 프론트엔드 DatasetSidebar.vue — GET /datasets/local 호출, 데이터셋 목록 렌더링, 선택 시 appStore 갱신 및 EpisodeListView로 라우팅 — `frontend/src/components/sidebar/DatasetSidebar.vue`
- [X] T017 [US1] 프론트엔드 EpisodeList.vue + EpisodeListView.vue — GET /datasets/local/{name}/episodes 호출, 에피소드 목록(번호·시간·task) 테이블 렌더링, 선택 시 VisualizationView로 라우팅 — `frontend/src/components/episodes/EpisodeList.vue`, `frontend/src/views/EpisodeListView.vue`
- [X] T018 [P] [US1] 프론트엔드 WelcomeView.vue — 로컬 데이터셋 없을 때 빈 상태 안내 메시지 및 HF 다운로드 유도 문구 — `frontend/src/views/WelcomeView.vue`

**Checkpoint**: US1 완료 시 브라우저에서 데이터셋 목록 → 에피소드 목록 탐색이 독립적으로 동작함.

---

## Phase 4: User Story 2 - Episode 데이터 시각화 및 재생 (Priority: P2)

**Goal**: 선택한 에피소드의 비디오와 센서 차트를 동기화하여 재생 제어

**Independent Test**: 특정 episode_index를 URL 파라미터로 직접 전달하여 VisualizationView를 열고,
비디오 재생·차트 마커 연동·Play/Pause/Stop·차트 클릭 탐색이 모두 동작해야 함.

### US2 백엔드 구현

- [X] T019 [US2] 백엔드 Parquet 서비스 — pyarrow로 action·observation.state·timestamp 컬럼 읽기, [n_dims][n_frames] 전치 변환, 차원 이름 없을 경우 dim_N 자동 부여 — `backend/app/services/parquet_service.py`
- [X] T020 [US2] 백엔드 센서 데이터 API — GET /datasets/local/{name}/episodes/{idx}/sensor-data 엔드포인트 추가 (parquet_service 호출) — `backend/app/api/local_datasets.py` (T015 파일에 추가)
- [X] T021 [P] [US2] 백엔드 비디오 스트리밍 API — GET /video/{name}/{ep}/{cam} 엔드포인트, FileResponse로 mp4 서빙, camera_key의 . → __ URL 치환 역변환 처리 — `backend/app/api/video.py`

### US2 프론트엔드 구현

- [X] T022 [US2] 프론트엔드 SensorChart.vue — ECharts 시계열 차트 구현, x축: timestamps(초), y축: 값, 단일 컴포넌트가 action·observation.state 둘 다 처리, props로 SeriesBatch 수신 — `frontend/src/components/visualization/SensorChart.vue`
- [X] T023 [US2] 프론트엔드 SensorChart.vue 타임라인 마커 — 재생 위치(currentTime prop)에 붉은색(#ff4444) 수직 markLine 표시, currentTime 변경 시 chart.setOption으로 실시간 업데이트 — `frontend/src/components/visualization/SensorChart.vue` (T022 파일에 추가)
- [X] T024 [P] [US2] 프론트엔드 VideoGrid.vue — 카메라 키 배열을 받아 <video> 태그 그리드 렌더링, src를 /api/video/{name}/{ep}/{cam} URL로 바인딩, flex-wrap 레이아웃 max-height 240px — `frontend/src/components/visualization/VideoGrid.vue`
- [X] T025 [US2] 프론트엔드 PlaybackControls.vue — Play/Pause/Stop 버튼 + 진행 슬라이더(currentTime/duration), emit 이벤트로 VisualizationView에 제어 위임 — `frontend/src/components/visualization/PlaybackControls.vue`
- [X] T026 [US2] 프론트엔드 VisualizationView.vue — VideoGrid·SensorChart(action)·SensorChart(observation.state)·PlaybackControls 통합, requestAnimationFrame 루프에서 video.currentTime 읽어 차트 마커 업데이트, 차트 클릭 시 video.currentTime 탐색 — `frontend/src/views/VisualizationView.vue`

**Checkpoint**: US1과 US2 모두 독립 동작. 에피소드 선택 → 비디오+차트 시각화 → 재생 제어 전체 흐름 동작.

---

## Phase 5: User Story 3 - HuggingFace Dataset 다운로드 (Priority: P3)

**Goal**: HuggingFace Hub에서 LeRobot 데이터셋을 검색하고 로컬에 다운로드

**Independent Test**: 인터넷 연결 환경에서 HF 데이터셋 목록을 불러오고, 소형 데이터셋을 선택하여
다운로드 완료 후 로컬 데이터셋 목록에 나타남을 확인.

### US3 백엔드 구현

- [X] T027 [US3] 백엔드 HF Hub 서비스 — huggingface_hub.list_datasets(filter="lerobot") 호출, 5분 인메모리 TTL 캐싱 — `backend/app/services/hub_service.py`
- [X] T028 [P] [US3] 백엔드 HF Hub API — GET /datasets/hub 엔드포인트 (search, limit 쿼리 파라미터) — `backend/app/api/hub_datasets.py`
- [X] T029 [US3] 백엔드 다운로드 서비스 — BackgroundTasks + 인메모리 job dict, huggingface_hub.snapshot_download로 datasets/ 저장, 진행률 추적 — `backend/app/services/download_service.py`
- [X] T030 [US3] 백엔드 다운로드 API — POST /datasets/download (job_id 반환), GET /datasets/download/{job_id}/status, 중복 다운로드 시 409 반환 — `backend/app/api/download.py`

### US3 프론트엔드 구현

- [X] T031 [US3] 프론트엔드 DownloadPanel.vue — HF 데이터셋 검색·목록 표시·다운로드 시작 버튼·2초 폴링 진행률 표시·완료/오류 알림 — `frontend/src/components/sidebar/DownloadPanel.vue`
- [X] T032 [US3] 프론트엔드 DatasetSidebar.vue 업데이트 — DownloadPanel 통합 (하단 버튼으로 열기), 다운로드 완료 이벤트 수신 시 로컬 데이터셋 목록 자동 갱신 — `frontend/src/components/sidebar/DatasetSidebar.vue` (T016 파일에 추가)

**Checkpoint**: 세 유저 스토리 모두 독립 동작. HF 다운로드 → 로컬 목록 갱신 → 에피소드 선택 → 시각화 전체 흐름 동작.

---

## Phase 6: Polish & Cross-Cutting Concerns

**목적**: 엣지 케이스 처리 및 전체 흐름 검증

- [X] T033 [P] 백엔드 오류 처리 통일 — 404(데이터셋·에피소드·파일 없음), 409(중복 다운로드), 500(파싱 오류) 공통 HTTPException 처리 — `backend/app/api/local_datasets.py`, `backend/app/api/download.py`
- [X] T034 [P] 프론트엔드 API 오류 메시지 표시 — Axios 인터셉터로 오류 캐치, 각 뷰에서 사용자 친화적 메시지 렌더링 — `frontend/src/api/client.ts`
- [X] T035 quickstart.md 시나리오 A·B·C 순차 검증 및 성공 기준(SC-001~SC-006) 수동 확인

---

## Dependencies & Execution Order

### Phase 의존성

- **Phase 1 (Setup)**: 즉시 시작 가능 — T001, T002 병렬 실행
- **Phase 2 (Foundational)**: Phase 1 완료 후 시작 — 모든 유저 스토리를 블로킹
- **Phase 3 (US1)**: Phase 2 완료 후 시작 — US2·US3에 의존받지 않음 (독립)
- **Phase 4 (US2)**: Phase 2 완료 후 시작 가능 (US1과 병렬 가능하지만 US1 완료 후가 권장)
- **Phase 5 (US3)**: Phase 2 완료 후 시작 가능 (US1·US2와 병렬 가능)
- **Phase 6 (Polish)**: 모든 유저 스토리 완료 후

### 유저 스토리 내부 의존성

**US1**:
- T013 → T014 → T015 (서비스 → API 순서)
- T016, T017, T018 은 T015 완료 후 병렬 가능

**US2**:
- T019 → T020 (parquet 서비스 → API 순서)
- T021 병렬로 진행 가능
- T022 → T023 (SensorChart 기본 후 markLine 추가)
- T024 병렬로 진행 가능
- T025 → T026 (PlaybackControls 후 VisualizationView 통합)

**US3**:
- T027 → T028 (서비스 → API 순서)
- T029 → T030 (다운로드 서비스 → API 순서)
- T031 → T032 (DownloadPanel 후 사이드바 통합)

### 병렬 실행 기회

```bash
# Phase 1: 동시 실행
T001 (백엔드 초기화) || T002 (프론트엔드 초기화)

# Phase 2: T003→T006 순서 후 나머지 병렬
T003 완료 후:
T004 || T005 || T007 || T008 || T009 || T010 || T011 || T012

# Phase 3~5: 각 스토리 내 [P] 태스크 병렬
# US2 예시:
T019 || T021   # Parquet 서비스와 비디오 API 병렬
T022 완료 후 T023, T024 병렬
```

---

## Implementation Strategy

### MVP First (US1만)

1. Phase 1 완료
2. Phase 2 완료 (Foundation)
3. Phase 3 완료 (US1 — 로컬 탐색)
4. **STOP & VALIDATE**: 브라우저에서 데이터셋→에피소드 탐색 독립 확인
5. `backend/datasets/`에 샘플 데이터셋 수동 배치로 검증

### Incremental Delivery

1. Setup + Foundation → 앱 기동 확인
2. US1 → 로컬 탐색 독립 검증
3. US2 → 시각화+재생 독립 검증
4. US3 → HF 다운로드 독립 검증
5. Polish → 전체 흐름 최종 검증

---

## Notes

- `[P]` 태스크 = 다른 파일, 미완료 의존성 없음 → 병렬 실행 가능
- `[USN]` 라벨 = 해당 유저 스토리로 추적 가능
- parquet 경로 계산: `episode_chunk = episode_index // chunks_size`
- 비디오 URL 카메라 키: `observation.images.top` → URL에서 `.` → `__` 치환 필요
- ECharts markLine 업데이트는 `setOption` 호출 — 전체 시리즈 재렌더링 없이 가능
- 각 Checkpoint에서 해당 스토리 독립 동작 확인 후 다음 Phase 진행
