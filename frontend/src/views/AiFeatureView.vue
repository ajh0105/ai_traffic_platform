<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-blue-700">🤖 AI 핵심 기능</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-xl hover:bg-gray-200 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-5xl mx-auto px-6 py-8 space-y-8">

      <!-- 모델 소개 -->
      <section class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <p class="text-xs text-blue-500 font-semibold uppercase tracking-wide mb-2">Detection Model</p>
          <h2 class="text-lg font-bold text-gray-800 mb-4">YOLOv8n</h2>
          <ul class="space-y-2 text-sm text-gray-600">
            <li class="flex justify-between"><span>모델 크기</span><span class="font-medium">6.25 MB</span></li>
            <li class="flex justify-between"><span>파라미터</span><span class="font-medium">3.2M</span></li>
            <li class="flex justify-between"><span>처리 간격</span><span class="font-medium">1초마다 추론</span></li>
            <li class="flex justify-between"><span>집계 단위</span><span class="font-medium">1분</span></li>
            <li class="flex justify-between"><span>혼잡도 임계값</span><span class="font-medium">5 / 15 / 30대</span></li>
          </ul>
        </div>

        <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <p class="text-xs text-blue-500 font-semibold uppercase tracking-wide mb-2">탐지 클래스</p>
          <h2 class="text-lg font-bold text-gray-800 mb-4">차량 4종</h2>
          <div class="grid grid-cols-2 gap-3">
            <div v-for="v in vehicleClasses" :key="v.label"
              class="flex items-center gap-3 bg-gray-50 rounded-xl p-3">
              <span class="text-2xl">{{ v.icon }}</span>
              <div>
                <p class="text-sm font-semibold text-gray-700">{{ v.label }}</p>
                <p class="text-xs text-gray-400">COCO class {{ v.id }}</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 시간대별 교통량 차트 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div class="flex items-center justify-between mb-6">
          <h2 class="font-bold text-gray-800">시간대별 평균 교통량</h2>
          <span class="text-xs text-gray-400">내 전체 분석 세션 기준</span>
        </div>

        <div v-if="hourlyLoading" class="text-center py-10 text-gray-400 text-sm">불러오는 중...</div>

        <div v-else-if="chartData.length" class="space-y-4">
          <div class="flex items-end gap-1 h-36">
            <template v-for="h in allHours" :key="h">
              <div class="flex-1 flex flex-col items-center gap-1 group">
                <div class="relative w-full">
                  <div
                    :style="{ height: barHeight(h) + 'px' }"
                    :class="['w-full rounded-t transition-all',
                             peakHour === h ? 'bg-blue-500' : 'bg-blue-200',
                             'group-hover:bg-blue-400']">
                  </div>
                  <div class="absolute bottom-full left-1/2 -translate-x-1/2 mb-1 hidden group-hover:block
                              bg-gray-800 text-white text-xs rounded px-2 py-1 whitespace-nowrap z-10">
                    {{ h }}시: {{ hourMap[h]?.avg_cars ?? 0 }}대
                  </div>
                </div>
                <span class="text-xs text-gray-400" style="font-size:10px">{{ h % 6 === 0 ? h : '' }}</span>
              </div>
            </template>
          </div>
          <div class="flex gap-4 text-xs text-gray-500">
            <span class="flex items-center gap-1">
              <span class="w-3 h-3 rounded bg-blue-500 inline-block"></span>최고 혼잡
            </span>
            <span class="flex items-center gap-1">
              <span class="w-3 h-3 rounded bg-blue-200 inline-block"></span>일반
            </span>
          </div>
        </div>

        <div v-else class="text-center py-10 text-gray-400 text-sm">
          데이터 없음 — 대시보드에서 영상을 분석하면 여기에 집계됩니다.
        </div>
      </section>

      <!-- 분석 이력 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="font-bold text-gray-800">분석 이력</h2>
          <p class="text-xs text-gray-400">완료(DONE) 세션을 클릭해 리포트 대상으로 선택하세요</p>
        </div>

        <div v-if="sessions.length" class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="text-gray-400 border-b text-left">
                <th class="py-2 pr-3 font-medium w-6"></th>
                <th class="py-2 font-medium">#</th>
                <th class="py-2 font-medium">지점명</th>
                <th class="py-2 font-medium">상태</th>
                <th class="py-2 font-medium">프레임</th>
                <th class="py-2 font-medium">길이</th>
                <th class="py-2 font-medium">분석일</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in sessions" :key="s.id"
                @click="s.status === 'DONE' ? toggleSession(s) : null"
                :class="[
                  'border-b transition',
                  s.status === 'DONE' ? 'cursor-pointer hover:bg-blue-50' : 'opacity-60',
                  isSelected(s.id) ? 'bg-blue-50' : '',
                ]">
                <td class="py-2 pr-3">
                  <span v-if="isSelected(s.id)"
                    class="w-4 h-4 rounded bg-blue-500 flex items-center justify-center inline-flex text-white text-xs font-bold">✓</span>
                  <span v-else-if="s.status === 'DONE'"
                    class="w-4 h-4 rounded border-2 border-gray-300 inline-block"></span>
                </td>
                <td class="py-2 text-gray-400">{{ s.id }}</td>
                <td class="py-2 font-medium text-gray-700">
                  {{ s.location_name }}
                  <span v-if="s.cctv_name" class="text-xs text-indigo-500 ml-1">CCTV</span>
                </td>
                <td class="py-2">
                  <span :class="statusClass(s.status)" class="px-2 py-0.5 rounded-full text-xs font-medium">
                    {{ statusLabel(s.status) }}
                  </span>
                </td>
                <td class="py-2 text-gray-600">{{ s.total_frames?.toLocaleString() ?? '-' }}</td>
                <td class="py-2 text-gray-600">{{ s.duration_sec ? s.duration_sec + '초' : '-' }}</td>
                <td class="py-2 text-gray-400">{{ formatDate(s.created_at) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-else class="text-center py-6 text-gray-400 text-sm">분석 이력이 없습니다.</p>
      </section>

      <!-- AI 분석 리포트 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">AI 분석 리포트</h2>

        <!-- 리포트 대상 선택 -->
        <div class="mb-5">
          <div class="flex flex-wrap items-center gap-3 mb-3">
            <button @click="clearSelections"
              :class="['px-4 py-2 rounded-xl text-sm font-medium border transition',
                       selectedSessions.length === 0
                         ? 'bg-blue-600 text-white border-blue-600'
                         : 'bg-white text-gray-600 border-gray-200 hover:border-blue-300']">
              📊 전체 내역 분석
            </button>
            <span class="text-xs text-gray-400">
              {{ selectedSessions.length > 0
                  ? `${selectedSessions.length}개 세션 선택됨`
                  : '이력에서 DONE 세션을 클릭하면 선택 분석으로 전환됩니다.' }}
            </span>
            <button v-if="selectedSessions.length > 0" @click="clearSelections"
              class="text-xs text-gray-400 hover:text-red-400 transition ml-auto">전체 해제</button>
          </div>

          <!-- 선택된 세션 칩 -->
          <div v-if="selectedSessions.length > 0" class="flex flex-wrap gap-2">
            <div v-for="s in selectedSessions" :key="s.id"
              class="flex items-center gap-1.5 px-2.5 py-1 bg-indigo-50 border border-indigo-200 rounded-lg text-xs">
              <span class="text-indigo-600 font-medium">{{ s.location_name }}</span>
              <span class="text-indigo-400">#{{ s.id }}</span>
              <button @click="toggleSession(s)" class="text-indigo-300 hover:text-indigo-600 leading-none ml-0.5">×</button>
            </div>
          </div>
        </div>

        <!-- 모델 탭 (저장 상태 표시) -->
        <div class="mb-5">
          <p class="text-xs text-gray-500 mb-2 font-medium">AI 분석 모델</p>
          <div class="flex flex-wrap gap-2">
            <button v-for="m in aiModelOptions" :key="m.value"
              @click="setAiModel(m.value)"
              :class="['relative px-4 py-2 rounded-xl text-sm font-medium border transition flex items-center gap-2',
                       activeModel === m.value ? m.activeClass : 'bg-white text-gray-500 border-gray-200 hover:border-gray-300']">
              {{ m.label }}
              <!-- 저장됨 배지 -->
              <span v-if="savedReports[m.value]"
                :class="['text-xs px-1.5 py-0.5 rounded-full font-medium',
                         activeModel === m.value ? 'bg-white/30 text-white' : 'bg-green-100 text-green-600']">
                저장됨
              </span>
            </button>
          </div>
        </div>

        <!-- 생성 / 재생성 버튼 -->
        <div class="flex items-center justify-between mb-4">
          <p class="text-xs text-gray-400">
            <template v-if="savedReports[activeModel]">
              마지막 생성: {{ formatDate(savedReports[activeModel].created_at) }}
            </template>
            <template v-else>
              {{ selectedSessions.length > 0
                  ? `선택한 ${selectedSessions.length}개 세션을 통합 분석합니다.`
                  : '전체 분석 세션의 시간대별 데이터를 기반으로 리포트를 생성합니다.' }}
            </template>
          </p>
          <button @click="generateReport" :disabled="reportLoading"
            class="ml-4 shrink-0 px-5 py-2 bg-blue-600 text-white text-sm rounded-xl hover:bg-blue-700 disabled:opacity-50 transition">
            {{ reportLoading ? '생성 중...' : savedReports[activeModel] ? '재생성' : '리포트 생성' }}
          </button>
        </div>

        <!-- 리포트 결과 -->
        <div v-if="reportsLoading" class="mt-2 text-center py-8 text-gray-300 text-sm">
          저장된 리포트 불러오는 중...
        </div>

        <div v-else-if="activeReport" class="mt-2">
          <div class="flex items-center gap-2 mb-3">
            <span class="text-xs px-2 py-0.5 rounded-full font-medium"
              :class="activeModel === 'claude'
                ? 'bg-violet-100 text-violet-700'
                : activeModel === 'gpt'
                  ? 'bg-green-100 text-green-700'
                  : 'bg-gray-100 text-gray-500'">
              {{ activeModelLabel }}
            </span>
            <span v-if="savedReports[activeModel]?.model_name" class="text-xs text-gray-400">
              ({{ savedReports[activeModel].model_name }})
            </span>
          </div>
          <div class="bg-gray-50 rounded-xl p-5 text-sm text-gray-700 whitespace-pre-wrap leading-relaxed border border-gray-100">
            {{ activeReport }}
          </div>
        </div>

        <!-- 리포트 없음 -->
        <div v-else-if="!reportLoading"
          class="mt-2 text-center py-8 text-gray-300 text-sm border-2 border-dashed rounded-xl">
          {{ activeModel === 'claude' ? '🧠 Claude' : activeModel === 'gpt' ? '⚡ GPT' : '📋 템플릿' }} 리포트가 없습니다 — 버튼을 눌러 생성하세요
        </div>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/api'

