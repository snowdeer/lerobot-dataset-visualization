<template>
  <div class="episode-list">
    <div v-if="loading" class="placeholder">에피소드 로드 중...</div>
    <div v-else-if="error" class="error-msg">{{ error }}</div>
    <template v-else>
      <div class="list-header">
        <span>총 {{ total }}개 에피소드</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>번호</th>
              <th>길이(프레임)</th>
              <th>재생 시간</th>
              <th>태스크</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="ep in episodes"
              :key="ep.episode_index"
              :class="{ active: store.selectedEpisode?.episode_index === ep.episode_index }"
              @click="$emit('select', ep)"
            >
              <td>{{ ep.episode_index }}</td>
              <td>{{ ep.length }}</td>
              <td>{{ ep.duration_sec.toFixed(1) }}s</td>
              <td class="task-cell">{{ ep.tasks.join(', ') || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { EpisodeSummary } from '@/types'
import { useAppStore } from '@/stores/appStore'

defineProps<{
  episodes: EpisodeSummary[]
  total: number
  loading: boolean
  error: string
}>()

defineEmits<{ select: [ep: EpisodeSummary] }>()

const store = useAppStore()
</script>

<style scoped>
.episode-list {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.placeholder,
.error-msg {
  padding: 32px;
  color: #64748b;
  font-size: 14px;
}

.error-msg {
  color: #f87171;
}

.list-header {
  padding: 12px 20px;
  font-size: 12px;
  color: #64748b;
  border-bottom: 1px solid #1e293b;
}

.table-wrap {
  overflow: auto;
  flex: 1;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th {
  position: sticky;
  top: 0;
  background: #0f172a;
  padding: 10px 16px;
  text-align: left;
  font-size: 12px;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid #1e293b;
}

td {
  padding: 10px 16px;
  font-size: 13px;
  border-bottom: 1px solid #1a2742;
  white-space: nowrap;
}

.task-cell {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #94a3b8;
}

tr {
  cursor: pointer;
  transition: background 0.1s;
}

tr:hover td {
  background: #1e293b;
}

tr.active td {
  background: #1d3461;
}
</style>
