import json
from pathlib import Path

from app.config import DATASETS_DIR
from app.schemas.models import LocalDatasetSummary, LocalDatasetInfo


def _extract_names(names_field) -> list[str] | None:
    """names 필드가 list 또는 {'key': [...]} 딕셔너리 모두 처리."""
    if names_field is None:
        return None
    if isinstance(names_field, list):
        return [str(n) for n in names_field]
    if isinstance(names_field, dict):
        for v in names_field.values():
            if isinstance(v, list):
                return [str(n) for n in v]
    return None


def _parse_info(info: dict) -> dict:
    features = info.get("features", {})

    camera_keys = [
        k for k, v in features.items()
        if isinstance(v, dict) and v.get("dtype") in ("video", "image")
    ]

    action_feat = features.get("action", {})
    state_feat = features.get("observation.state", {})

    return {
        "episode_count": info.get("total_episodes", 0),
        "fps": float(info.get("fps", 0)),
        "robot_type": info.get("robot_type", "unknown"),
        "camera_keys": camera_keys,
        "action_dim": action_feat.get("shape", [0])[0] if isinstance(action_feat.get("shape"), list) else 0,
        "action_names": _extract_names(action_feat.get("names")),
        "state_dim": state_feat.get("shape", [0])[0] if isinstance(state_feat.get("shape"), list) else 0,
        "state_names": _extract_names(state_feat.get("names")),
        "chunks_size": info.get("chunks_size", 1000),
        "data_path": info.get("data_path", ""),
        "video_path": info.get("video_path", ""),
    }


def list_local_datasets() -> list[LocalDatasetSummary]:
    if not DATASETS_DIR.exists():
        return []

    result = []
    for d in sorted(DATASETS_DIR.iterdir()):
        if not d.is_dir() or d.name.startswith("."):
            continue
        info_path = d / "meta" / "info.json"
        if not info_path.exists():
            # LeRobot v3.0 형식이 아닌 폴더도 목록에 포함 (is_valid=False)
            result.append(LocalDatasetSummary(
                name=d.name,
                episode_count=0,
                fps=0.0,
                robot_type="unknown",
                camera_keys=[],
                is_valid=False,
            ))
            continue
        try:
            info = json.loads(info_path.read_text())
            parsed = _parse_info(info)
            result.append(LocalDatasetSummary(name=d.name, **{
                k: parsed[k]
                for k in ("episode_count", "fps", "robot_type", "camera_keys")
            }))
        except Exception:
            result.append(LocalDatasetSummary(
                name=d.name,
                episode_count=0,
                fps=0.0,
                robot_type="unknown",
                camera_keys=[],
                is_valid=False,
            ))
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


_TEMPLATE_CTX_DEFAULTS = {"file_index": 0}


def _build_path(tpl: str, episode_index: int, chunks_size: int, extra: dict | None = None) -> str | None:
    chunk = episode_index // chunks_size
    ctx = {**_TEMPLATE_CTX_DEFAULTS, "episode_index": episode_index, "episode_chunk": chunk, "chunk_index": chunk}
    if extra:
        ctx.update(extra)
    try:
        return tpl.format(**ctx)
    except (KeyError, ValueError):
        return None


def is_chunked(data_path_tpl: str) -> bool:
    """file-NNN 형태(청크 단위 파일)이면 True, episode_NNN 형태면 False."""
    return "{file_index" in data_path_tpl


def resolve_parquet_path(name: str, episode_index: int, info: "LocalDatasetInfo") -> Path:
    tpl = info.data_path
    if tpl:
        rel = _build_path(tpl, episode_index, info.chunks_size)
        if rel:
            return DATASETS_DIR / name / rel
    chunk = episode_index // info.chunks_size
    return DATASETS_DIR / name / "data" / f"chunk-{chunk:03d}" / f"episode_{episode_index:06d}.parquet"


def resolve_video_path(name: str, episode_index: int, camera_key: str, info: "LocalDatasetInfo") -> Path:
    tpl = info.video_path
    if tpl:
        rel = _build_path(tpl, episode_index, info.chunks_size, extra={"video_key": camera_key})
        if rel:
            return DATASETS_DIR / name / rel
    chunk = episode_index // info.chunks_size
    return DATASETS_DIR / name / "videos" / f"chunk-{chunk:03d}" / camera_key / f"episode_{episode_index:06d}.mp4"
