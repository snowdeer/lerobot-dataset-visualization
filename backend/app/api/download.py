from fastapi import APIRouter, HTTPException

from app.schemas.models import DownloadRequest, DownloadJobResponse, DownloadStatusResponse
from app.services import download_service

router = APIRouter()


@router.post("", response_model=DownloadJobResponse, status_code=202)
def start_download(body: DownloadRequest):
    if download_service.is_downloading(body.repo_id):
        raise HTTPException(status_code=409, detail=f"Already downloading: {body.repo_id}")
    job_id = download_service.start_download(body.repo_id)
    return DownloadJobResponse(job_id=job_id)


@router.get("/{job_id}/status", response_model=DownloadStatusResponse)
def get_download_status(job_id: str):
    job = download_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    return job
