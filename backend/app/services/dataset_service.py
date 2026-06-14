import json
from pathlib import Path

from app.config import DATASETS_DIR
from app.schemas.models import LocalDatasetSummary, LocalDatasetInfo


def _parse_info(info: dict) -> dict:
    features = info.get("features", {})

    camera_keys = [
        k for k, v in features.items() if v.get("dtype") == "video"
    ]

    action_feat = features.get("action", {})
    state_feat = features.get("observation.state", {})

    return {
        "episode_count": info.get("total_episodes", 0),
        "fps": float(info.get("fps", 0)),
        "robot_type": info.get("robot_type", "unknown"),
        "camera_keys": camera_keys,
        "action_dim": action_feat.get("shape", [0])[0],
        "action_names": action_feat.get("names"),
        "state_dim": state_feat.get("shape", [0])[0],
        "state_names": state_feat.get("names"),
        "chunks_size": info.get("chunks_size", 1000),
    }


def list_local_datasets() -> list[LocalDatasetSummary]:
    if not DATASETS_DIR.exists():
        return []

    result = []
    for d in sorted(DATASETS_DIR.iterdir()):
        info_path = d / "meta" / "info.json"
        if not d.is_dir() or not info_path.exists():
            continue
        try:
            info = json.loads(info_path.read_text())
            parsed = _parse_info(info)
            result.append(LocalDatasetSummary(name=d.name, **{
                k: parsed[k]
                for k in ("episode_count", "fps", "robot_type", "camera_keys")
            }))
        except Exception:
            continue
    return result


def get_dataset_info(name: str) -> LocalDatasetInfo | None:
    dataset_dir = DATASETS_DIR / name
    info_path = dataset_dir / "meta" / "info.json"
    if not info_path.exists():
        return None
    try:
        info = json.loads(info_path.read_text())
        parsed = _parse_info(info)
        return LocalDatasetInfo(name=name, **parsed)
    except Exception:
        return None


def resolve_parquet_path(name: str, episode_index: int, chunks_size: int = 1000) -> Path:
    chunk = episode_index // chunks_size
    return (
        DATASETS_DIR
        / name
        / "data"
        / f"chunk-{chunk:03d}"
        / f"episode_{episode_index:06d}.parquet"
    )


def resolve_video_path(name: str, episode_index: int, camera_key: str, chunks_size: int = 1000) -> Path:
    chunk = episode_index // chunks_size
    return (
        DATASETS_DIR
        / name
        / "videos"
        / f"chunk-{chunk:03d}"
        / camera_key
        / f"episode_{episode_index:06d}.mp4"
    )
