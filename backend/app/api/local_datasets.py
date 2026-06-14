from fastapi import APIRouter, HTTPException, Query

from app.schemas.models import (
    LocalDatasetListResponse,
    LocalDatasetInfo,
    EpisodeListResponse,
    SensorData,
)
from app.services import dataset_service, episode_service, parquet_service

router = APIRouter()


@router.get("", response_model=LocalDatasetListResponse)
def get_local_datasets():
    return LocalDatasetListResponse(datasets=dataset_service.list_local_datasets())


@router.get("/{name}", response_model=LocalDatasetInfo)
def get_local_dataset_info(name: str):
    info = dataset_service.get_dataset_info(name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Dataset not found: {name}")
    return info


@router.get("/{name}/episodes", response_model=EpisodeListResponse)
def get_episodes(
    name: str,
    page: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
):
    result = episode_service.list_episodes(name, page, limit)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Dataset not found: {name}")
    return result


@router.get("/{name}/episodes/{episode_index}/sensor-data", response_model=SensorData)
def get_sensor_data(name: str, episode_index: int):
    info = dataset_service.get_dataset_info(name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Dataset not found: {name}")

    parquet_path = dataset_service.resolve_parquet_path(name, episode_index, info)
    if not parquet_path.exists():
        raise HTTPException(status_code=404, detail=f"Episode {episode_index} not found")

    chunked = dataset_service.is_chunked(info.data_path)
    data = parquet_service.read_sensor_data(
        parquet_path, info, episode_index=episode_index if chunked else None
    )
    if data is None:
        raise HTTPException(status_code=500, detail="Failed to read sensor data")

    # 청크 비디오인 경우 해당 에피소드의 비디오 내 시작 시각 계산
    if chunked and info.camera_keys:
        data.video_start_sec = episode_service.get_video_start_sec(
            name, episode_index, info.camera_keys[0], info
        )

    return data
