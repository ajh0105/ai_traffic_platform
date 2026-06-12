<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-800">📁 이력 관리</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-xl hover:bg-gray-200 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-5xl mx-auto px-6 py-8">

      <!-- 필터 + 요약 -->
      <div class="flex flex-wrap items-center gap-3 mb-6">
        <button v-for="f in filters" :key="f.value" @click="activeFilter = f.value"
          :class="['px-4 py-1.5 rounded-full text-sm font-medium transition',
                   activeFilter === f.value ? 'bg-blue-600 text-white' : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50']">
          {{ f.label }}
          <span class="ml-1 opacity-70">{{ filterCount(f.value) }}</span>
        </button>
        <span class="ml-auto text-sm text-gray-400">총 {{ filteredSessions.length }}건</span>
      </div>

      <!-- 로딩 -->
      <div v-if="loading" class="text-center py-16 text-gray-400">불러오는 중...</div>

      <!-- 빈 상태 -->
      <div v-else-if="!filteredSessions.length"
        class="text-center py-16 text-gray-400 bg-white rounded-2xl border border-gray-100">
        <p class="text-4xl mb-3">📭</p>
        <p class="text-sm">{{ activeFilter === 'ALL' ? '분석 이력이 없습니다.' : '해당 상태의 이력이 없습니다.' }}</p>
      </div>

      <!-- 세션 목록 -->
      <div v-else class="space-y-3">
        <div v-for="s in filteredSessions" :key="s.id"
          class="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">

          <!-- 세션 헤더 -->
          <div class="flex items-center gap-4 p-5 cursor-pointer hover:bg-gray-50 transition"
            @click="toggleDetail(s.id)">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-1">
                <span class="font-semibold text-gray-800 truncate">{{ s.location_name }}</span>
                <span :class="statusClass(s.status)" class="px-2 py-0.5 rounded-full text-xs font-medium shrink-0">
                  {{ statusLabel(s.status) }}
                </span>
              </div>
              <div class="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-400">
                <span>{{ formatDate(s.created_at) }}</span>
                <span v-if="s.cctv_name" class="text-indigo-500 font-medium">📡 {{ s.cctv_name }}</span>
                <span v-if="s.duration_sec">{{ s.duration_sec }}초</span>
                <span v-if="s.total_frames">{{ s.total_frames.toLocaleString() }} 프레임</span>
                <span v-if="s.total_vehicles" class="text-blue-500 font-medium">총 {{ s.total_vehicles }}대 감지</span>
              </div>
            </div>

            <div class="flex items-center gap-2 shrink-0">
              <template v-if="s.status === 'DONE'">
                <button @click.stop="exportSession(s.id, 'csv')"
                  class="px-3 py-1.5 text-xs text-blue-500 border border-blue-100 rounded-lg hover:bg-blue-50 transition">
                  Excel
                </button>
                <button @click.stop="exportSession(s.id, 'json')"
                  class="px-3 py-1.5 text-xs text-gray-500 border border-gray-100 rounded-lg hover:bg-gray-50 transition">
                  JSON
                </button>
              </template>
              <button @click.stop="confirmDelete(s.id)"
                class="px-3 py-1.5 text-xs text-red-400 border border-red-100 rounded-lg hover:bg-red-50 transition">
                삭제
              </button>
              <span class="text-gray-300 text-lg">{{ openId === s.id ? '▲' : '▼' }}</span>
            </div>
          </div>

          <!-- 상세 통계 (펼치기) -->
          <div v-if="openId === s.id" class="border-t border-gray-100">
            <div v-if="detailLoading" class="p-5 text-sm text-gray-400 text-center">불러오는 중...</div>
            <div v-else-if="detail && detail.stats.length" class="p-5">
              <!-- 요약 카드 -->
              <div class="grid grid-cols-4 gap-3 mb-5">
                <div v-for="(v, k) in detailSummary" :key="k" class="bg-gray-50 rounded-xl p-3 text-center">
                  <p class="text-xs text-gray-400 mb-1">{{ k }}</p>
                  <p class="text-xl font-bold text-gray-800">{{ v }}</p>
                </div>
              </div>
              <!-- 통계 테이블 -->
              <div class="overflow-x-auto">
                <table class="w-full text-sm">
                  <thead>
                    <tr class="text-gray-400 border-b text-left">
                      <th class="py-2 font-medium">시각</th>
                      <th class="text-right font-medium">승용차</th>
                      <th class="text-right font-medium">버스</th>
                      <th class="text-right font-medium">화물차</th>
                      <th class="text-right font-medium">오토바이</th>
                      <th class="text-right font-medium">혼잡도</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="st in detail.stats" :key="st.timestamp" class="border-b hover:bg-gray-50">
                      <td class="py-2 text-gray-500">{{ formatTime(st.timestamp) }}</td>
                      <td class="text-right text-gray-700">{{ st.car }}</td>
                      <td class="text-right text-gray-700">{{ st.bus }}</td>
                      <td class="text-right text-gray-700">{{ st.truck }}</td>
                      <td class="text-right text-gray-700">{{ st.motorcycle }}</td>
                      <td class="text-right">
                        <span :class="congestionClass(st.congestion)" class="font-medium">
                          {{ ['원활','서행','혼잡','정체'][st.congestion] ?? '원활' }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
            <div v-else class="p-5 text-sm text-gray-400 text-center">통계 데이터가 없습니다.</div>
          </div>
        </div>
      </div>
    </main>

    <!-- 삭제 확인 모달 -->
    <div v-if="deleteTarget" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl shadow-xl p-6 w-80">
        <h3 class="font-bold text-gray-800 mb-2">이력 삭제</h3>
        <p class="text-sm text-gray-500 mb-6">이 분석 이력과 통계 데이터를 삭제합니다. 되돌릴 수 없습니다.</p>
        <div class="flex gap-3">
          <button @click="deleteTarget = null"
            class="flex-1 py-2.5 border border-gray-200 rounded-xl text-sm text-gray-600 hover:bg-gray-50 transition">
            취소
          </button>
          <button @click="doDelete"
            class="flex-1 py-2.5 bg-red-500 text-white rounded-xl text-sm hover:bg-red-600 transition">
            삭제
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/api'

const router  = useRouter()
const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8017'

const sessions     = ref([])
const loading      = ref(true)
const activeFilter = ref('ALL')
const openId       = ref(null)
const detail       = ref(null)
const detailLoading = ref(false)
const deleteTarget  = ref(null)

const filters = [
  { label: '전체',   value: 'ALL' },
  { label: '완료',   value: 'DONE' },
  { label: '분석중', value: 'PROCESSING' },
  { label: '오류',   value: 'ERROR' },
]

const filteredSessions = computed(() =>
  activeFilter.value === 'ALL'
    ? sessions.value
    : sessions.value.filter(s => s.status === activeFilter.value)
)

const detailSummary = computed(() => {
  if (!detail.value?.stats.length) return {}
  const st = detail.value.stats
  return {
    '총 차량':  st.reduce((a, r) => a + r.car + r.bus + r.truck + r.motorcycle, 0),
    '승용차':   st.reduce((a, r) => a + r.car, 0),
    '버스':     st.reduce((a, r) => a + r.bus, 0),
    '화물차':   st.reduce((a, r) => a + r.truck, 0),
  }
})

function filterCount(v) {
  return v === 'ALL' ? sessions.value.length : sessions.value.filter(s => s.status === v).length
}

async function load() {
  try {
    const { data } = await http.get('/api/v1/history')
    sessions.value = data.sessions
  } finally {
    loading.value = false
  }
}

async function toggleDetail(id) {
  if (openId.value === id) { openId.value = null; return }
  openId.value     = id
  detail.value     = null
  detailLoading.value = true
  try {
    const { data } = await http.get(`/api/v1/history/${id}`)
    detail.value = data
  } finally {
    detailLoading.value = false
  }
}

function confirmDelete(id) { deleteTarget.value = id }

async function doDelete() {
  await http.delete(`/api/v1/history/${deleteTarget.value}`)
  sessions.value  = sessions.value.filter(s => s.id !== deleteTarget.value)
  if (openId.value === deleteTarget.value) openId.value = null
  deleteTarget.value = null
}

function exportSession(id, format) {
  const url   = `${baseUrl}/api/v1/export/${format}?session_ids=${id}`
  const token = localStorage.getItem('access_token')
  fetch(url, { headers: { Authorization: `Bearer ${token}` } })
    .then(r => r.blob())
    .then(blob => {
      const ext  = format === 'csv' ? 'xlsx' : 'json'
      const a    = document.createElement('a')
      a.href     = URL.createObjectURL(blob)
      a.download = `traffic_session_${id}.${ext}`
      a.click()
      URL.revokeObjectURL(a.href)
    })
}

function statusLabel(s) {
  return { QUEUED: '대기', PROCESSING: '분석중', DONE: '완료', ERROR: '오류' }[s] ?? s
}
function statusClass(s) {
  return {
    QUEUED:     'bg-gray-100 text-gray-500',
    PROCESSING: 'bg-yellow-100 text-yellow-700',
    DONE:       'bg-green-100 text-green-700',
    ERROR:      'bg-red-100 text-red-600',
  }[s] ?? 'bg-gray-100 text-gray-500'
}
function congestionClass(l) {
  return ['text-green-600','text-yellow-600','text-orange-600','text-red-600'][l] ?? 'text-green-600'
}
function formatDate(dt) {
  if (!dt) return '-'
  const utc = dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z'
  return new Date(utc).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}
function formatTime(ts) {
  if (!ts) return ''
  const utc = ts.endsWith('Z') || ts.includes('+') ? ts : ts + 'Z'
  return new Date(utc).toLocaleTimeString('ko-KR')
}

onMounted(load)
</script>