const router = useRouter()

const vehicleClasses = [
  { icon: '🚗', label: '승용차',   id: 2 },
  { icon: '🏍', label: '오토바이', id: 3 },
  { icon: '🚌', label: '버스',     id: 5 },
  { icon: '🚛', label: '화물차',   id: 7 },
]

const allHours      = Array.from({ length: 24 }, (_, i) => i)
const hourlyLoading = ref(true)
const chartData     = ref([])
const sessions      = ref([])

const selectedSessions = ref([])

// AI 모델
const AI_MODEL_KEY = 'ai_model_preference'
const activeModel  = ref(localStorage.getItem(AI_MODEL_KEY) || 'claude')
const aiModelOptions = [
  { value: 'claude',   label: '🧠 Claude Sonnet 4.6', activeClass: 'bg-violet-600 text-white border-violet-600' },
  { value: 'gpt',      label: '⚡ GPT-4o mini',        activeClass: 'bg-green-600  text-white border-green-600'  },
  { value: 'template', label: '📋 템플릿 기반',          activeClass: 'bg-gray-600   text-white border-gray-600'   },
]
function setAiModel(val) {
  activeModel.value = val
  localStorage.setItem(AI_MODEL_KEY, val)
}

// 저장된 리포트: { claude: {id, content, model_name, created_at}, gpt: {...}, template: {...} }
const savedReports  = ref({})
const reportsLoading = ref(false)
const reportLoading = ref(false)

