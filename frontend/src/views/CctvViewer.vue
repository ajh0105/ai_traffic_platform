<template>
  <div class="min-h-screen bg-gray-900 text-gray-100">

    <!-- 헤더 -->
    <header class="bg-gray-800 border-b border-gray-700 px-6 py-3 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <button @click="router.back()" class="text-gray-400 hover:text-white transition text-sm">← 뒤로</button>
        <h1 class="text-base font-bold text-white">📡 ITS CCTV 실시간 뷰어</h1>
        <span class="text-xs px-2 py-0.5 rounded bg-amber-600 text-white font-medium">임시</span>
      </div>
      <span class="text-xs text-gray-400">API 키 연결 테스트용</span>
    </header>

    <div class="flex h-[calc(100vh-49px)]">

      <!-- 사이드바 — CCTV 목록 -->
      <aside class="w-72 bg-gray-800 border-r border-gray-700 flex flex-col shrink-0">

        <!-- 검색 필터 -->
        <div class="p-4 border-b border-gray-700 space-y-3">
          <div>
            <label class="text-xs text-gray-400 mb-1 block">지역 선택</label>
            <select v-model="selectedCity" @change="fetchList"
              class="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-blue-500">
              <option v-for="c in cities" :key="c.name" :value="c">{{ c.name }}</option>
            </select>
          </div>
          <div>
            <label class="text-xs text-gray-400 mb-1 block">영상 유형</label>
            <select v-model="cctvType" @change="fetchList"
              class="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-blue-500">
              <option value="1">실시간 스트리밍</option>
              <option value="2">동영상</option>
              <option value="3">정지영상(스냅샷)</option>
              <option value="all">전체(1+2+3)</option>
            </select>
          </div>
          <button @click="fetchList" :disabled="loading"
            class="w-full py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded-lg text-sm font-medium transition">
            {{ loading ? '조회 중...' : '🔍 조회' }}
          </button>
        </div>

        <!-- 상태 배너 -->
        <div v-if="apiError" class="mx-3 mt-3 p-3 bg-gray-700/60 border border-gray-600 rounded-lg text-xs text-gray-300">
          <p class="font-medium mb-1 text-gray-200">ℹ️ ITS CCTV 서비스 점검 중</p>
          <p class="text-gray-400">샘플 데이터로 뷰어 UI를 확인하실 수 있습니다.</p>
          <details class="mt-2">
            <summary class="cursor-pointer text-gray-500 hover:text-gray-300">오류 상세 보기</summary>
            <p class="mt-1 break-all text-gray-500">{{ apiError }}</p>
          </details>
        </div>

        <!-- CCTV 목록 -->
        <div class="flex-1 overflow-y-auto">
          <div v-if="loading" class="p-6 text-center text-gray-500 text-sm">불러오는 중...</div>
          <div v-else-if="!cctvList.length && searched" class="p-6 text-center text-gray-500 text-sm">
            목록이 없습니다.
          </div>
          <div v-else-if="!searched" class="p-6 text-center text-gray-500 text-sm">
            위 조건을 선택 후 조회하세요.
          </div>
          <button v-for="c in cctvList" :key="c.cctvid"
            @click="selectCctv(c)"
            :class="['w-full text-left px-4 py-3 border-b border-gray-700 hover:bg-gray-700 transition',
                     selected?.cctvid === c.cctvid ? 'bg-blue-900/50 border-l-2 border-l-blue-500' : '']">
            <p class="text-sm font-medium text-white truncate">{{ c.cctvname }}</p>
            <p class="text-xs text-gray-400 mt-0.5">
              {{ cctvTypeLabel(c.cctvtype) }}
              <span v-if="c.cctvformat" class="ml-1 text-blue-300">· {{ c.cctvformat }}</span>
            </p>
            <p v-if="c.cctvurl" class="text-xs text-green-400 mt-0.5 truncate">{{ c.cctvurl }}</p>
            <p v-else class="text-xs text-red-400 mt-0.5">URL 없음</p>
          </button>
        </div>

        <div class="p-3 border-t border-gray-700 text-xs text-gray-500 text-center">
          총 {{ cctvList.length }}개
        </div>
      </aside>

      <!-- 메인 — 영상 뷰어 -->
      <main class="flex-1 flex flex-col bg-gray-900 overflow-hidden">

        <!-- 선택 안 된 상태 -->
        <div v-if="!selected" class="flex-1 flex items-center justify-center flex-col gap-4 text-gray-600">
          <div class="text-6xl">📷</div>
          <p class="text-lg">좌측 목록에서 CCTV를 선택하세요</p>
        </div>

        <!-- CCTV 뷰어 -->
        <template v-else>
          <!-- 상단 정보 바 -->
          <div class="px-5 py-3 bg-gray-800 border-b border-gray-700 flex items-center justify-between">
            <div>
              <p class="font-semibold text-white">{{ selected.cctvname }}</p>
              <p class="text-xs text-gray-400 mt-0.5">
                {{ cctvTypeLabel(selected.cctvtype) }}
                <span v-if="selected.cctvformat" class="ml-1 text-blue-300">· {{ selected.cctvformat }}</span>
                · 좌표: {{ selected.coordx }}, {{ selected.coordy }}
              </p>
            </div>
            <div class="flex gap-2">
              <span :class="['text-xs px-2 py-0.5 rounded-full font-medium', streamStatus.class]">
                {{ streamStatus.label }}
              </span>
              <button @click="reload" class="text-xs px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded-lg transition">
                🔄 새로고침
              </button>
            </div>
          </div>

          <!-- 영상 영역 -->
          <div class="flex-1 flex flex-col p-5 gap-4 overflow-auto">

            <!-- URL 정보 -->
            <div class="bg-gray-800 rounded-xl p-4">
              <p class="text-xs text-gray-400 mb-1">CCTV URL</p>
              <div class="flex items-center gap-2">
                <code class="flex-1 text-xs text-green-300 bg-gray-900 px-3 py-2 rounded-lg break-all">
                  {{ selected.cctvurl || '(URL 없음)' }}
                </code>
                <button v-if="selected.cctvurl" @click="copyUrl"
                  class="shrink-0 text-xs px-3 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg transition">
                  복사
                </button>
              </div>
            </div>

            <!-- 재생 시도 영역 -->
            <div v-if="selected.cctvurl" class="space-y-4">

              <!-- HLS 플레이어 (hls.js 사용) -->
              <div v-if="isHlsFormat" class="bg-black rounded-xl overflow-hidden aspect-video relative">
                <video ref="videoEl" :key="selected.cctvid"
                  class="w-full h-full" controls autoplay muted
                  @error="onVideoError" @playing="onPlaying">
                </video>
                <div v-if="hlsLoading && !streamOk && !videoError"
                  class="absolute inset-0 flex items-center justify-center bg-black/60">
                  <div class="text-center">
                    <div class="text-2xl mb-2">⏳</div>
                    <p class="text-sm text-gray-300">HLS 스트림 연결 중...</p>
                  </div>
                </div>
              </div>

              <!-- MP4 / WebM 플레이어 -->
              <div v-else-if="isMp4Format" class="bg-black rounded-xl overflow-hidden aspect-video">
                <video ref="videoEl" :key="selected.cctvid"
                  class="w-full h-full" controls autoplay muted
                  @error="onVideoError" @playing="onPlaying">
                  <source :src="selected.cctvurl" />
                </video>
              </div>

              <!-- MJPEG / 이미지 스냅샷 -->
              <div v-else-if="isMjpegFormat" class="bg-black rounded-xl overflow-hidden aspect-video flex items-center justify-center">
                <img :src="selected.cctvurl" :key="imgKey"
                  class="max-w-full max-h-full object-contain"
                  @load="streamOk = true" @error="onVideoError"
                  alt="CCTV 스트림" />
              </div>

              <!-- 지원 불가 형식 -->
              <div v-else class="bg-gray-800 rounded-xl p-6 text-center">
                <p class="text-yellow-400 font-medium mb-2">⚠️ 미지원 형식</p>
                <p class="text-sm text-gray-400 mb-1">
                  형식: <span class="text-white">{{ selected.cctvformat || '알 수 없음' }}</span>
                </p>
                <p class="text-sm text-gray-400 mb-4">
                  이 형식은 브라우저에서 직접 재생할 수 없습니다.
                </p>
              </div>

              <!-- CORS 경고 -->
              <div v-if="corsWarning" class="bg-yellow-900/40 border border-yellow-700 rounded-xl p-4 text-sm text-yellow-300">
                <p class="font-medium mb-1">⚠️ Mixed Content / CORS 차단 가능성</p>
                <p class="text-xs">ITS CCTV URL이 <code class="bg-yellow-900/50 px-1 rounded">http://</code>로 시작합니다.
                  HTTPS 환경에서는 브라우저가 차단할 수 있습니다.
                  개발자 도구(F12) → Console 탭에서 오류를 확인하세요.</p>
              </div>

              <!-- 재생 오류 -->
              <div v-if="videoError" class="bg-red-900/40 border border-red-700 rounded-xl p-4 text-sm text-red-300">
                <p class="font-medium mb-1">재생 오류</p>
                <p>{{ videoError }}</p>
                <p class="mt-2 text-xs text-red-400">
                  원인: CORS 차단, 인증 필요, 스트림 형식 불일치, 또는 해당 CCTV 비활성 상태일 수 있습니다.
                </p>
              </div>
            </div>

            <div v-else class="bg-gray-800 rounded-xl p-6 text-center text-gray-500 text-sm">
              이 CCTV는 URL 정보가 없습니다.
            </div>

            <!-- 원시 응답 데이터 -->
            <div class="bg-gray-800 rounded-xl p-4">
              <button @click="showRaw = !showRaw"
                class="text-xs text-gray-400 hover:text-white transition flex items-center gap-1">
                {{ showRaw ? '▾' : '▸' }} 원시 API 응답 데이터
              </button>
              <pre v-if="showRaw" class="mt-3 text-xs text-gray-300 bg-gray-900 p-3 rounded-lg overflow-auto max-h-60">{{ JSON.stringify(selected, null, 2) }}</pre>
            </div>
          </div>
        </template>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import Hls from 'hls.js'
