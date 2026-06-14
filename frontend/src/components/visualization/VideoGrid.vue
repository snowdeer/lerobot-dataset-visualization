<template>
  <div class="video-grid">
    <div
      v-for="(url, key) in videoUrls"
      :key="key"
      class="video-wrap"
    >
      <div class="cam-label">{{ key }}</div>
      <video
        :ref="(el) => setVideoRef(key, el as HTMLVideoElement)"
        :src="url"
        class="video-el"
        preload="metadata"
        @loadedmetadata="onLoadedMetadata(key)"
        @ended="$emit('ended')"
        @error="onVideoError(key, $event)"
      />
      <div v-if="videoErrors[key]" class="video-error">{{ videoErrors[key] }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, watch, reactive } from 'vue'

const props = defineProps<{
  datasetName: string
  episodeIndex: number
  cameraKeys: string[]
  baseUrl: string
  currentTime: number
  playing: boolean
  videoStartSec?: number
}>()

const emit = defineEmits<{
  ended: []
}>()

const videoRefs = new Map<string, HTMLVideoElement>()
const videoErrors = reactive<Record<string, string>>({})

function setVideoRef(key: string, el: HTMLVideoElement | null) {
  if (el) videoRefs.set(key, el)
  else videoRefs.delete(key)
}

const videoUrls = computed(() => {
  const result: Record<string, string> = {}
  for (const key of props.cameraKeys) {
    const cam = key.replace(/\./g, '__')
    result[key] = `${props.baseUrl}/video/${encodeURIComponent(props.datasetName)}/${props.episodeIndex}/${cam}`
  }
  return result
})

function primary(): HTMLVideoElement | undefined {
  return videoRefs.values().next().value
}

function allVideos(): HTMLVideoElement[] {
  return Array.from(videoRefs.values())
}

function onLoadedMetadata(key: string) {
  const v = videoRefs.get(key)
  if (!v) return
  v.currentTime = (props.videoStartSec ?? 0) + props.currentTime
}

function onVideoError(key: string, event: Event) {
  const v = event.target as HTMLVideoElement
  const err = v.error
  if (err) {
    const messages: Record<number, string> = {
      1: '재생 중단됨',
      2: '네트워크 오류',
      3: '디코딩 오류 (AV1 코덱 미지원 — Chrome/Firefox 사용 권장)',
      4: '포맷 오류 (AV1 미지원)',
    }
    videoErrors[key] = messages[err.code] ?? `오류 코드: ${err.code}`
  }
}

watch(() => props.playing, (playing) => {
  if (playing) allVideos().forEach((v) => v.play().catch(() => {}))
  else allVideos().forEach((v) => v.pause())
})

// 재생 중에는 seek 하지 않음 — 비디오 자체 재생을 방해하지 않도록
// pause/stop 상태에서만 seek로 위치 동기화
watch(() => props.currentTime, (t) => {
  if (props.playing) return
  const startSec = props.videoStartSec ?? 0
  const absTime = startSec + t
  const p = primary()
  if (p && Math.abs(p.currentTime - absTime) > 0.1) {
    allVideos().forEach((v) => { v.currentTime = absTime })
  }
})

defineExpose({
  seek(t: number) {
    allVideos().forEach((v) => { v.currentTime = t })
  },
  play() {
    allVideos().forEach((v) => v.play().catch(() => {}))
  },
  pause() {
    allVideos().forEach((v) => v.pause())
  },
  primaryCurrentTime(): number | undefined {
    return primary()?.currentTime
  },
})
</script>

<style scoped>
.video-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px;
  background: #060d1a;
}

.video-wrap {
  flex: 1 1 240px;
  min-width: 180px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.cam-label {
  font-size: 11px;
  color: #475569;
  text-align: center;
}

.video-el {
  width: 100%;
  max-height: 240px;
  object-fit: contain;
  background: #000;
  border-radius: 4px;
}

.video-error {
  font-size: 11px;
  color: #f87171;
  text-align: center;
  padding: 4px;
}
</style>
