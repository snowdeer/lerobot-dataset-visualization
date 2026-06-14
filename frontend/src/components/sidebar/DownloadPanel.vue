<template>
  <div class="download-panel">
    <div class="panel-header">HuggingFace 데이터셋 다운로드</div>

    <div class="search-row">
      <input
        v-model="searchQuery"
        placeholder="검색 (예: so100)"
        @keyup.enter="search"
      />
      <button class="btn-search" :disabled="searching" @click="search">
        {{ searching ? '...' : '검색' }}
      </button>
    </div>

    <div v-if="searchError" class="error-msg">{{ searchError }}</div>

    <ul v-if="datasets.length" class="hub-list">
      <li
        v-for="ds in datasets"
        :key="ds.id"
        class="hub-item"
        @click="selectForDownload(ds.id)"
      >
        <div class="hub-id">{{ ds.id }}</div>
        <div class="hub-meta">
          {{ ds.downloads != null ? ds.downloads.toLocaleString() + ' downloads' : '' }}
        </div>
      </li>
    </ul>
    <div v-else-if="!searching && searchQuery" class="placeholder">검색 결과 없음</div>

  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { useAppStore } from '@/stores/appStore'
import { api } from '@/api/client'
import type { HubDataset, DownloadJob } from '@/types'

const emit = defineEmits<{ downloaded: [] }>()

const store = useAppStore()
const searchQuery = ref('')
const datasets = ref<HubDataset[]>([])
const searching = ref(false)
const searchError = ref('')

const pollIntervals = new Map<string, ReturnType<typeof setInterval>>()

async function search() {
  searching.value = true
  searchError.value = ''
  try {
    const res = await api.getHubDatasets(searchQuery.value)
    datasets.value = res.datasets
  } catch (e: unknown) {
    searchError.value = e instanceof Error ? e.message : '검색 실패'
  } finally {
    searching.value = false
  }
}

async function selectForDownload(repoId: string) {
  try {
    const { job_id } = await api.startDownload(repoId)
    const job: DownloadJob = { job_id, repo_id: repoId, status: 'pending', progress: 0, error: null }
    store.downloadJobs[job_id] = job
    pollJob(job_id)
  } catch (e: unknown) {
    searchError.value = e instanceof Error ? e.message : '다운로드 시작 실패'
  }
}

function pollJob(jobId: string) {
  const interval = setInterval(async () => {
    try {
      const status = await api.getDownloadStatus(jobId)
      store.downloadJobs[jobId] = status
      if (status.status === 'complete') {
        clearInterval(interval)
        pollIntervals.delete(jobId)
        emit('downloaded')
      } else if (status.status === 'error') {
        clearInterval(interval)
        pollIntervals.delete(jobId)
      }
    } catch {
      clearInterval(interval)
      pollIntervals.delete(jobId)
    }
  }, 2000)
  pollIntervals.set(jobId, interval)
}

onUnmounted(() => {
  pollIntervals.forEach((interval) => clearInterval(interval))
})
</script>

<style scoped>
.download-panel {
  border-top: 1px solid #334155;
  background: #0f172a;
  max-height: 320px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 0;
}

.panel-header {
  padding: 10px 16px 6px;
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.search-row {
  display: flex;
  gap: 6px;
  padding: 6px 16px;
}

.search-row input {
  flex: 1;
  font-size: 12px;
}

.btn-search {
  background: #1e40af;
  color: #bfdbfe;
  font-size: 12px;
  padding: 4px 10px;
}

.hub-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.hub-item {
  padding: 7px 16px;
  cursor: pointer;
  border-bottom: 1px solid #1a2742;
  transition: background 0.1s;
}

.hub-item:hover {
  background: #1e293b;
}

.hub-id {
  font-size: 12px;
  color: #93c5fd;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.hub-meta {
  font-size: 11px;
  color: #475569;
}

.placeholder {
  padding: 12px 16px;
  font-size: 12px;
  color: #475569;
}

.error-msg {
  padding: 6px 16px;
  font-size: 12px;
  color: #f87171;
}

</style>
