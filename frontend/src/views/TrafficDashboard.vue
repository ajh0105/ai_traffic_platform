<template>
  <div class="min-h-screen bg-gray-100">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-800">🚦 교통 분석 대시보드</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-white border border-gray-200 rounded-xl hover:bg-gray-50 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-6xl mx-auto px-6 py-6 space-y-6">

      <!-- 입력 패널 (탭) -->
      <div class="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
        <!-- 탭 헤더 -->
        <div class="flex border-b border-gray-100">
          <button v-for="tab in tabs" :key="tab.id" @click="activeTab = tab.id"
            :class="['flex-1 py-3.5 text-sm font-medium transition',
                     activeTab === tab.id
                       ? 'text-blue-600 border-b-2 border-blue-600 bg-blue-50/40'
                       : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50']">
            {{ tab.label }}
          </button>
        </div>

        <!-- ① 영상 업로드 탭 -->
        <div v-if="activeTab === 'upload'" class="p-6">
          <div class="flex flex-wrap gap-4 items-center">
            <label class="cursor-pointer">
              <span class="px-4 py-2.5 bg-blue-600 text-white rounded-xl text-sm hover:bg-blue-700 transition inline-block">
                📁 영상 선택
              </span>
              <input type="file" accept="video/*" class="hidden" @change="uploadVideo"/>
            </label>
            <input v-model="locationName" placeholder="촬영 지점명 (예: 강남대로)"
              class="border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-200 min-w-48"/>
            <div v-if="uploadStatus" :class="['px-3 py-1.5 rounded-full text-xs font-medium',
              uploadStatus === 'DONE'       ? 'bg-green-100 text-green-700' :
              uploadStatus === 'PROCESSING' ? 'bg-yellow-100 text-yellow-700' :
              uploadStatus === 'ERROR'      ? 'bg-red-100 text-red-600'
                                           : 'bg-gray-100 text-gray-500']">
              {{ { QUEUED:'대기중', PROCESSING:'분석중...', DONE:'✓ 완료', ERROR:'⚠ 오류' }[uploadStatus] }}
            </div>
          </div>
        </div>

        <!-- ② CCTV 실시간 탭 -->
        <div v-else class="p-6 space-y-5">
          <!-- API 키 미설정 안내 -->
          <div v-if="!cctvApiKeySet"
            class="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-amber-800">
            <p class="font-semibold mb-1">⚠️ ITS API 키가 설정되지 않았습니다.</p>
            <p class="text-amber-700">
              국가교통정보센터(openapi.its.go.kr)에서 API 키를 발급받아
              <code class="bg-amber-100 px-1 rounded">common/.env</code>의
              <code class="bg-amber-100 px-1 rounded">ITS_API_KEY</code>에 입력하세요.
            </p>
          </div>

          <!-- CCTV 검색 폼 -->
          <div class="flex flex-wrap gap-3 items-end">
            <div>
              <label class="block text-xs text-gray-500 mb-1.5">영상 유형</label>
              <select v-model="cctvRoadType"
                class="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-200">
                <option value="1">실시간 스트리밍</option>
                <option value="2">동영상</option>
                <option value="3">정지영상</option>
              </select>
            </div>
            <div>
              <label class="block text-xs text-gray-500 mb-1.5">지역</label>
              <select v-model="selectedCity"
                class="border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-200">
                <option v-for="c in CITIES" :key="c.label" :value="c">{{ c.label }}</option>
              </select>
            </div>
            <button @click="loadCCTVList" :disabled="cctvLoading"
              class="px-4 py-2 bg-gray-700 text-white rounded-xl text-sm hover:bg-gray-800 disabled:opacity-50 transition">
              {{ cctvLoading ? '조회중...' : '🔍 CCTV 목록 조회' }}
            </button>
          </div>

          <!-- 데모 모드 안내 -->
          <div v-if="cctvDemoMode && cctvSearched"
            class="flex items-center gap-2 px-3 py-2 bg-blue-50 border border-blue-100 rounded-xl text-xs text-blue-600">
            <span>ℹ️</span>
            <span>ITS CCTV 서비스 점검 중 — 샘플 데이터로 UI를 확인하세요.</span>
          </div>

          <!-- CCTV 결과 목록 -->
          <div v-if="cctvList.length" class="space-y-2">
            <p class="text-xs text-gray-400">{{ cctvList.length }}개 CCTV · 클릭하여 선택</p>
            <div class="max-h-48 overflow-y-auto rounded-xl border border-gray-100 bg-gray-50 divide-y divide-gray-100">
              <button v-for="cctv in cctvList" :key="cctv.cctvid"
                @click="selectedCCTV = cctv"
                :class="['w-full text-left px-4 py-3 text-sm hover:bg-white transition',
                         selectedCCTV?.cctvid === cctv.cctvid
                           ? 'bg-blue-50 text-blue-700 font-medium'
                           : 'text-gray-700']">
                <span class="font-medium">{{ cctv.cctvname }}</span>
                <span class="text-xs text-gray-400 ml-2">
                  ({{ { '1':'고속도로', '2':'일반국도', '3':'특별광역시도' }[cctv.cctvtype] ?? cctv.cctvtype }})
                </span>
              </button>
            </div>
          </div>
          <div v-else-if="cctvSearched && !cctvLoading"
            class="text-sm text-gray-400 bg-gray-50 rounded-xl p-4 text-center">
            해당 지역·도로 유형에 CCTV 정보가 없습니다.
          </div>

          <!-- 분석 설정 패널 -->
          <div v-if="selectedCCTV" class="flex flex-wrap items-center gap-5 p-4 bg-blue-50 rounded-xl border border-blue-100">
            <div>
              <p class="text-xs text-gray-500 mb-0.5">선택된 CCTV</p>
              <p class="text-sm font-semibold text-blue-700">📡 {{ selectedCCTV.cctvname }}</p>
            </div>
            <div class="flex items-center gap-2 px-3 py-1.5 bg-blue-100 rounded-lg text-xs text-blue-700 font-medium">
              ⏱ 분석 시간: 1분
            </div>
            <button @click="startCCTVAnalysis" :disabled="cctvAnalyzing"
              class="ml-auto px-5 py-2.5 bg-blue-600 text-white rounded-xl text-sm hover:bg-blue-700 disabled:opacity-50 transition">
              {{ cctvAnalyzing ? '요청 중...' : '▶ 분석 시작' }}
            </button>
          </div>
        </div>
      </div>

      <!-- AI 리포트 모델 설정 -->
      <div class="bg-white rounded-2xl shadow-sm border border-gray-100 px-6 py-4">
        <div class="flex flex-wrap items-center gap-4">
          <p class="text-sm font-semibold text-gray-700 shrink-0">🤖 AI 리포트 모델</p>
          <div class="flex flex-wrap gap-2">
            <button v-for="m in aiModelOptions" :key="m.value"
              @click="setAiModel(m.value)"
              :class="['px-3 py-1.5 rounded-xl text-xs font-medium border transition',
                       aiModel === m.value ? m.activeClass : 'bg-white text-gray-500 border-gray-200 hover:border-gray-300']">
              {{ m.label }}
            </button>
          </div>
          <span class="text-xs text-gray-400 ml-auto">상세 분석 리포트 생성 시 적용됩니다.</span>
        </div>
      </div>

      <!-- 분석 세션 목록 -->
      <div class="bg-white rounded-2xl shadow-sm border border-gray-100">
        <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
          <h2 class="font-semibold text-gray-800">📋 분석 세션 목록</h2>
          <button @click="loadSessions" class="text-xs text-blue-500 hover:underline">새로고침</button>
        </div>

        <div v-if="sessionsLoading" class="p-8 text-center text-gray-400 text-sm">불러오는 중...</div>

        <div v-else-if="!sessions.length" class="p-8 text-center text-gray-400 text-sm">
          아직 분석 세션이 없습니다. 영상을 업로드하거나 CCTV 분석을 시작해 보세요.
        </div>

        <div v-else class="divide-y divide-gray-50">
          <div v-for="s in sessions" :key="s.id"
            @click="selectSession(s)"
            :class="['px-6 py-4 cursor-pointer hover:bg-gray-50 transition flex items-center gap-4',
                     selectedSession?.id === s.id ? 'bg-blue-50' : '']">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-0.5">
                <span class="font-medium text-gray-800 truncate text-sm">{{ s.location_name }}</span>
                <span v-if="s.cctv_name"
                  class="text-xs bg-indigo-100 text-indigo-600 px-1.5 py-0.5 rounded shrink-0">
                  CCTV
                </span>
                <span :class="statusClass(s.status)"
                  class="px-2 py-0.5 rounded-full text-xs font-medium shrink-0">
                  {{ statusLabel(s.status) }}
                </span>
              </div>
              <p class="text-xs text-gray-400">
                {{ formatDate(s.created_at) }}
                <span v-if="s.total_vehicles" class="ml-2 text-blue-500 font-medium">
                  · {{ s.total_vehicles }}대 감지
                </span>
              </p>
            </div>
            <span class="text-gray-300 text-sm">
              {{ selectedSession?.id === s.id ? '▲' : '▼' }}
            </span>
          </div>
        </div>
      </div>

      <!-- 선택된 세션 통계 -->
      <div v-if="selectedSession && sessionStats.length"
        class="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
        <h3 class="font-semibold text-gray-800 mb-5">
          📈 {{ selectedSession.location_name }} — 통계
        </h3>
        <div class="grid grid-cols-4 gap-4 mb-6">
          <div v-for="(v, k) in sessionSummary" :key="k"
            class="bg-gray-50 rounded-xl p-4 text-center">
            <p class="text-xs text-gray-400 mb-1">{{ k }}</p>
            <p class="text-2xl font-bold text-gray-800">{{ v }}</p>
          </div>
        </div>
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
              <tr v-for="st in sessionStats" :key="st.timestamp"
                class="border-b hover:bg-gray-50">
                <td class="py-2 text-gray-500">{{ formatTime(st.timestamp) }}</td>
                <td class="text-right text-gray-700">{{ st.car }}</td>
                <td class="text-right text-gray-700">{{ st.bus }}</td>
                <td class="text-right text-gray-700">{{ st.truck }}</td>
                <td class="text-right text-gray-700">{{ st.motorcycle }}</td>
                <td class="text-right">
                  <span :class="congestionClass(st.congestion)" class="font-medium">
                    {{ ['원활', '서행', '혼잡', '정체'][st.congestion] ?? '원활' }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      <div v-else-if="selectedSession && selectedSession.status !== 'DONE'"
        class="bg-white rounded-2xl border border-gray-100 p-6 text-center text-sm text-gray-400">
        {{ selectedSession.status === 'PROCESSING' ? '분석 중입니다. 잠시 후 새로고침해 주세요.' : '통계 데이터가 없습니다.' }}
      </div>

    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/api'

const router  = useRouter()

// ── 탭 ──────────────────────────────────────────────────────────────
const activeTab = ref('upload')
const tabs = [
  { id: 'upload', label: '📁 영상 업로드' },
  { id: 'cctv',   label: '📡 CCTV 실시간 분석' },
]

// ── 영상 업로드 ──────────────────────────────────────────────────────
const locationName = ref('')
const uploadStatus = ref('')

async function uploadVideo(e) {
  const file = e.target.files[0]; if (!file) return
  const fd = new FormData()
  fd.append('file', file)
  fd.append('location_name', locationName.value || '미지정')
  uploadStatus.value = 'QUEUED'
  try {
    const { data } = await http.post('/api/v1/analysis/upload', fd)
    pollUpload(data.session_id)
  } catch {
    uploadStatus.value = 'ERROR'
  }
}

function pollUpload(id) {
  const iv = setInterval(async () => {
    try {
      const { data } = await http.get(`/api/v1/analysis/${id}/status`)
      uploadStatus.value = data.status
      if (data.status === 'DONE' || data.status === 'ERROR') {
        clearInterval(iv)
        loadSessions()
      }
    } catch { clearInterval(iv) }
  }, 3000)
}

// ── CCTV ─────────────────────────────────────────────────────────────
const CITIES = [
  { label: '서울',  minX: 126.73, maxX: 127.18, minY: 37.42, maxY: 37.70 },
  { label: '부산',  minX: 128.85, maxX: 129.30, minY: 35.02, maxY: 35.30 },
  { label: '인천',  minX: 126.40, maxX: 126.80, minY: 37.32, maxY: 37.60 },
  { label: '대구',  minX: 128.50, maxX: 128.75, minY: 35.78, maxY: 36.05 },
  { label: '광주',  minX: 126.75, maxX: 127.05, minY: 35.08, maxY: 35.32 },
  { label: '대전',  minX: 127.28, maxX: 127.52, minY: 36.28, maxY: 36.48 },
]

const selectedCity   = ref(CITIES[0])
const cctvRoadType   = ref('1')
const cctvList       = ref([])
const selectedCCTV   = ref(null)
const cctvLoading    = ref(false)
const cctvSearched   = ref(false)
const cctvAnalyzing  = ref(false)
const cctvApiKeySet  = ref(true)
const cctvDemoMode   = ref(false)
const cctvApiMessage = ref('')

async function loadCCTVList() {
  cctvLoading.value = true
  cctvSearched.value = true
  const c = selectedCity.value
  try {
    const { data } = await http.get('/api/v1/cctv/list', {
      params: {
        road_type: cctvRoadType.value,
        min_x: c.minX, max_x: c.maxX,
        min_y: c.minY, max_y: c.maxY,
      }
    })
    cctvApiKeySet.value  = data.api_key_set !== false
    cctvDemoMode.value   = data.demo === true
    cctvApiMessage.value = data.message || ''
    cctvList.value       = data.cctvs || []
  } catch (e) {
    cctvDemoMode.value   = true
    cctvApiMessage.value = 'API 연결 오류 — 데모 데이터 표시 중'
    // 로컬 데모 데이터 (서울 기준)
    cctvList.value = [
      { cctvid:'demo-001', cctvname:'강남대로 교차로',   cctvurl:'', coordx:'127.0276', coordy:'37.4979' },
      { cctvid:'demo-002', cctvname:'테헤란로 삼성역',   cctvurl:'', coordx:'127.0629', coordy:'37.5088' },
      { cctvid:'demo-003', cctvname:'종로 광화문',       cctvurl:'', coordx:'126.9769', coordy:'37.5759' },
      { cctvid:'demo-004', cctvname:'올림픽대로 잠실',   cctvurl:'', coordx:'127.0999', coordy:'37.5139' },
      { cctvid:'demo-005', cctvname:'경부고속도로 서초IC',cctvurl:'', coordx:'127.0004', coordy:'37.4696' },
    ]
  } finally {
    cctvLoading.value = false
  }
}

async function startCCTVAnalysis() {
  if (!selectedCCTV.value) return
  cctvAnalyzing.value = true
  try {
    await http.post('/api/v1/cctv/analyze', {
      cctv_id:      selectedCCTV.value.cctvid ?? selectedCCTV.value.cctvname ?? '',
      cctv_name:    selectedCCTV.value.cctvname ?? '',
      cctv_url:     selectedCCTV.value.cctvurl ?? '',
      duration_sec: 60,
    })
    selectedCCTV.value = null
    await loadSessions()
  } catch (e) {
    const detail = e.response?.data?.detail
    const msg = Array.isArray(detail)
      ? detail.map(d => `${d.loc?.join('.')}: ${d.msg}`).join('\n')
      : (detail ?? e.message)
    alert('CCTV 분석 시작 실패:\n' + msg)
  } finally {
    cctvAnalyzing.value = false
  }
}

// ── AI 모델 선택 (localStorage 공유) ─────────────────────────────────
const AI_MODEL_KEY = 'ai_model_preference'
const aiModel = ref(localStorage.getItem(AI_MODEL_KEY) || 'claude')
const aiModelOptions = [
  { value: 'claude',   label: '🧠 Claude Sonnet 4.6', activeClass: 'bg-violet-600 text-white border-violet-600' },
  { value: 'gpt',      label: '⚡ GPT-4o mini',        activeClass: 'bg-green-600  text-white border-green-600'  },
  { value: 'template', label: '📋 템플릿 기반',          activeClass: 'bg-gray-600   text-white border-gray-600'   },
]
function setAiModel(val) {
  aiModel.value = val
  localStorage.setItem(AI_MODEL_KEY, val)
}

// ── 세션 목록 ────────────────────────────────────────────────────────
const sessions        = ref([])
const sessionsLoading = ref(false)
const selectedSession = ref(null)
const sessionStats    = ref([])

const sessionSummary = computed(() => {
  const s = sessionStats.value
  return {
    '총 차량':  s.reduce((a, r) => a + r.car + r.bus + r.truck + r.motorcycle, 0),
    '승용차':   s.reduce((a, r) => a + r.car, 0),
    '버스':     s.reduce((a, r) => a + r.bus, 0),
    '화물차':   s.reduce((a, r) => a + r.truck, 0),
  }
})

async function loadSessions() {
  sessionsLoading.value = true
  try {
    const { data } = await http.get('/api/v1/history')
    sessions.value = data.sessions
  } finally {
    sessionsLoading.value = false
  }
}

async function selectSession(s) {
  if (selectedSession.value?.id === s.id) {
    selectedSession.value = null
    sessionStats.value = []
    return
  }
  selectedSession.value = s
  sessionStats.value = []
  if (s.status !== 'DONE') return
  const { data } = await http.get(`/api/v1/analysis/${s.id}/stats`)
  sessionStats.value = data.stats
}

// ── 유틸 ─────────────────────────────────────────────────────────────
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
  return ['text-green-600', 'text-yellow-600', 'text-orange-600', 'text-red-600'][l] ?? 'text-green-600'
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

onMounted(loadSessions)
</script>
