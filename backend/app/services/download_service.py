import threading
from uuid import uuid4

from huggingface_hub import snapshot_download

from app.config import DATASETS_DIR
from app.schemas.models import DownloadStatusResponse

_jobs: dict[str, DownloadStatusResponse] = {}
_active_repos: set[str] = set()


def get_job(job_id: str) -> DownloadStatusResponse | None:
    return _jobs.get(job_id)


def is_downloading(repo_id: str) -> bool:
    return repo_id in _active_repos


def start_download(repo_id: str) -> str:
    job_id = str(uuid4())
    job = DownloadStatusResponse(
        job_id=job_id,
        repo_id=repo_id,
        status="pending",
        progress=0.0,
        error=None,
    )
    _jobs[job_id] = job
    _active_repos.add(repo_id)

    thread = threading.Thread(target=_run_download, args=(job_id, repo_id), daemon=True)
    thread.start()
    return job_id


def _run_download(job_id: str, repo_id: str) -> None:
    job = _jobs[job_id]
    job.status = "downloading"
    try:
        local_name = repo_id.replace("/", "__")
        local_dir = DATASETS_DIR / local_name
        snapshot_download(
            repo_id=repo_id,
            repo_type="dataset",
            local_dir=str(local_dir),
        )
        job.status = "complete"
        job.progress = 1.0
    except Exception as e:
        job.status = "error"
        job.error = str(e)
    finally:
        _active_repos.discard(repo_id)
