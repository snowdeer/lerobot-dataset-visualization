import json
from pathlib import Path

from app.config import DATASETS_DIR
from app.schemas.models import EpisodeSummary, EpisodeListResponse


def list_episodes(name: str, page: int = 0, limit: int = 100) -> EpisodeListResponse | None:
    episodes_path = DATASETS_DIR / name / "meta" / "episodes.jsonl"
    info_path = DATASETS_DIR / name / "meta" / "info.json"

    if not episodes_path.exists():
        return None

    fps = 30.0
    if info_path.exists():
        try:
            fps = float(json.loads(info_path.read_text()).get("fps", 30.0))
        except Exception:
            pass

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
                tasks=ep.get("tasks", []),
            ))
        except Exception:
            continue

    total = len(all_episodes)
    start = page * limit
    return EpisodeListResponse(
        total=total,
        page=page,
        limit=limit,
        episodes=all_episodes[start: start + limit],
    )
