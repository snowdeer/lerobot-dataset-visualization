<template>
  <div class="layout">
    <aside class="sidebar">
      <DatasetSidebar />
    </aside>
    <main class="main-content">
      <RouterView />
    </main>
  </div>
  <DownloadModal />
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router'
import DatasetSidebar from '@/components/sidebar/DatasetSidebar.vue'
import DownloadModal from '@/components/DownloadModal.vue'
</script>

<style scoped>
.layout {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: 280px;
  flex-shrink: 0;
  background: #1e293b;
  border-right: 1px solid #334155;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.main-content {
  flex: 1;
  overflow: auto;
  background: #0f172a;
}
</style>
