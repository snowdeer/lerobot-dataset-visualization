import axios from 'axios'
import type {
  LocalDatasetSummary,
  LocalDatasetInfo,
  EpisodeListResponse,
  SensorData,
  HubDatasetListResponse,
  DownloadJob,
} from '@/types'

const http = axios.create({
  baseURL: 'http://localhost:8000/api',
})

http.interceptors.response.use(
  (res) => res,
  (err) => {
    const message = err.response?.data?.detail ?? err.message ?? '알 수 없는 오류'
    return Promise.reject(new Error(message))
  },
)

export const api = {
  // 로컬 데이터셋
  getLocalDatasets(): Promise<{ datasets: LocalDatasetSummary[] }> {
    return http.get('/datasets/local').then((r) => r.data)
  },
  getLocalDatasetInfo(name: string): Promise<LocalDatasetInfo> {
    return http.get(`/datasets/local/${encodeURIComponent(name)}`).then((r) => r.data)
  },
  getEpisodes(name: string, page = 0, limit = 200): Promise<EpisodeListResponse> {
    return http
      .get(`/datasets/local/${encodeURIComponent(name)}/episodes`, { params: { page, limit } })
      .then((r) => r.data)
  },
  getSensorData(name: string, episodeIndex: number): Promise<SensorData> {
    return http
      .get(`/datasets/local/${encodeURIComponent(name)}/episodes/${episodeIndex}/sensor-data`)
      .then((r) => r.data)
  },

  // 비디오 URL (직접 <video src> 에 사용)
  getVideoUrl(name: string, episodeIndex: number, cameraKey: string): string {
    const cam = cameraKey.replace(/\./g, '__')
    return `http://localhost:8000/api/video/${encodeURIComponent(name)}/${episodeIndex}/${cam}`
  },

  // HuggingFace Hub
  getHubDatasets(search = '', limit = 50): Promise<HubDatasetListResponse> {
    return http.get('/datasets/hub', { params: { search, limit } }).then((r) => r.data)
  },

  // 다운로드
  startDownload(repoId: string): Promise<{ job_id: string }> {
    return http.post('/datasets/download', { repo_id: repoId }).then((r) => r.data)
  },
  getDownloadStatus(jobId: string): Promise<DownloadJob> {
    return http.get(`/datasets/download/${jobId}/status`).then((r) => r.data)
  },
}
