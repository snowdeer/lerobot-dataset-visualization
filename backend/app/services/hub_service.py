import time
from huggingface_hub import list_datasets as hf_list_datasets

from app.schemas.models import HubDataset

_cache: list[HubDataset] = []
_cache_time: float = 0.0
_CACHE_TTL = 300  # 5분


def search_lerobot_datasets(search: str = "", limit: int = 50) -> tuple[list[HubDataset], bool]:
    global _cache, _cache_time

    now = time.time()
    if _cache and (now - _cache_time) < _CACHE_TTL and not search:
        return _cache[:limit], True

    try:
        raw = list(hf_list_datasets(filter="lerobot", search=search or None, limit=limit))
        results = [
            HubDataset(
                id=d.id,
                author=getattr(d, "author", None),
                downloads=getattr(d, "downloads", None),
                created_at=str(d.created_at) if getattr(d, "created_at", None) else None,
            )
            for d in raw
        ]
        if not search:
            _cache = results
            _cache_time = now
        return results, False
    except Exception:
        return [], False
