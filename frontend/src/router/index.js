import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/login',     component: () => import('@/views/LoginView.vue') },
  { path: '/',          component: () => import('@/views/MainView.vue'),        meta: { requiresAuth: true } },
  { path: '/dashboard', component: () => import('@/views/TrafficDashboard.vue'), meta: { requiresAuth: true } },
  { path: '/ai',       component: () => import('@/views/AiFeatureView.vue'),  meta: { requiresAuth: true } },
  { path: '/settings', component: () => import('@/views/SettingsView.vue'),    meta: { requiresAuth: true } },
  { path: '/history',  component: () => import('@/views/HistoryView.vue'),          meta: { requiresAuth: true } },
  { path: '/api',          component: () => import('@/views/ApiIntegrationView.vue'),  meta: { requiresAuth: true } },
  { path: '/cctv-viewer', component: () => import('@/views/CctvViewer.vue'),          meta: { requiresAuth: true } },
]

const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach(to => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuth) return '/login'
})
export default router
