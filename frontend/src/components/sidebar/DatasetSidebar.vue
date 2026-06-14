<template>
  <div class="sidebar-inner">
    <div class="sidebar-header">
      <h2>LeRobot</h2>
      <span class="subtitle">Dataset Viewer</span>
    </div>

    <div class="section-label">로컬 데이터셋</div>

    <div v-if="loading" class="placeholder">불러오는 중...</div>
    <div v-else-if="error" class="error-msg">{{ error }}</div>
    <ul v-else-if="store.localDatasets.length" class="dataset-list">
      <li
        v-for="ds in store.localDatasets"
        :key="ds.name"
        :class="['dataset-item', { active: store.selectedDataset?.name === ds.name }]"
        @click="selectDataset(ds.name)"
      >
        <div class="ds-name" :title="ds.name">{{ ds.name }}</div>
        <div class="ds-meta">{{ ds.episode_count }}개 에피소드 · {{ ds.robot_type }}</div>
      </li>
    </ul>
    <div v-else class="placeholder">저장된 데이터셋 없음</div>

    <div class="sidebar-footer">
      <button class="btn-download" @click="showDownload = !showDownload">
        {{ showDownload ? '▲ 닫기' : '↓ HF 다운로드' }}
      </button>
    </div>

    <DownloadPanel v-if="showDownload" @downloaded="refreshDatasets" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/appStore'
import { api } from '@/api/client'
import DownloadPanel from './DownloadPanel.vue'

const store = useAppStore()
const router = useRouter()
const loading = ref(false)
const error = ref('')
const showDownload = ref(false)

async function refreshDatasets() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.getLocalDatasets()
    store.localDatasets = res.datasets
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '데이터셋 로드 실패'
  } finally {
    loading.value = false
  }
}

async function selectDataset(name: string) {
  try {
    const info = await api.getLocalDatasetInfo(name)
    store.selectDataset(info)
    router.push(`/dataset/${encodeURIComponent(name)}/episodes`)
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '데이터셋 로드 실패'
  }
}

onMounted(refreshDatasets)
</script>

<style scoped>
.sidebar-inner {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #334155;
}

.sidebar-header h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  color: #60a5fa;
}

.subtitle {
  font-size: 11px;
  color: #64748b;
}

.section-label {
  padding: 12px 16px 6px;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #64748b;
}

.dataset-list {
  list-style: none;
  margin: 0;
  padding: 0;
  flex: 1;
  overflow-y: auto;
}

.dataset-item {
  padding: 10px 16px;
  cursor: pointer;
  border-left: 3px solid transparent;
  transition: background 0.1s;
}

.dataset-item:hover {
  background: #263248;
}

.dataset-item.active {
  background: #1d3461;
  border-left-color: #60a5fa;
}

.ds-name {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #e2e8f0;
}

.ds-meta {
  font-size: 11px;
  color: #64748b;
  margin-top: 2px;
}

.placeholder,
.error-msg {
  padding: 16px;
  font-size: 13px;
  color: #64748b;
}

.error-msg {
  color: #f87171;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid #334155;
}

.btn-download {
  width: 100%;
  background: #1e40af;
  color: #bfdbfe;
  padding: 8px;
  font-size: 13px;
}

.btn-download:hover {
  background: #1d4ed8;
}
</style>
