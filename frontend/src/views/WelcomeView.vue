<template>
  <div class="welcome">
    <div class="icon">🤖</div>
    <h2>LeRobot Dataset Viewer</h2>
    <p>왼쪽 사이드바에서 데이터셋을 선택하거나<br>HuggingFace에서 새 데이터셋을 다운로드하세요.</p>
    <div v-if="store.localDatasets.length === 0" class="hint">
      <span>저장된 데이터셋이 없습니다.</span><br>
      <span>사이드바 하단의 <strong>↓ HF 다운로드</strong> 버튼을 눌러 시작하세요.</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAppStore } from '@/stores/appStore'
const store = useAppStore()
</script>

<style scoped>
.welcome {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 12px;
  color: #64748b;
  text-align: center;
  padding: 40px;
}

.icon {
  font-size: 64px;
}

h2 {
  margin: 0;
  font-size: 22px;
  color: #94a3b8;
}

p {
  margin: 0;
  line-height: 1.7;
}

.hint {
  margin-top: 16px;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 8px;
  padding: 16px 24px;
  line-height: 1.8;
}

strong {
  color: #60a5fa;
}
</style>
