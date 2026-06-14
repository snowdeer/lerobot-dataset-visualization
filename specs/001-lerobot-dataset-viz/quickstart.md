# Quickstart Validation Guide: LeRobot Dataset Visualization

**Date**: 2026-06-14 | **Plan**: [plan.md](plan.md) | **API**: [contracts/api.md](contracts/api.md)

---

## 사전 조건

- Python 3.11+ 및 `uv` 설치
- Node.js 20+ 및 `npm` 설치
- 인터넷 연결 (HuggingFace 다운로드 검증 시)
- 로컬에 LeRobot v3.0 데이터셋 하나 이상 (또는 검증 중 다운로드)

---

## 1. 백엔드 실행

```bash
cd backend
uv sync
uv run uvicorn main:app --reload --port 8000
```

확인: `http://localhost:8000/docs` 에서 Swagger UI 접근 가능.

---

## 2. 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev
```

확인: `http://localhost:5173` 브라우저 접근 가능.

---

## 검증 시나리오

### 시나리오 A — 로컬 Dataset 탐색 (US1)

**전제**: `backend/datasets/` 에 LeRobot v3.0 데이터셋 디렉토리 존재.

1. 브라우저에서 `http://localhost:5173` 접속
2. 사이드바에 데이터셋 이름 목록이 표시됨 ✓
3. 데이터셋 클릭 → 메인 영역에 에피소드 목록(번호, 길이, 태스크) 표시 ✓
4. 에피소드 클릭 → 시각화 화면으로 전환 ✓

**API 직접 검증**:
```bash
curl http://localhost:8000/api/datasets/local
# → {"datasets": [...]}

curl "http://localhost:8000/api/datasets/local/{dataset_name}/episodes?limit=10"
# → {"total": N, "episodes": [...]}
```

---

### 시나리오 B — Episode 시각화 (US2)

**전제**: 시나리오 A에서 에피소드 선택 완료.

1. VisualizationView 상단에 카메라 비디오가 표시됨 ✓
2. 비디오 아래 `action` 시계열 차트 표시됨 (n_dims개 시리즈) ✓
3. `observation.state` 시계열 차트 표시됨 ✓
4. **Play** 클릭 → 비디오 재생 시작, 차트 수직 마커가 함께 이동 ✓
5. **Pause** 클릭 → 비디오와 마커 현재 위치에서 정지 ✓
6. **Stop** 클릭 → 비디오 처음으로 복귀, 마커 0초 위치 ✓
7. 차트의 임의 시간 지점 클릭 → 비디오가 해당 시간으로 탐색 ✓

**API 직접 검증**:
```bash
curl "http://localhost:8000/api/datasets/local/{dataset_name}/episodes/0/sensor-data" \
  | python3 -m json.tool | head -40
# → fps, timestamps, action.data, observation_state.data 포함 확인

curl -I -H "Range: bytes=0-1023" \
  "http://localhost:8000/api/video/{dataset_name}/0/observation.images.top"
# → HTTP/1.1 206 Partial Content 확인
```

---

### 시나리오 C — HuggingFace 다운로드 (US3)

**전제**: 인터넷 연결 가능.

1. 사이드바 하단 "HF 다운로드" 버튼 클릭 → DownloadPanel 열림 ✓
2. 검색창에 "lerobot" 입력 → 데이터셋 목록 표시됨 ✓
3. 소형 데이터셋 선택 후 다운로드 클릭
4. 진행 상태 표시 (progress bar 또는 메시지) ✓
5. 다운로드 완료 후 사이드바 데이터셋 목록에 새 항목 나타남 ✓

**API 직접 검증**:
```bash
# 1. 목록 조회
curl "http://localhost:8000/api/datasets/hub?search=so100&limit=5"

# 2. 다운로드 시작
JOB=$(curl -s -X POST http://localhost:8000/api/datasets/download \
  -H "Content-Type: application/json" \
  -d '{"repo_id":"lerobot/so100_strawberry_grape"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['job_id'])")

# 3. 상태 폴링
curl "http://localhost:8000/api/datasets/download/$JOB/status"
```

---

## 엣지 케이스 검증

| 케이스 | 방법 | 기대 결과 |
|--------|------|-----------|
| 로컬 데이터셋 없음 | `backend/datasets/` 를 비운 채 실행 | WelcomeView에 안내 메시지 표시 |
| 카메라 없는 에피소드 | action/state만 있는 parquet 직접 테스트 | 차트만 표시, 비디오 영역 숨김 |
| 이미 다운로드 중 재시도 | 같은 `repo_id`로 POST 두 번 | 409 Conflict 반환, UI에 오류 메시지 |
| 다운로드 실패 | 존재하지 않는 `repo_id` 전송 | status `"error"` 반환, UI에 오류 메시지 |

---

## 성공 기준 확인

| 기준 | 검증 방법 |
|------|-----------|
| SC-001: 3클릭 이내 시각화 도달 | 사이드바→데이터셋→에피소드 클릭 횟수 수동 확인 |
| SC-002: 차트 3초 이내 렌더링 | 에피소드 클릭 후 브라우저 DevTools Network 타이밍 확인 |
| SC-003: HF 목록 5초 이내 로드 | DevTools Network에서 `/api/datasets/hub` 응답 시간 확인 |
| SC-004: 동기화 오차 500ms 이내 | 비디오 시간과 차트 마커 위치를 육안으로 비교 |
| SC-005: 가로 스크롤 없음 | 브라우저 창 1280px 기준 수평 스크롤바 부재 확인 |
| SC-006: 주요 브라우저 동작 | Chrome/Firefox/Safari에서 각각 실행 확인 |
