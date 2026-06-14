export interface LocalDatasetSummary {
  name: string
  episode_count: number
  fps: number
  robot_type: string
  camera_keys: string[]
  is_valid: boolean
}

export interface LocalDatasetInfo extends LocalDatasetSummary {
  action_dim: number
  action_names: string[] | null
  state_dim: number
  state_names: string[] | null
  chunks_size: number
}

export interface EpisodeSummary {
  episode_index: number
  length: number
  duration_sec: number
  tasks: string[]
}

export interface EpisodeListResponse {
  total: number
  page: number
  limit: number
  episodes: EpisodeSummary[]
}

export interface SeriesBatch {
  names: string[]
  data: number[][]
}

export interface SensorData {
  fps: number
  total_frames: number
  timestamps: number[]
  action: SeriesBatch
  observation_state: SeriesBatch
  video_start_sec: number
}

export interface HubDataset {
  id: string
  author: string | null
  downloads: number | null
  created_at: string | null
}

export interface HubDatasetListResponse {
  datasets: HubDataset[]
  count: number
  cached: boolean
}

export interface DownloadJob {
  job_id: string
  repo_id: string
  status: 'pending' | 'downloading' | 'complete' | 'error'
  progress: number
  error: string | null
}