import http from '@/api'

const router = useRouter()

const cities = [
  { name: '서울', minX: 126.73, maxX: 127.18, minY: 37.42, maxY: 37.70 },
  { name: '부산', minX: 128.87, maxX: 129.32, minY: 35.02, maxY: 35.38 },
  { name: '인천', minX: 126.35, maxX: 126.85, minY: 37.33, maxY: 37.63 },
  { name: '대구', minX: 128.44, maxX: 128.78, minY: 35.73, maxY: 36.01 },
  { name: '광주', minX: 126.77, maxX: 127.02, minY: 35.08, maxY: 35.28 },
  { name: '대전', minX: 127.30, maxX: 127.50, minY: 36.27, maxY: 36.45 },
  { name: '전국(넓게)', minX: 124.0, maxX: 132.0, minY: 33.0, maxY: 39.0 },
]

const selectedCity = ref(cities[0])
const cctvType     = ref('all')
const cctvList     = ref([])
const selected     = ref(null)
const loading      = ref(false)
const searched     = ref(false)
const apiError     = ref('')
const videoEl      = ref(null)
const streamOk     = ref(false)
const videoError   = ref('')
const showRaw      = ref(false)
const imgKey       = ref(0)
const hlsInstance  = ref(null)
const hlsLoading   = ref(false)

