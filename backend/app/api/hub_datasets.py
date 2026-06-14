from fastapi import APIRouter, Query

from app.schemas.models import HubDatasetListResponse
from app.services.hub_service import search_lerobot_datasets

router = APIRouter()


@router.get("", response_model=HubDatasetListResponse)
def get_hub_datasets(
    search: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=200),
):
    datasets, cached = search_lerobot_datasets(search, limit)
    return HubDatasetListResponse(datasets=datasets, count=len(datasets), cached=cached)
