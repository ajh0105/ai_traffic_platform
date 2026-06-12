<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-6xl mx-auto px-6 py-4 flex justify-between items-center">
        <h1 class="text-xl font-bold text-blue-700">🤖 AI 교통 분석 플랫폼</h1>
        <div class="flex items-center gap-4">
          <span class="text-sm text-gray-600">{{ auth.username }}</span>
          <button @click="logout" class="text-sm text-gray-500 hover:text-red-500 transition">로그아웃</button>
        </div>
      </div>
    </header>

    <main class="max-w-6xl mx-auto px-6 py-8 space-y-8">

      <!-- 퀵 스탯 -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div v-for="stat in stats" :key="stat.label"
          class="bg-white rounded-2xl shadow-sm border border-gray-100 p-5">
          <p class="text-xs text-gray-400 mb-1">{{ stat.label }}</p>
          <p class="text-3xl font-bold text-gray-800">{{ stat.value }}</p>
        </div>
      </div>

      <!-- AI 핵심 기능 섹션 (인라인) -->
      <section class="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
        <div class="flex items-center justify-between mb-5">
          <h2 class="text-base font-bold text-gray-700 flex items-center gap-2">
            <span class="text-blue-600">🤖</span> AI 핵심 기능
          </h2>
          <button @click="router.push('/ai')"
            class="text-xs text-blue-500 hover:underline">
            상세 분석 리포트 →
          </button>
        </div>

        <div class="grid grid-cols-2 md:grid-cols-6 gap-3">
          <!-- YOLOv8n 모델 카드 (축소) -->
          <div class="col-span-2 md:col-span-2 bg-gradient-to-br from-blue-600 to-indigo-700 rounded-xl p-4 text-white">
            <p class="text-xs font-medium text-blue-200 mb-1">탐지 모델</p>
            <h3 class="text-xl font-bold mb-2">YOLOv8n</h3>
            <div class="space-y-1 text-xs text-blue-100">
              <div class="flex items-center gap-1.5"><span>📐</span><span>CSPDarknet</span></div>
              <div class="flex items-center gap-1.5"><span>🎯</span><span>640×640 입력</span></div>
              <div class="flex items-center gap-1.5"><span>🏷️</span><span>80클래스 탐지</span></div>
              <div class="flex items-center gap-1.5"><span>⚡</span><span>~5ms (CPU)</span></div>
            </div>
          </div>

          <!-- 차량 클래스 4종 -->
          <div v-for="cls in vehicleClasses" :key="cls.name"
            class="bg-gray-50 rounded-xl p-3 border border-gray-100 flex flex-col items-center text-center justify-center">
            <div class="text-3xl mb-1.5">{{ cls.icon }}</div>
            <p class="text-sm font-semibold text-gray-700">{{ cls.name }}</p>
            <p class="text-xs text-gray-400 mt-0.5">class {{ cls.id }}</p>
          </div>
        </div>
      </section>

      <!-- 기능 메뉴 카드 -->
      <section>
        <h2 class="text-base font-bold text-gray-700 mb-4">메뉴</h2>
        <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div v-for="menu in menus" :key="menu.title" @click="router.push(menu.path)"
            class="bg-white rounded-2xl shadow-sm border border-gray-100 p-5 cursor-pointer hover:shadow-md hover:border-blue-200 transition group">
            <div class="text-3xl mb-3 group-hover:scale-110 transition-transform inline-block">{{ menu.icon }}</div>
            <h3 class="font-semibold text-gray-800 mb-1">{{ menu.title }}</h3>
            <p class="text-xs text-gray-400 leading-relaxed">{{ menu.description }}</p>
          </div>
        </div>
      </section>

      <!-- API 문서 -->
      <div class="bg-white rounded-2xl shadow-sm border border-gray-100 p-5 flex items-center justify-between">
        <div>
          <p class="text-sm font-semibold text-gray-700">API 문서</p>
          <p class="text-xs text-gray-400 mt-0.5">FastAPI Swagger UI에서 전체 엔드포인트 테스트</p>
        </div>
        <a :href="apiDocsUrl" target="_blank"
          class="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-xl text-sm hover:bg-blue-700 transition">
          📄 문서 열기
        </a>
      </div>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import http from '@/api'

const router = useRouter()
const auth   = useAuthStore()

const apiDocsUrl = (import.meta.env.VITE_API_URL || 'http://localhost:8017') + '/docs'

const stats = ref([
  { label: '총 분석', value: '-' },
  { label: '총 차량', value: '-' },
  { label: '완료',    value: '-' },
  { label: '처리중',  value: '-' },
])

const vehicleClasses = [
  { icon: '🚗', name: '승용차',   id: 2 },
  { icon: '🏍', name: '오토바이', id: 3 },
  { icon: '🚌', name: '버스',     id: 5 },
  { icon: '🚛', name: '화물차',   id: 7 },
]

const menus = [
  { icon: '📊', title: '대시보드',      description: '영상 업로드 및 CCTV 실시간 분석',       path: '/dashboard' },
  { icon: '📁', title: '이력 관리',     description: '분석 이력 조회·삭제·Excel/JSON 내보내기', path: '/history' },
  { icon: '📡', title: 'CCTV 뷰어',   description: 'ITS API로 실시간 CCTV 영상 확인',        path: '/cctv-viewer' },
  { icon: '⚙️', title: '설정',         description: '프로필·비밀번호 변경',                   path: '/settings' },
  { icon: '🔗', title: 'API 연동',     description: '엔드포인트·코드 샘플',                   path: '/api' },
]

function logout() { auth.logout(); router.push('/login') }

async function loadSummary() {
  try {
    const { data } = await http.get('/api/v1/user/summary')
    stats.value = [
      { label: '총 분석', value: data.total_sessions },
      { label: '총 차량', value: data.total_vehicles.toLocaleString() },
      { label: '완료',    value: data.done_count },
      { label: '처리중',  value: data.processing_count },
    ]
  } catch {}
}

onMounted(loadSummary)
</script>