// cctvformat 필드 우선, URL 패턴을 보조 수단으로 사용
const isHlsFormat = computed(() => {
  const fmt = (selected.value?.cctvformat || '').toUpperCase()
  const url = selected.value?.cctvurl || ''
  return fmt === 'HLS' || url.includes('m3u8') || url.includes('.m3u8')
})

const isMp4Format = computed(() => {
  const fmt = (selected.value?.cctvformat || '').toUpperCase()
  const url = selected.value?.cctvurl || ''
  return fmt === 'MP4' || url.match(/\.(mp4|webm|ogg)(\?|$)/i)
})

const isMjpegFormat = computed(() => {
  const fmt = (selected.value?.cctvformat || '').toUpperCase()
  const url = selected.value?.cctvurl || ''
  return fmt === 'MJPEG' || fmt === 'JPEG' || url.match(/mjpeg|mjpg|snapshot|\.jpg|\.jpeg/i)
})

const corsWarning = computed(() => {
  const url = selected.value?.cctvurl || ''
  return url.startsWith('http://') && window.location.protocol === 'https:'
})

const streamStatus = computed(() => {
  if (!selected.value?.cctvurl) return { label: 'URL 없음', class: 'bg-gray-600 text-gray-300' }
  if (streamOk.value)   return { label: '● 재생 중', class: 'bg-green-700 text-green-200' }
  if (videoError.value) return { label: '재생 불가', class: 'bg-red-700 text-red-200' }
  if (hlsLoading.value) return { label: '연결 중...', class: 'bg-yellow-700 text-yellow-200' }
  return { label: '대기', class: 'bg-gray-600 text-gray-300' }
})

