from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.dataset_service import get_dataset_info, resolve_video_path

router = APIRouter()


@router.get("/{name}/{episode_index}/{camera_key:path}")
def stream_video(name: str, episode_index: int, camera_key: str):
    # URL safe: __ → .
    camera_key = camera_key.replace("__", ".")

    info = get_dataset_info(name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Dataset not found: {name}")

    video_path = resolve_video_path(name, episode_index, camera_key, info.chunks_size)
    if not video_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Video not found: {camera_key} / episode {episode_index}",
        )

    return FileResponse(video_path, media_type="video/mp4")