const activeReport = computed(() => {
  // 생성 직후 로컬 내용이 먼저, 없으면 저장된 것
  return savedReports.value[activeModel.value]?.content ?? ''
})
const activeModelLabel = computed(() => {
  const m = activeModel.value
  if (m === 'claude')   return '✨ Claude Sonnet 4.6'
  if (m === 'gpt')      return '✨ GPT'
  return '📋 템플릿 기반'
})

const hourMap  = computed(() => Object.fromEntries(chartData.value.map(h => [h.hour, h])))
const peakHour = computed(() => chartData.value.reduce((a, b) => b.avg_cars > (a?.avg_cars ?? 0) ? b : a, null)?.hour ?? -1)
const maxCars  = computed(() => Math.max(...chartData.value.map(h => h.avg_cars), 1))

function barHeight(hour) {
  const v = hourMap.value[hour]?.avg_cars ?? 0
  return Math.round((v / maxCars.value) * 120)
}

function isSelected(id) {
  return selectedSessions.value.some(s => s.id === id)
}

function toggleSession(s) {
  const idx = selectedSessions.value.findIndex(x => x.id === s.id)
  if (idx >= 0) selectedSessions.value.splice(idx, 1)
  else          selectedSessions.value.push(s)
}

function clearSelections() {
  selectedSessions.value = []
}

