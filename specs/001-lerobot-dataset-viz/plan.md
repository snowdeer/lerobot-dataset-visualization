# Implementation Plan: LeRobot Dataset Visualization

**Branch**: `001-lerobot-dataset-viz` | **Date**: 2026-06-14 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-lerobot-dataset-viz/spec.md`

## Summary

웹 브라우저에서 LeRobot Dataset v3.0의 에피소드를 탐색하고, 비디오와 센서 시계열 데이터를
동기화하여 재생하는 PoC 시각화 애플리케이션. FastAPI 백엔드가 로컬 parquet/video 파일을
서빙하고, Vue 3 + TypeScript 프론트엔드가 탐색 UI와 ECharts 기반 시계열 차트를 제공한다.

## Technical Context

**Language/Version**: Python 3.11+ (backend) · Node.js 20+ / TypeScript 5.x (frontend)

**Primary Dependencies**:
- Backend: FastAPI, uvicorn, pyarrow, huggingface-hub, lerobot
- Frontend: Vue 3, Pinia, Vue Router, vue-echarts/echarts, Axios

**Storage**: 로컬 파일시스템 (`backend/datasets/` 디렉토리) — DB 없음

**Testing**: 해당 없음 (PoC 범위 외)

**Target Platform**: 로컬 머신에서 실행, Chrome/Firefox/Safari 최신 버전

**Project Type**: Web application (Backend API + Frontend SPA)

**Performance Goals**:
- 에피소드 센서 데이터 차트 렌더링 3초 이내 (10,000 프레임 기준)
- HuggingFace 데이터셋 목록 로드 5초 이내
- 비디오-차트 재생 동기화 오차 500ms 이내

**Constraints**: 단일 사용자 로컬 PoC; 인증 없음; 모바일 최적화 범위 외

**Scale/Scope**: 단일 사용자, 수십 GB 데이터셋, 에피소드 수천 개까지 탐색

## Constitution Check

*GATE: Phase 0 리서치 시작 전 통과 필수. Phase 1 설계 후 재검토.*

| 원칙 | 상태 | 검토 내용 |
|------|------|-----------|
| I. Library-First | ✅ | lerobot(다운로드), huggingface-hub(목록), pyarrow(parquet) 사용 |
| II. Simplicity | ✅ | 사이드바+메인 단일 레이아웃; 불필요한 UI 요소 없음 |
| III. No Authentication | ✅ | 인증 엔드포인트 없음; 모든 API 공개 |
| IV. Full-Width Responsive | ✅ | 100vw 레이아웃; 사이드바+flex 메인으로 구성 |
| V. Backend+Frontend Arch | ✅ | FastAPI/lerobot 백엔드 + Vue 3/TS 프론트엔드 분리 |

**결론**: 모든 원칙 통과 — 구현 진행 가능.

## Project Structure

### Documentation (this feature)

```text
specs/001-lerobot-dataset-viz/
├── plan.md         ← 이 파일
├── research.md     ← Phase 0 산출물
├── data-model.md   ← Phase 1 산출물
├── quickstart.md   ← Phase 1 산출물
├── contracts/
│   └── api.md      ← Phase 1 산출물
└── tasks.md        ← /speckit-tasks 산출물 (미생성)
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml              # uv 관리 의존성 (FastAPI, lerobot, pyarrow 등)
├── uv.lock
├── main.py                     # FastAPI 앱 진입점, CORS 설정
├── app/
│   ├── config.py               # DATASETS_DIR 경로 등 환경 설정
│   ├── api/
│   │   ├── router.py           # 전체 라우터 집계
│   │   ├── local_datasets.py   # 로컬 데이터셋 목록·에피소드·센서 데이터 엔드포인트
│   │   ├── hub_datasets.py     # HuggingFace Hub 목록 엔드포인트
│   │   ├── download.py         # 다운로드 트리거·상태 조회 엔드포인트
│   │   └── video.py            # 비디오 스트리밍 엔드포인트
│   ├── services/
│   │   ├── dataset_service.py  # 로컬 datasets/ 파일 탐색·파싱
│   │   ├── parquet_service.py  # parquet 파일 읽기·센서 데이터 직렬화
│   │   ├── hub_service.py      # huggingface_hub API 래퍼
│   │   └── download_service.py # 백그라운드 다운로드 작업 관리
│   └── schemas/
│       └── models.py           # Pydantic 응답 스키마 정의
└── datasets/                   # LeRobot 데이터셋 저장 위치 (gitignore)

frontend/
├── package.json
├── tsconfig.json
├── vite.config.ts
├── index.html
└── src/
    ├── main.ts
    ├── App.vue                 # 루트 레이아웃 (사이드바 + 메인 슬롯)
    ├── types/
    │   └── index.ts            # 공유 TypeScript 타입 정의
    ├── api/
    │   └── client.ts           # Axios 인스턴스 + API 함수 모음
    ├── stores/
    │   └── appStore.ts         # Pinia 스토어 (선택된 dataset·episode 상태)
    ├── components/
    │   ├── sidebar/
    │   │   ├── DatasetSidebar.vue   # 로컬 데이터셋 목록 패널
    │   │   └── DownloadPanel.vue    # HF 다운로드 UI (모달 또는 하단 패널)
    │   ├── episodes/
    │   │   └── EpisodeList.vue      # 에피소드 목록 테이블
    │   └── visualization/
    │       ├── VideoGrid.vue        # 다중 카메라 비디오 그리드
    │       ├── SensorChart.vue      # ECharts 시계열 차트 (action / observation.state)
    │       └── PlaybackControls.vue # Play/Pause/Stop + 진행 슬라이더
    └── views/
        ├── WelcomeView.vue     # 데이터셋 미선택 상태 안내
        ├── EpisodeListView.vue # 에피소드 목록 뷰
        └── VisualizationView.vue # 에피소드 시각화 뷰
```

**Structure Decision**: Backend + Frontend 분리(Option 2). 백엔드는 `backend/`, 프론트엔드는
`frontend/` 에 위치. 공유 타입 정의 없이 각 레이어가 자체 타입을 보유(PoC 범위).

## Complexity Tracking

> 헌법 위반 없음 — 해당 없음.
