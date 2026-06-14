<template>
  <div class="vis-view">
    <div v-if="loading" class="loading">데이터 로드 중...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <template v-else-if="sensorData">
      <!-- 비디오 영역 -->
      <VideoGrid
        v-if="cameraKeys.length"
        ref="videoGrid"
        :dataset-name="datasetName"
        :episode-index="episodeIndex"
        :camera-keys="cameraKeys"
        :base-url="BASE_URL"
        :current-time="currentTime"
        :playing="playing"
        :video-start-sec="videoStartSec"
        @ended="onEnded"
      />

      <!-- 센서 차트 -->
      <div class="charts">
        <SensorChart
          title="Action"
          :series-batch="sensorData.action"
          :timestamps="sensorData.timestamps"
          :current-time="currentTime"
          @seek="seekTo"
        />
        <SensorChart
          title="Observation State"
          :series-batch="sensorData.observation_state"
          :timestamps="sensorData.timestamps"
          :current-time="currentTime"
          @seek="seekTo"
        />
      </div>

      <!-- 재생 컨트롤 -->
      <PlaybackControls
        :playing="playing"
        :current-time="currentTime"
        :duration="sensorData.timestamps.length ? sensorData.timestamps[sensorData.timestamps.length - 1] : 0"
        @play="play"
        @pause="pause"
        @stop="stop"
        @seek="seekTo"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/appStore'
import { api } from '@/api/client'
import VideoGrid from '@/components/visualization/VideoGrid.vue'
import SensorChart from '@/components/visualization/SensorChart.vue'
import PlaybackControls from '@/components/visualization/PlaybackControls.vue'
import type { SensorData } from '@/types'

const BASE_URL = 'http://localhost:8000/api'

const route = useRoute()
const store = useAppStore()

const datasetName = ref(decodeURIComponent(route.params.name as string))
const episodeIndex = ref(parseInt(route.params.index as string, 10))
const cameraKeys = ref<string[]>([])

const loading = ref(false)
const error = ref('')
const sensorData = ref<SensorData | null>(null)
const currentTime = ref(0)
const playing = ref(false)
const videoGrid = ref<InstanceType<typeof VideoGrid> | null>(null)
const videoStartSec = ref(0)

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    cameraKeys.value = store.selectedDataset?.camera_keys ?? []

    const data = await api.getSensorData(datasetName.value, episodeIndex.value)
    sensorData.value = data
    videoStartSec.value = data.video_start_sec ?? 0
    currentTime.value = data.timestamps[0] ?? 0
    store.sensorData = data
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '데이터 로드 실패'
  } finally {
    loading.value = false
  }
}

let _playInterval: ReturnType<typeof setInterval> | null = null

function onEnded() {
  playing.value = false
  store.isPlaying = false
}

function play() {
  if (_playInterval) clearInterval(_playInterval)
  playing.value = true
  store.isPlaying = true

  const fps = sensorData.value?.fps ?? 30
  const maxTime = sensorData.value?.timestamps[sensorData.value.timestamps.length - 1] ?? 0

  if (cameraKeys.value.length) {
    // 재생 시작 전 올바른 위치로 seek (playing=true가 되기 전에)
    videoGrid.value?.seek(videoStartSec.value + currentTime.value)

    // 비디오의 실제 currentTime을 읽어 차트 동기화 (반복 seek 없음 → 부드러운 재생)
    _playInterval = setInterval(() => {
      if (!playing.value) { clearInterval(_playInterval!); _playInterval = null; return }
      const vidTime = videoGrid.value?.primaryCurrentTime()
      if (vidTime !== undefined) {
        const episodeTime = Math.max(0, vidTime - videoStartSec.value)
        currentTime.value = Math.min(episodeTime, maxTime)
        store.currentTime = currentTime.value
        if (currentTime.value >= maxTime) stop()
      }
    }, 1000 / fps)
    videoGrid.value?.play()
  } else {
    // 비디오 없을 때: 타이머로 currentTime 구동
    _playInterval = setInterval(() => {
      if (!playing.value) { clearInterval(_playInterval!); _playInterval = null; return }
      currentTime.value = Math.min(currentTime.value + 1 / fps, maxTime)
      store.currentTime = currentTime.value
      if (currentTime.value >= maxTime) stop()
    }, 1000 / fps)
  }
}

function pause() {
  if (_playInterval) { clearInterval(_playInterval); _playInterval = null }
  playing.value = false
  store.isPlaying = false
  videoGrid.value?.pause()
}

function stop() {
  if (_playInterval) { clearInterval(_playInterval); _playInterval = null }
  playing.value = false
  store.isPlaying = false
  currentTime.value = sensorData.value?.timestamps[0] ?? 0
  store.currentTime = currentTime.value
  // currentTime 변경 → VideoGrid watch(currentTime) → videoStartSec+0으로 자동 seek
  videoGrid.value?.pause()
}

function seekTo(t: number) {
  currentTime.value = t
  store.currentTime = t
  // VideoGrid watch(currentTime)이 videoStartSec+t로 자동 seek 처리
}

onMounted(loadData)

watch(
  () => [route.params.name, route.params.index],
  ([name, idx]) => {
    datasetName.value = decodeURIComponent(name as string)
    episodeIndex.value = parseInt(idx as string, 10)
    stop()
    loadData()
  },
)
</script>

<style scoped>
.vis-view {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: auto;
}

.loading,
.error {
  padding: 40px;
  text-align: center;
  color: #64748b;
  font-size: 14px;
}

.error {
  color: #f87171;
}

.charts {
  display: flex;
  flex-direction: column;
  gap: 0;
  border-top: 1px solid #1e293b;
}
</style>
