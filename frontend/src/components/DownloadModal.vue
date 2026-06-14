<template>
  <Teleport to="body">
    <div v-if="activeJobs.length" class="modal-backdrop">
      <div class="modal">
        <div class="modal-title">다운로드 중</div>
        <div class="job-list">
          <div v-for="job in activeJobs" :key="job.job_id" class="job-row">
            <div class="job-repo">{{ job.repo_id }}</div>

            <template v-if="job.status === 'downloading' || job.status === 'pending'">
              <div class="progress-track">
                <div class="progress-fill" :style="{ width: job.progress * 100 + '%' }" />
              </div>
              <div class="progress-label">
                {{ job.status === 'pending' ? '준비 중...' : (job.progress * 100).toFixed(0) + '%' }}
              </div>
            </template>

            <template v-else-if="job.status === 'complete'">
              <div class="status-done">완료</div>
            </template>

            <template v-else-if="job.status === 'error'">
              <div class="status-error">오류: {{ job.error }}</div>
            </template>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useAppStore } from '@/stores/appStore'

const store = useAppStore()

const activeJobs = computed(() =>
  Object.values(store.downloadJobs).filter(
    (j) => j.status === 'pending' || j.status === 'downloading',
  ),
)
</script>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  padding: 24px;
  pointer-events: none;
  z-index: 100;
}

.modal {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 10px;
  padding: 20px 24px;
  min-width: 340px;
  max-width: 480px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
  pointer-events: auto;
}

.modal-title {
  font-size: 13px;
  font-weight: 600;
  color: #94a3b8;
  margin-bottom: 16px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.job-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.job-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.job-repo {
  font-size: 13px;
  color: #e2e8f0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.progress-track {
  height: 6px;
  background: #0f172a;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6, #60a5fa);
  border-radius: 3px;
  transition: width 0.4s ease;
  min-width: 4px;
}

.progress-label {
  font-size: 12px;
  color: #60a5fa;
  text-align: right;
}

.status-done {
  font-size: 12px;
  color: #4ade80;
}

.status-error {
  font-size: 12px;
  color: #f87171;
}
</style>
