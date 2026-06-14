<template>
  <div class="sidebar-inner">
    <div class="sidebar-header">
      <h2>LeRobot</h2>
      <span class="subtitle">Dataset Viewer</span>
    </div>

    <!-- 데이터셋 섹션 -->
    <div class="section-header">
      <span class="section-label">로컬 데이터셋</span>
      <button class="btn-refresh" :disabled="loading" title="새로고침" @click="refreshDatasets">↺</button>
    </div>
    <div v-if="loading" class="placeholder">불러오는 중...</div>
    <div v-else-if="error" class="error-msg">{{ error }}</div>
    <ul v-else-if="store.localDatasets.length" :class="['dataset-list', { compact: !!store.selectedDataset }]">
      <li
        v-for="ds in store.localDatasets"
        :key="ds.name"
        :class="['dataset-item', { active: store.selectedDataset?.name === ds.name, invalid: !ds.is_valid }]"
        @click="ds.is_valid ? selectDataset(ds.name) : null"
      >
        <div class="ds-name" :title="ds.name">{{ ds.name }}</div>
        <div class="ds-meta">
          <template v-if="ds.is_valid">{{ ds.episode_count }}개 · {{ ds.robot_type }}</template>
          <template v-else>LeRobot 형식 아님</template>
        </div>
      </li>
    </ul>
    <div v-else class="placeholder">저장된 데이터셋 없음</div>

    <!-- 에피소드 섹션 -->
    <template v-if="store.selectedDataset">
      <div class="section-header episode-section-header">
        <span class="section-label">에피소드</span>
        <span class="ep-count-badge">{{ epTotal }}개</span>
      </div>
      <div v-if="epLoading" class="placeholder">로드 중...</div>
      <div v-else-if="epError" class="error-msg">{{ epError }}</div>
      <ul v-else class="episode-list">
        <li
          v-for="ep in episodes"
          :key="ep.episode_index"
          :class="['episode-item', { active: store.selectedEpisode?.episode_index === ep.episode_index }]"
          @click="selectEpisode(ep)"
        >
          <span class="ep-num">#{{ ep.episode_index }}</span>
          <span class="ep-dur">{{ ep.duration_sec.toFixed(1) }}s</span>
          <span v-if="ep.tasks[0]" class="ep-task">{{ ep.tasks[0] }}</span>
        </li>
      </ul>
    </template>

    <div class="sidebar-footer">
      <button class="btn-download" @click="showDownload = !showDownload">
        {{ showDownload ? '▲ 닫기' : '↓ HF 다운로드' }}
      </button>
    </div>

    <DownloadPanel v-if="showDownload" @downloaded="refreshDatasets" />
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/appStore'
import { api } from '@/api/client'
import DownloadPanel from './DownloadPanel.vue'
import type { EpisodeSummary } from '@/types'

const store = useAppStore()
const router = useRouter()
const loading = ref(false)
const error = ref('')
const showDownload = ref(false)

const episodes = ref<EpisodeSummary[]>([])
const epTotal = ref(0)
const epLoading = ref(false)
const epError = ref('')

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

async function loadEpisodes(name: string) {
  epLoading.value = true
  epError.value = ''
  episodes.value = []
  try {
    const res = await api.getEpisodes(name)
    episodes.value = res.episodes
    epTotal.value = res.total
    store.episodes = res.episodes
  } catch (e: unknown) {
    epError.value = e instanceof Error ? e.message : '에피소드 로드 실패'
  } finally {
    epLoading.value = false
  }
}

async function selectDataset(name: string) {
  try {
    const info = await api.getLocalDatasetInfo(name)
    store.selectDataset(info)
    await loadEpisodes(name)
    router.push(`/dataset/${encodeURIComponent(name)}/episodes`)
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '데이터셋 로드 실패'
  }
}

function selectEpisode(ep: EpisodeSummary) {
  if (!store.selectedDataset) return
  store.selectEpisode(ep)
  router.push(`/dataset/${encodeURIComponent(store.selectedDataset.name)}/episode/${ep.episode_index}`)
}

// 페이지 새로고침 등으로 selectedDataset은 있으나 episodes가 없을 때 복원
watch(() => store.selectedDataset, (ds) => {
  if (ds && episodes.value.length === 0) {
    loadEpisodes(ds.name)
  }
}, { immediate: true })

onMounted(refreshDatasets)
</script>

<style scoped>
.sidebar-inner {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #334155;
  flex-shrink: 0;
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

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px 6px 16px;
  flex-shrink: 0;
}

.episode-section-header {
  border-top: 1px solid #1e293b;
  margin-top: 4px;
}

.section-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #64748b;
}

.ep-count-badge {
  font-size: 11px;
  color: #475569;
}

.btn-refresh {
  background: none;
  border: none;
  color: #475569;
  font-size: 15px;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
  line-height: 1;
}

.btn-refresh:hover {
  color: #94a3b8;
  background: #1e293b;
}

.btn-refresh:disabled {
  opacity: 0.4;
  cursor: default;
}

/* 데이터셋 선택 전: 전체 공간 */
.dataset-list {
  list-style: none;
  margin: 0;
  padding: 0;
  flex: 1;
  overflow-y: auto;
}

/* 데이터셋 선택 후: 높이 제한 */
.dataset-list.compact {
  flex: none;
  max-height: 180px;
}

.dataset-item {
  padding: 8px 16px;
  cursor: pointer;
  border-left: 3px solid transparent;
  transition: background 0.1s;
}

.dataset-item:hover:not(.invalid) {
  background: #263248;
}

.dataset-item.active {
  background: #1d3461;
  border-left-color: #60a5fa;
}

.dataset-item.invalid {
  opacity: 0.5;
  cursor: default;
}

.ds-name {
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #e2e8f0;
}

.ds-meta {
  font-size: 11px;
  color: #64748b;
  margin-top: 1px;
}

/* 에피소드 리스트 */
.episode-list {
  list-style: none;
  margin: 0;
  padding: 0;
  flex: 1;
  overflow-y: auto;
  min-height: 0;
}

.episode-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 16px;
  cursor: pointer;
  border-left: 3px solid transparent;
  transition: background 0.1s;
}

.episode-item:hover {
  background: #263248;
}

.episode-item.active {
  background: #1d3461;
  border-left-color: #60a5fa;
}

.ep-num {
  font-size: 12px;
  font-weight: 600;
  color: #93c5fd;
  min-width: 36px;
}

.ep-dur {
  font-size: 11px;
  color: #64748b;
  min-width: 40px;
}

.ep-task {
  font-size: 11px;
  color: #475569;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.placeholder,
.error-msg {
  padding: 12px 16px;
  font-size: 13px;
  color: #64748b;
}

.error-msg {
  color: #f87171;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid #334155;
  flex-shrink: 0;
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
