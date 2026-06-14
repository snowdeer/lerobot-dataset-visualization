<template>
  <div class="view">
    <div class="view-header">
      <h1>{{ datasetName }}</h1>
      <span class="badge">{{ store.selectedDataset?.robot_type }}</span>
    </div>
    <EpisodeList
      :episodes="episodes"
      :total="total"
      :loading="loading"
      :error="error"
      @select="selectEpisode"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from '@/stores/appStore'
import { api } from '@/api/client'
import EpisodeList from '@/components/episodes/EpisodeList.vue'
import type { EpisodeSummary } from '@/types'

const route = useRoute()
const router = useRouter()
const store = useAppStore()

const datasetName = ref(decodeURIComponent(route.params.name as string))
const episodes = ref<EpisodeSummary[]>([])
const total = ref(0)
const loading = ref(false)
const error = ref('')

async function loadEpisodes() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.getEpisodes(datasetName.value)
    episodes.value = res.episodes
    total.value = res.total
    store.episodes = res.episodes
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : '에피소드 로드 실패'
  } finally {
    loading.value = false
  }
}

function selectEpisode(ep: EpisodeSummary) {
  store.selectEpisode(ep)
  router.push(`/dataset/${encodeURIComponent(datasetName.value)}/episode/${ep.episode_index}`)
}

onMounted(loadEpisodes)
watch(() => route.params.name, (n) => {
  datasetName.value = decodeURIComponent(n as string)
  loadEpisodes()
})
</script>

<style scoped>
.view {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.view-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 24px 12px;
  border-bottom: 1px solid #1e293b;
}

.view-header h1 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #e2e8f0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.badge {
  flex-shrink: 0;
  background: #1e3a5f;
  color: #93c5fd;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
}
</style>
