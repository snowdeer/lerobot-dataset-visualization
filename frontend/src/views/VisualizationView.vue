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
        @timeupdate="onTimeUpdate"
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

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    cameraKeys.value = store.selectedDataset?.camera_keys ?? []

    const data = await api.getSensorData(datasetName.value, episodeIndex.value)
    sensorData.value = data
    currentTime.value = data.timestamps[0] ?? 0
    store.sensorData = data
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '데이터 로드 실패'
  } finally {
    loading.value = false
  }
}

function onTimeUpdate(t: number) {
  currentTime.value = t
  store.currentTime = t
}

function onEnded() {
  playing.value = false
  store.isPlaying = false
}

function play() {
  playing.value = true
  store.isPlaying = true
  videoGrid.value?.play()
  if (!cameraKeys.value.length) {
    // 비디오 없는 경우: 내부 타이머로 currentTime 진행
    const fps = sensorData.value?.fps ?? 30
    const maxTime = sensorData.value?.timestamps.at(-1) ?? 0
    const interval = setInterval(() => {
      if (!playing.value) { clearInterval(interval); return }
      currentTime.value = Math.min(currentTime.value + 1 / fps, maxTime)
      store.currentTime = currentTime.value
      if (currentTime.value >= maxTime) { stop(); clearInterval(interval) }
    }, 1000 / fps)
  }
}

function pause() {
  playing.value = false
  store.isPlaying = false
  videoGrid.value?.pause()
}

function stop() {
  playing.value = false
  store.isPlaying = false
  currentTime.value = sensorData.value?.timestamps[0] ?? 0
  store.currentTime = currentTime.value
  videoGrid.value?.stop()
}

function seekTo(t: number) {
  currentTime.value = t
  store.currentTime = t
  videoGrid.value?.seek(t)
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
