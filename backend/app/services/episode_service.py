import json

import pyarrow.compute as pc
import pyarrow.parquet as pq

from app.config import DATASETS_DIR
from app.schemas.models import EpisodeSummary, EpisodeListResponse


def list_episodes(name: str, page: int = 0, limit: int = 100) -> EpisodeListResponse | None:
    dataset_dir = DATASETS_DIR / name
    info_path = dataset_dir / "meta" / "info.json"
    episodes_path = dataset_dir / "meta" / "episodes.jsonl"

    if not info_path.exists():
        return None

    try:
        info = json.loads(info_path.read_text())
    except Exception:
        return None

    fps = float(info.get("fps", 30.0))
    total_episodes = int(info.get("total_episodes", 0))

    # tasks.parquet 에서 태스크 설명 읽기 (있을 경우)
    default_tasks: list[str] = []
    tasks_parquet = dataset_dir / "meta" / "tasks.parquet"
    if tasks_parquet.exists():
        try:
            t = pq.read_table(tasks_parquet)
            d = t.to_pydict()
            # index_level 컬럼에 태스크 문자열이 있음
            for col in d.values():
                if col and isinstance(col[0], str):
                    default_tasks = [str(v) for v in col]
                    break
        except Exception:
            pass

    # episodes.jsonl 이 있는 경우 — 표준 v3.0
    if episodes_path.exists():
        all_episodes: list[EpisodeSummary] = []
        for line in episodes_path.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ep = json.loads(line)
                all_episodes.append(EpisodeSummary(
                    episode_index=ep["episode_index"],
                    length=ep.get("length", 0),
                    duration_sec=round(ep.get("length", 0) / fps, 2),
                    tasks=ep.get("tasks", default_tasks),
                ))
            except Exception:
                continue
    else:
        # episodes.jsonl 없음 — info.json의 total_episodes 기반으로 생성
        chunks_size = int(info.get("chunks_size", 1000))
        data_path_tpl: str = info.get("data_path", "")
        all_episodes = []
        for idx in range(total_episodes):
            chunk = idx // chunks_size
            parquet_path = None
            if data_path_tpl:
                # 템플릿 변수명이 데이터셋마다 다를 수 있으므로 모든 가능한 이름을 제공
                ctx = {
                    "episode_index": idx,
                    "episode_chunk": chunk,
                    "chunk_index": chunk,
                    "file_index": 0,
                }
                try:
                    parquet_path = dataset_dir / data_path_tpl.format(**ctx)
                except (KeyError, ValueError):
                    parquet_path = None
            if parquet_path is None:
                parquet_path = (
                    dataset_dir / "data"
                    / f"chunk-{chunk:03d}"
                    / f"episode_{idx:06d}.parquet"
                )
            length = 0
            if parquet_path.exists():
                try:
                    meta = pq.read_metadata(parquet_path)
                    length = meta.num_rows
                except Exception:
                    pass
            all_episodes.append(EpisodeSummary(
                episode_index=idx,
                length=length,
                duration_sec=round(length / fps, 2),
                tasks=default_tasks,
            ))

    total = len(all_episodes)
    start = page * limit
    return EpisodeListResponse(
        total=total,
        page=page,
        limit=limit,
        episodes=all_episodes[start: start + limit],
    )


def get_video_start_sec(name: str, episode_index: int, camera_key: str, info) -> float:
    """청크 비디오 파일에서 해당 에피소드의 시작 타임스탬프를 반환."""
    try:
        from app.services.dataset_service import _build_path
        dataset_dir = DATASETS_DIR / name
        # meta/episodes 도 data_path 와 같은 청크 구조
        ep_meta_tpl = "meta/episodes/chunk-{chunk_index:03d}/file-{file_index:03d}.parquet"
        rel = _build_path(ep_meta_tpl, episode_index, info.chunks_size)
        if not rel:
            return 0.0
        ep_meta_path = dataset_dir / rel
        if not ep_meta_path.exists():
            return 0.0

        table = pq.read_table(ep_meta_path)
        col_name = f"videos/{camera_key}/from_timestamp"
        if col_name not in table.column_names:
            return 0.0

        row = table.filter(pc.equal(table.column("episode_index"), episode_index))
        if row.num_rows == 0:
            return 0.0
        return float(row.column(col_name)[0].as_py())
    except Exception:
        return 0.0
