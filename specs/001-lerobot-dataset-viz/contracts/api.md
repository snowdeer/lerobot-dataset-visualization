# API Contract: LeRobot Dataset Visualization

**Base URL**: `http://localhost:8000/api`
**Content-Type**: `application/json` (비디오 엔드포인트 제외)
**인증**: 없음

---

## 로컬 데이터셋

### `GET /datasets/local`

로컬에 저장된 데이터셋 목록 조회.

**Response 200**:
```json
{
  "datasets": [
    {
      "name": "lerobot__so100_strawberry_grape",
      "episode_count": 50,
      "fps": 30.0,
      "robot_type": "so100",
      "camera_keys": ["observation.images.top", "observation.images.wrist"]
    }
  ]
}
```

---

### `GET /datasets/local/{dataset_name}`

특정 데이터셋의 상세 메타데이터 조회.

**Path params**: `dataset_name` — 로컬 디렉토리 이름

**Response 200**:
```json
{
  "name": "lerobot__so100_strawberry_grape",
  "episode_count": 50,
  "fps": 30.0,
  "robot_type": "so100",
  "camera_keys": ["observation.images.top", "observation.images.wrist"],
  "action_dim": 6,
  "action_names": ["joint_0", "joint_1", "joint_2", "joint_3", "joint_4", "gripper"],
  "state_dim": 6,
  "state_names": ["joint_0", "joint_1", "joint_2", "joint_3", "joint_4", "gripper"],
  "chunks_size": 1000
}
```

**Response 404**:
```json
{ "detail": "Dataset not found: {dataset_name}" }
```

---

### `GET /datasets/local/{dataset_name}/episodes`

에피소드 목록 조회.

**Query params**:
- `page` (int, default 0) — 페이지 번호
- `limit` (int, default 100, max 500) — 페이지당 항목 수

**Response 200**:
```json
{
  "total": 50,
  "page": 0,
  "limit": 100,
  "episodes": [
    {
      "episode_index": 0,
      "length": 300,
      "duration_sec": 10.0,
      "tasks": ["Put the bottle on the plate."]
    },
    {
      "episode_index": 1,
      "length": 285,
      "duration_sec": 9.5,
      "tasks": ["Put the bottle on the plate."]
    }
  ]
}
```

---

### `GET /datasets/local/{dataset_name}/episodes/{episode_index}/sensor-data`

에피소드의 센서 데이터(action + observation.state) 전체 조회.

**Path params**:
- `dataset_name` — 데이터셋 이름
- `episode_index` (int) — 에피소드 번호

**Response 200**:
```json
{
  "fps": 30.0,
  "total_frames": 300,
  "timestamps": [0.0, 0.033, 0.067, "..."],
  "action": {
    "names": ["joint_0", "joint_1", "joint_2", "joint_3", "joint_4", "gripper"],
    "data": [
      [0.12, 0.13, "..."],
      [0.45, 0.46, "..."],
      "..."
    ]
  },
  "observation_state": {
    "names": ["joint_0", "joint_1", "joint_2", "joint_3", "joint_4", "gripper"],
    "data": [
      [0.11, 0.12, "..."],
      [0.44, 0.45, "..."],
      "..."
    ]
  }
}
```

`data` 배열의 shape: `[n_dims][n_frames]` — 차원 우선 정렬.

**Response 404**: 데이터셋 또는 에피소드 없음.

---

## 비디오 스트리밍

### `GET /video/{dataset_name}/{episode_index}/{camera_key}`

에피소드 비디오 스트리밍. Range 요청 지원.

**Path params**:
- `dataset_name` — 데이터셋 이름
- `episode_index` (int) — 에피소드 번호
- `camera_key` — 카메라 식별자 (e.g. `observation.images.top`)
  - URL safe를 위해 `.` → `__` 치환 허용 (서버에서 역변환)

**Headers (요청)**:
```
Range: bytes=0-1048575    # 브라우저 자동 전송
```

**Response 200 / 206**:
```
Content-Type: video/mp4
Accept-Ranges: bytes
Content-Range: bytes 0-1048575/10485760
```

**Response 404**: 파일 없음.

---

## HuggingFace Hub 데이터셋

### `GET /datasets/hub`

HuggingFace Hub의 LeRobot 데이터셋 목록 조회.

**Query params**:
- `search` (string, default "") — 검색어 (빈 문자열이면 전체)
- `limit` (int, default 50, max 200) — 최대 결과 수

**Response 200**:
```json
{
  "datasets": [
    {
      "id": "lerobot/so100_strawberry_grape",
      "author": "lerobot",
      "downloads": 1234,
      "created_at": "2024-11-01T00:00:00Z"
    }
  ],
  "count": 1,
  "cached": true
}
```

`cached: true` — 5분 캐시 히트 여부.

---

## 다운로드 관리

### `POST /datasets/download`

HuggingFace 데이터셋 다운로드 시작.

**Request body**:
```json
{
  "repo_id": "lerobot/so100_strawberry_grape"
}
```

**Response 202**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response 409**: 동일 `repo_id`가 이미 다운로드 중.
```json
{ "detail": "Already downloading: {repo_id}" }
```

---

### `GET /datasets/download/{job_id}/status`

다운로드 진행 상태 조회.

**Response 200**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "repo_id": "lerobot/so100_strawberry_grape",
  "status": "downloading",
  "progress": 0.42,
  "error": null
}
```

`status` 가능 값:
- `"pending"` — 큐 대기 중
- `"downloading"` — 다운로드 진행 중 (`progress` 0.0–1.0)
- `"complete"` — 완료
- `"error"` — 실패 (`error` 필드에 메시지)

**Response 404**: 잘못된 `job_id`.

---

## 공통 오류 형식

```json
{ "detail": "오류 메시지" }
```

| 코드 | 의미 |
|------|------|
| 404 | 리소스 없음 |
| 409 | 충돌 (중복 다운로드 등) |
| 500 | 서버 내부 오류 |

---

## CORS 설정

백엔드는 프론트엔드 개발 서버(`http://localhost:5173`)를 허용하는 CORS 미들웨어를 포함.
프로덕션 배포 시 origin 제한 필요.
