from pydantic import BaseModel


class LocalDatasetSummary(BaseModel):
    name: str
    episode_count: int
    fps: float
    robot_type: str
    camera_keys: list[str]
    is_valid: bool = True


class LocalDatasetInfo(LocalDatasetSummary):
    action_dim: int
    action_names: list[str] | None
    state_dim: int
    state_names: list[str] | None
    chunks_size: int
    data_path: str = ""
    video_path: str = ""


class LocalDatasetListResponse(BaseModel):
    datasets: list[LocalDatasetSummary]


class EpisodeSummary(BaseModel):
    episode_index: int
    length: int
    duration_sec: float
    tasks: list[str]


class EpisodeListResponse(BaseModel):
    total: int
    page: int
    limit: int
    episodes: list[EpisodeSummary]


class SeriesBatch(BaseModel):
    names: list[str]
    data: list[list[float]]


class SensorData(BaseModel):
    fps: float
    total_frames: int
    timestamps: list[float]
    action: SeriesBatch
    observation_state: SeriesBatch
    video_start_sec: float = 0.0


class HubDataset(BaseModel):
    id: str
    author: str | None
    downloads: int | None
    created_at: str | None


class HubDatasetListResponse(BaseModel):
    datasets: list[HubDataset]
    count: int
    cached: bool


class DownloadRequest(BaseModel):
    repo_id: str


class DownloadJobResponse(BaseModel):
    job_id: str


class DownloadStatusResponse(BaseModel):
    job_id: str
    repo_id: str
    status: str
    progress: float
    error: str | None