function sessionIdsParam() {
  return selectedSessions.value.length > 0
    ? selectedSessions.value.map(s => s.id).join(',')
    : null
}

// 저장된 리포트 불러오기
async function loadReports() {
  reportsLoading.value = true
  try {
    const params = {}
    const ids = sessionIdsParam()
    if (ids) params.session_ids = ids
    const { data } = await http.get('/api/v1/ai/reports', { params })
    savedReports.value = data.reports ?? {}
  } catch {
    savedReports.value = {}
  } finally {
    reportsLoading.value = false
  }
}

// 세션 선택 변경 시 저장 리포트 갱신 (깊은 감지)
watch(
  () => selectedSessions.value.map(s => s.id).sort().join(','),
  () => loadReports(),
)

async function generateReport() {
  reportLoading.value = true
  try {
    const params = { model: activeModel.value }
    const ids = sessionIdsParam()
    if (ids) params.session_ids = ids
    const { data } = await http.post('/api/v1/ai/report', null, { params })
    // 저장된 리포트에 즉시 반영
    savedReports.value = {
      ...savedReports.value,
      [activeModel.value]: {
        content:    data.report,
        model_name: data.source,
        created_at: new Date().toISOString(),
      },
    }
  } finally {
    reportLoading.value = false
  }
}

async function load() {
  try {
    const [h, s] = await Promise.all([
      http.get('/api/v1/dashboard/hourly'),
      http.get('/api/v1/ai/sessions'),
    ])
    chartData.value = h.data.hourly ?? []
    sessions.value  = s.data.sessions ?? []
  } finally {
    hourlyLoading.value = false
  }
  await loadReports()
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
function formatDate(dt) {
  if (!dt) return '-'
  const utc = dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z'
  return new Date(utc).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
</script>