// HLS 스트림 선택 시 hls.js로 자동 연결
watch(selected, async (cctv) => {
  destroyHls()
  streamOk.value   = false
  videoError.value = ''
  hlsLoading.value = false

  if (!cctv?.cctvurl || !isHlsFormat.value) return

  hlsLoading.value = true
  await nextTick()
  if (!videoEl.value) return

  if (Hls.isSupported()) {
    const hls = new Hls({
      enableWorker: true,
      lowLatencyMode: true,
      backBufferLength: 0,
    })
    hlsInstance.value = hls
    hls.loadSource(cctv.cctvurl)
    hls.attachMedia(videoEl.value)

    hls.on(Hls.Events.MANIFEST_PARSED, () => {
      hlsLoading.value = false
      videoEl.value?.play().catch(() => {})
    })

    hls.on(Hls.Events.ERROR, (_, data) => {
      if (data.fatal) {
        hlsLoading.value = false
        videoError.value = `HLS 오류 (${data.type}): ${data.details}`
        hls.destroy()
        hlsInstance.value = null
      }
    })
  } else if (videoEl.value.canPlayType('application/vnd.apple.mpegurl')) {
    // Safari 네이티브 HLS
    videoEl.value.src = cctv.cctvurl
    videoEl.value.play().catch(() => {})
    hlsLoading.value = false
  } else {
    hlsLoading.value = false
    videoError.value = 'HLS를 지원하지 않는 브라우저입니다.'
  }
}, { flush: 'post' })

function destroyHls() {
  if (hlsInstance.value) {
    hlsInstance.value.destroy()
    hlsInstance.value = null
  }
}

onUnmounted(destroyHls)

async function fetchList() {
  loading.value  = true
  searched.value = true
  apiError.value = ''
  cctvList.value = []
  selected.value = null
  const c = selectedCity.value
  try {
    const { data } = await http.get('/api/v1/cctv/viewer-list', {
      params: { min_x: c.minX, max_x: c.maxX, min_y: c.minY, max_y: c.maxY, cctv_type: cctvType.value }
    })
    if (data.error) {
      apiError.value = data.error
      if (data.raw_response) {
        apiError.value += '\n\n원시 응답:\n' + JSON.stringify(data.raw_response, null, 2)
      }
    }
    cctvList.value = data.cctvs || []
  } catch (e) {
    apiError.value = e.message
  } finally {
    loading.value = false
  }
}

function selectCctv(c) {
  selected.value   = c
  imgKey.value++
  showRaw.value    = false
}

function onPlaying() {
  streamOk.value   = true
  videoError.value = ''
}

async function reload() {
  const cctv = selected.value
  if (!cctv) return
  streamOk.value   = false
  videoError.value = ''
  imgKey.value++

  if (isHlsFormat.value) {
    destroyHls()
    hlsLoading.value = true
    await nextTick()
    if (!videoEl.value) return

    if (Hls.isSupported()) {
      const hls = new Hls({ enableWorker: true, lowLatencyMode: true, backBufferLength: 0 })
      hlsInstance.value = hls
      hls.loadSource(cctv.cctvurl)
      hls.attachMedia(videoEl.value)
      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        hlsLoading.value = false
        videoEl.value?.play().catch(() => {})
      })
      hls.on(Hls.Events.ERROR, (_, data) => {
        if (data.fatal) {
          hlsLoading.value = false
          videoError.value = `HLS 오류 (${data.type}): ${data.details}`
          hls.destroy()
          hlsInstance.value = null
        }
      })
    }
  } else if (videoEl.value) {
    videoEl.value.load()
    videoEl.value.play().catch(() => {})
  }
}

function onVideoError(e) {
  videoError.value = `스트림을 불러올 수 없습니다 — URL: ${selected.value?.cctvurl}`
}

function copyUrl() {
  navigator.clipboard?.writeText(selected.value?.cctvurl || '')
    .then(() => alert('URL 복사됨'))
    .catch(() => alert(selected.value?.cctvurl))
}

function cctvTypeLabel(t) {
  return { '1': '실시간스트리밍', '2': '동영상', '3': '정지영상' }[t] ?? `유형 ${t}`
}
</script>
