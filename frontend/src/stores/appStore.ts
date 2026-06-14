import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { LocalDatasetSummary, LocalDatasetInfo, EpisodeSummary, SensorData, DownloadJob } from '@/types'

export const useAppStore = defineStore('app', () => {
  const localDatasets = ref<LocalDatasetSummary[]>([])
  const selectedDataset = ref<LocalDatasetInfo | null>(null)
  const episodes = ref<EpisodeSummary[]>([])
  const selectedEpisode = ref<EpisodeSummary | null>(null)
  const sensorData = ref<SensorData | null>(null)
  const isPlaying = ref(false)
  const currentTime = ref(0)
  const downloadJobs = ref<Record<string, DownloadJob>>({})

  function selectDataset(info: LocalDatasetInfo) {
    selectedDataset.value = info
    selectedEpisode.value = null
    sensorData.value = null
    currentTime.value = 0
  }

  function selectEpisode(ep: EpisodeSummary) {
    selectedEpisode.value = ep
    sensorData.value = null
    currentTime.value = 0
    isPlaying.value = false
  }

  function clearDataset() {
    selectedDataset.value = null
    selectedEpisode.value = null
    sensorData.value = null
    episodes.value = []
  }

  return {
    localDatasets,
    selectedDataset,
    episodes,
    selectedEpisode,
    sensorData,
    isPlaying,
    currentTime,
    downloadJobs,
    selectDataset,
    selectEpisode,
    clearDataset,
  }
})
