import { createRouter, createWebHistory } from 'vue-router'
import WelcomeView from '@/views/WelcomeView.vue'
import EpisodeListView from '@/views/EpisodeListView.vue'
import VisualizationView from '@/views/VisualizationView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: WelcomeView },
    { path: '/dataset/:name/episodes', component: EpisodeListView },
    { path: '/dataset/:name/episode/:index', component: VisualizationView },
  ],
})

export default router
