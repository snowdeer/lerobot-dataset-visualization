import threading
from uuid import uuid4

from huggingface_hub import HfApi, hf_hub_download

from app.config import DATASETS_DIR
from app.schemas.models import DownloadStatusResponse

_jobs: dict[str, DownloadStatusResponse] = {}
_active_repos: set[str] = set()
_api = HfApi()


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

        # 파일 목록을 먼저 조회해서 총 파일 수 파악
        files = list(_api.list_repo_files(repo_id=repo_id, repo_type="dataset"))
        total = len(files)
        if total == 0:
            job.status = "complete"
            job.progress = 1.0
            return

        for i, filename in enumerate(files):
            hf_hub_download(
                repo_id=repo_id,
                repo_type="dataset",
                filename=filename,
                local_dir=str(local_dir),
            )
            job.progress = (i + 1) / total

        job.status = "complete"
        job.progress = 1.0
    except Exception as e:
        job.status = "error"
        job.error = str(e)
    finally:
        _active_repos.discard(repo_id)
