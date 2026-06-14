<template>
  <div class="controls">
    <div class="btn-group">
      <button v-if="!playing" class="btn-play" @click="$emit('play')">▶ Play</button>
      <button v-else class="btn-pause" @click="$emit('pause')">⏸ Pause</button>
      <button class="btn-stop" @click="$emit('stop')">⏹ Stop</button>
    </div>
    <div class="progress-wrap">
      <span class="time-label">{{ fmt(currentTime) }}</span>
      <input
        type="range"
        class="progress-bar"
        :min="0"
        :max="duration"
        :step="0.033"
        :value="currentTime"
        @input="onScrub"
      />
      <span class="time-label">{{ fmt(duration) }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  playing: boolean
  currentTime: number
  duration: number
}>()

const emit = defineEmits<{
  play: []
  pause: []
  stop: []
  seek: [t: number]
}>()

function onScrub(e: Event) {
  emit('seek', parseFloat((e.target as HTMLInputElement).value))
}

function fmt(s: number): string {
  const m = Math.floor(s / 60)
  const sec = Math.floor(s % 60)
  return `${m}:${sec.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.controls {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 10px 16px;
  background: #0a1628;
  border-top: 1px solid #1e293b;
}

.btn-group {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.btn-play {
  background: #1d4ed8;
  color: #bfdbfe;
}
.btn-play:hover { background: #2563eb; }

.btn-pause {
  background: #92400e;
  color: #fde68a;
}
.btn-pause:hover { background: #b45309; }

.btn-stop {
  background: #1e293b;
  color: #94a3b8;
}
.btn-stop:hover { background: #334155; }

.progress-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-bar {
  flex: 1;
  appearance: none;
  height: 4px;
  background: #334155;
  border-radius: 2px;
  outline: none;
  cursor: pointer;
}

.progress-bar::-webkit-slider-thumb {
  appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #60a5fa;
  cursor: pointer;
}

.time-label {
  font-size: 12px;
  color: #64748b;
  min-width: 36px;
  text-align: center;
}
</style>
