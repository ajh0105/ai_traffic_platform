import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/login',       component: () => import('@/views/LoginView.vue') },
  { path: '/',            component: () => import('@/views/MainView.vue'),           meta: { requiresAuth: true } },
  { path: '/dashboard',   component: () => import('@/views/TrafficDashboard.vue'),   meta: { requiresAuth: true } },
  { path: '/ai',          component: () => import('@/views/AiFeatureView.vue'),      meta: { requiresAuth: true } },
  { path: '/settings',    component: () => import('@/views/SettingsView.vue'),       meta: { requiresAuth: true } },
  { path: '/history',     component: () => import('@/views/HistoryView.vue'),        meta: { requiresAuth: true } },
  { path: '/api',         component: () => import('@/views/ApiIntegrationView.vue'), meta: { requiresAuth: true } },
  { path: '/cctv-viewer', component: () => import('@/views/CctvViewer.vue'),         meta: { requiresAuth: true } },
  { path: '/export',      component: () => import('@/views/ExportView.vue'),         meta: { requiresAuth: true } },
]

// GitHub Pages는 서버 사이드 라우팅 미지원 → 프로덕션에서는 Hash History 사용
const router = createRouter({
  history: import.meta.env.PROD ? createWebHashHistory() : createWebHistory(),
  routes,
})

router.beforeEach(to => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuth) return '/login'
})

export default router
