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
        @timeupdate="onTimeUpdate"
        @ended="$emit('ended')"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'

const props = defineProps<{
  datasetName: string
  episodeIndex: number
  cameraKeys: string[]
  baseUrl: string
  currentTime: number
  playing: boolean
}>()

const emit = defineEmits<{
  timeupdate: [t: number]
  ended: []
}>()

const videoRefs = new Map<string, HTMLVideoElement>()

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

function onTimeUpdate() {
  const p = primary()
  if (p) emit('timeupdate', p.currentTime)
}

watch(() => props.playing, (playing) => {
  if (playing) allVideos().forEach((v) => v.play())
  else allVideos().forEach((v) => v.pause())
})

watch(() => props.currentTime, (t) => {
  const p = primary()
  if (p && Math.abs(p.currentTime - t) > 0.1) {
    allVideos().forEach((v) => { v.currentTime = t })
  }
})

defineExpose({
  seek(t: number) {
    allVideos().forEach((v) => { v.currentTime = t })
  },
  stop() {
    allVideos().forEach((v) => { v.pause(); v.currentTime = 0 })
  },
  play() {
    allVideos().forEach((v) => v.play())
  },
  pause() {
    allVideos().forEach((v) => v.pause())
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
</style>
