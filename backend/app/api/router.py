from fastapi import APIRouter

from app.api import local_datasets, hub_datasets, download, video

router = APIRouter()
router.include_router(local_datasets.router, prefix="/datasets/local", tags=["local-datasets"])
router.include_router(hub_datasets.router, prefix="/datasets/hub", tags=["hub-datasets"])
router.include_router(download.router, prefix="/datasets/download", tags=["download"])
router.include_router(video.router, prefix="/video", tags=["video"])
