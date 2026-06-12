<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-3xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-800">📤 내보내기</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-xl hover:bg-gray-200 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-3xl mx-auto px-6 py-8 space-y-6">

      <!-- 형식 선택 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">내보내기 형식</h2>
        <div class="grid grid-cols-2 gap-3">
          <button v-for="f in formats" :key="f.value" @click="format = f.value"
            :class="['flex items-start gap-3 p-4 rounded-xl border-2 transition text-left',
                     format === f.value ? 'border-blue-500 bg-blue-50' : 'border-gray-100 hover:border-gray-200']">
            <span class="text-2xl shrink-0">{{ f.icon }}</span>
            <div>
              <p class="font-semibold text-sm text-gray-800">{{ f.label }}</p>
              <p class="text-xs text-gray-400 mt-0.5">{{ f.desc }}</p>
            </div>
            <span v-if="format === f.value" class="ml-auto text-blue-500 shrink-0">✓</span>
          </button>
        </div>
      </section>

      <!-- 세션 선택 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="font-bold text-gray-800">세션 선택</h2>
          <div class="flex gap-2">
            <button @click="selectAll" class="text-xs text-blue-500 hover:underline">전체 선택</button>
            <span class="text-gray-200">|</span>
            <button @click="clearAll" class="text-xs text-gray-400 hover:underline">전체 해제</button>
          </div>
        </div>

        <div v-if="loading" class="text-center py-8 text-gray-400 text-sm">불러오는 중...</div>

        <div v-else-if="!sessions.length" class="text-center py-8 text-gray-400 text-sm">
          완료된 분석 세션이 없습니다.
        </div>

        <div v-else class="space-y-2">
          <label v-for="s in sessions" :key="s.id"
            class="flex items-center gap-3 p-3 rounded-xl hover:bg-gray-50 cursor-pointer transition">
            <input type="checkbox" :value="s.id" v-model="selected"
              class="w-4 h-4 accent-blue-500"/>
            <div class="flex-1 min-w-0">
              <p class="text-sm font-medium text-gray-700 truncate">{{ s.location_name }}</p>
              <p class="text-xs text-gray-400">
                {{ formatDate(s.created_at) }}
                <span v-if="s.duration_sec" class="ml-2">· {{ s.duration_sec }}초</span>
                <span v-if="s.total_vehicles" class="ml-2 text-blue-400">· {{ s.total_vehicles }}대</span>
              </p>
            </div>
            <span class="bg-green-100 text-green-700 text-xs px-2 py-0.5 rounded-full shrink-0">완료</span>
          </label>
        </div>
      </section>

      <!-- 내보내기 버튼 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div class="flex items-center justify-between mb-3">
          <div>
            <p class="text-sm text-gray-600">
              <span class="font-semibold text-gray-800">{{ selected.length }}</span>개 세션 선택됨
              <span class="text-gray-400 ml-2">· {{ format.toUpperCase() }} 형식</span>
            </p>
            <p class="text-xs text-gray-400 mt-0.5">선택하지 않으면 전체 세션이 내보내집니다.</p>
          </div>
          <button @click="doExport" :disabled="!sessions.length"
            class="flex items-center gap-2 px-5 py-2.5 bg-blue-600 text-white text-sm rounded-xl hover:bg-blue-700 disabled:opacity-40 transition">
            ↓ 다운로드
          </button>
        </div>

        <!-- 미리보기 -->
        <div v-if="format === 'csv'" class="mt-4 overflow-x-auto rounded-xl bg-gray-50 border border-gray-100 p-4">
          <p class="text-xs text-gray-400 mb-2">Excel 컬럼 미리보기 (나눔고딕 · 파란 헤더 행)</p>
          <code class="text-xs font-mono text-gray-600">
            세션ID | 지점명 | 시각 | 승용차 | 버스 | 화물차 | 오토바이 | 혼잡도
          </code>
        </div>
        <div v-else class="mt-4 overflow-x-auto rounded-xl bg-gray-50 border border-gray-100 p-4">
          <p class="text-xs text-gray-400 mb-2">JSON 구조 미리보기</p>
          <pre class="text-xs font-mono text-gray-600">{{ jsonPreview }}</pre>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/api'

const router  = useRouter()
const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8017'

const sessions = ref([])
const loading  = ref(true)
const selected = ref([])
const format   = ref('csv')

const formats = [
  { value: 'csv',  icon: '📊', label: 'Excel (.xlsx)', desc: '나눔고딕 적용 · 엑셀에서 바로 열기 가능' },
  { value: 'json', icon: '📋', label: 'JSON',         desc: '개발자용, 세션별 계층 구조 포함' },
]

const jsonPreview = `[
  {
    "session_id": 1,
    "location_name": "강남대로",
    "stats": [
      { "timestamp": "...", "car": 5,
        "bus": 1, "truck": 0,
        "motorcycle": 2,
        "congestion_level": 1 }
    ]
  }
]`

async function load() {
  try {
    const { data } = await http.get('/api/v1/history')
    sessions.value = (data.sessions ?? []).filter(s => s.status === 'DONE')
  } finally {
    loading.value = false
  }
}

function selectAll() { selected.value = sessions.value.map(s => s.id) }
function clearAll()  { selected.value = [] }

function doExport() {
  const ids    = selected.value.join(',')
  const query  = ids ? `?session_ids=${ids}` : ''
  const url    = `${baseUrl}/api/v1/export/${format.value}${query}`
  const token  = localStorage.getItem('access_token')

  // fetch로 Blob 다운로드 (Authorization 헤더 필요)
  fetch(url, { headers: { Authorization: `Bearer ${token}` } })
    .then(r => r.blob())
    .then(blob => {
      const ext  = format.value === 'csv' ? 'xlsx' : 'json'
      const name = `traffic_stats_${new Date().toISOString().slice(0,10)}.${ext}`
      const a    = document.createElement('a')
      a.href     = URL.createObjectURL(blob)
      a.download = name
      a.click()
      URL.revokeObjectURL(a.href)
    })
}

function formatDate(dt) {
  if (!dt) return '-'
  const utc = dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z'
  return new Date(utc).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
</script>
