<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-800">🔗 API 연동</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-xl hover:bg-gray-200 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-4xl mx-auto px-6 py-8 space-y-6">

      <!-- 기본 정보 -->
      <section class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
          <p class="text-xs text-gray-400 mb-1">Base URL</p>
          <div class="flex items-center gap-2">
            <code class="text-sm font-mono text-blue-600 flex-1">{{ baseUrl }}</code>
            <button @click="copy(baseUrl, 'url')" class="text-xs text-gray-400 hover:text-blue-500 transition">
              {{ copied === 'url' ? '✓' : '복사' }}
            </button>
          </div>
        </div>
        <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
          <p class="text-xs text-gray-400 mb-1">내 JWT 토큰 (Bearer)</p>
          <div class="flex items-center gap-2">
            <code class="text-xs font-mono text-gray-600 flex-1 truncate">{{ maskedToken }}</code>
            <button @click="copy(token, 'token')" class="text-xs text-gray-400 hover:text-blue-500 transition shrink-0">
              {{ copied === 'token' ? '✓' : '복사' }}
            </button>
          </div>
        </div>
      </section>

      <!-- 엔드포인트 목록 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="font-bold text-gray-800">엔드포인트 목록</h2>
          <a :href="baseUrl + '/docs'" target="_blank"
            class="text-xs text-blue-500 hover:underline">Swagger UI →</a>
        </div>
        <div class="space-y-2">
          <div v-for="ep in endpoints" :key="ep.path"
            class="flex items-start gap-3 p-3 rounded-xl hover:bg-gray-50 transition">
            <span :class="methodClass(ep.method)"
              class="px-2 py-0.5 rounded text-xs font-bold font-mono shrink-0 mt-0.5 w-16 text-center">
              {{ ep.method }}
            </span>
            <div class="flex-1 min-w-0">
              <code class="text-sm font-mono text-gray-700">{{ ep.path }}</code>
              <p class="text-xs text-gray-400 mt-0.5">{{ ep.desc }}</p>
            </div>
            <span v-if="ep.auth" class="text-xs text-orange-400 shrink-0 mt-0.5">🔒 인증</span>
          </div>
        </div>
      </section>

      <!-- 코드 샘플 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">코드 샘플</h2>

        <!-- 탭 -->
        <div class="flex gap-1 mb-4 bg-gray-100 rounded-xl p-1 w-fit">
          <button v-for="t in ['curl','python','javascript']" :key="t"
            @click="codeTab = t"
            :class="['px-4 py-1.5 rounded-lg text-sm font-medium transition',
                     codeTab === t ? 'bg-white shadow-sm text-gray-800' : 'text-gray-500 hover:text-gray-700']">
            {{ t }}
          </button>
        </div>

        <!-- 코드 블록 -->
        <div class="relative">
          <pre class="bg-gray-900 text-gray-100 rounded-xl p-5 text-xs font-mono overflow-x-auto leading-relaxed">{{ codeSnippet }}</pre>
          <button @click="copy(codeSnippet, 'code')"
            class="absolute top-3 right-3 px-2.5 py-1 bg-gray-700 hover:bg-gray-600 text-gray-200 rounded-lg text-xs transition">
            {{ copied === 'code' ? '✓ 복사됨' : '복사' }}
          </button>
        </div>
      </section>

      <!-- 인증 방법 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-3">인증 방법</h2>
        <ol class="space-y-3 text-sm text-gray-600">
          <li class="flex gap-3">
            <span class="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold shrink-0">1</span>
            <span><code class="bg-gray-100 px-1.5 py-0.5 rounded text-xs">POST /api/v1/auth/login</code> 으로 로그인하여 <code class="bg-gray-100 px-1.5 py-0.5 rounded text-xs">access_token</code> 획득</span>
          </li>
          <li class="flex gap-3">
            <span class="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold shrink-0">2</span>
            <span>모든 인증 필요 API 요청 시 헤더에 <code class="bg-gray-100 px-1.5 py-0.5 rounded text-xs">Authorization: Bearer &lt;token&gt;</code> 추가</span>
          </li>
          <li class="flex gap-3">
            <span class="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold shrink-0">3</span>
            <span>토큰 유효기간: <strong>24시간</strong> (만료 시 재로그인 필요)</span>
          </li>
        </ol>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router  = useRouter()
const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8017'
const token   = localStorage.getItem('access_token') || ''
const copied  = ref('')
const codeTab = ref('curl')

const maskedToken = computed(() =>
  token.length > 20 ? token.slice(0, 20) + '…' + token.slice(-6) : token
)

const endpoints = [
  { method: 'POST', path: '/api/v1/auth/signup',            desc: '회원가입 → JWT 반환',              auth: false },
  { method: 'POST', path: '/api/v1/auth/login',             desc: '로그인 → JWT 반환',                auth: false },
  { method: 'GET',  path: '/api/v1/user/profile',           desc: '내 프로필 조회',                   auth: true  },
  { method: 'PUT',  path: '/api/v1/user/profile',           desc: '프로필 수정',                      auth: true  },
  { method: 'PUT',  path: '/api/v1/user/password',          desc: '비밀번호 변경',                    auth: true  },
  { method: 'POST', path: '/api/v1/analysis/upload',        desc: '교통 영상 업로드 & 분석 시작',     auth: true  },
  { method: 'GET',  path: '/api/v1/analysis/{id}/status',   desc: '분석 진행 상태 조회',              auth: true  },
  { method: 'GET',  path: '/api/v1/analysis/{id}/stats',    desc: '분석 완료 통계 조회',              auth: true  },
  { method: 'GET',  path: '/api/v1/dashboard/hourly',       desc: '시간대별 평균 통계',               auth: true  },
  { method: 'GET',  path: '/api/v1/history',                desc: '전체 분석 이력 조회',              auth: true  },
  { method: 'DELETE',path:'/api/v1/history/{id}',           desc: '분석 이력 삭제',                   auth: true  },
  { method: 'GET',  path: '/api/v1/export/csv',             desc: 'CSV 내보내기 (session_ids 파라미터)', auth: true },
  { method: 'GET',  path: '/api/v1/export/json',            desc: 'JSON 내보내기',                    auth: true  },
  { method: 'POST', path: '/api/v1/ai/report',              desc: 'AI 분석 리포트 생성',              auth: true  },
  { method: 'WS',   path: '/ws/analysis/{id}',              desc: '실시간 분석 스트림',               auth: false },
]

const snippets = {
  curl: `# 1. 로그인
curl -X POST ${baseUrl}/api/v1/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{"identifier":"your@email.com","password":"yourpassword"}'

# 2. 영상 업로드 (TOKEN을 위에서 받은 access_token으로 교체)
curl -X POST ${baseUrl}/api/v1/analysis/upload \\
  -H "Authorization: Bearer TOKEN" \\
  -F "file=@video.mp4" \\
  -F "location_name=강남대로"

# 3. 결과 조회
curl ${baseUrl}/api/v1/analysis/1/stats \\
  -H "Authorization: Bearer TOKEN"`,

  python: `import requests

BASE = "${baseUrl}"

# 로그인
res   = requests.post(f"{BASE}/api/v1/auth/login",
          json={"identifier": "your@email.com", "password": "yourpassword"})
token = res.json()["access_token"]
auth  = {"Authorization": f"Bearer {token}"}

# 영상 업로드
with open("video.mp4", "rb") as f:
    res = requests.post(f"{BASE}/api/v1/analysis/upload",
            headers=auth,
            files={"file": f},
            data={"location_name": "강남대로"})
session_id = res.json()["session_id"]

# 상태 폴링
import time
while True:
    status = requests.get(f"{BASE}/api/v1/analysis/{session_id}/status",
                headers=auth).json()["status"]
    if status == "DONE":
        break
    time.sleep(3)

# 결과 조회
stats = requests.get(f"{BASE}/api/v1/analysis/{session_id}/stats",
          headers=auth).json()
print(stats)`,

  javascript: `const BASE = "${baseUrl}";

// 로그인
const { access_token: token } = await fetch(\`\${BASE}/api/v1/auth/login\`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ identifier: "your@email.com", password: "yourpassword" }),
}).then(r => r.json());

const auth = { Authorization: \`Bearer \${token}\` };

// 영상 업로드
const form = new FormData();
form.append("file", videoFile);          // File 객체
form.append("location_name", "강남대로");

const { session_id } = await fetch(\`\${BASE}/api/v1/analysis/upload\`, {
  method: "POST", headers: auth, body: form,
}).then(r => r.json());

// 상태 폴링
const poll = setInterval(async () => {
  const { status } = await fetch(\`\${BASE}/api/v1/analysis/\${session_id}/status\`,
    { headers: auth }).then(r => r.json());
  if (status === "DONE") {
    clearInterval(poll);
    const stats = await fetch(\`\${BASE}/api/v1/analysis/\${session_id}/stats\`,
      { headers: auth }).then(r => r.json());
    console.log(stats);
  }
}, 3000);`,
}

const codeSnippet = computed(() => snippets[codeTab.value])

function methodClass(m) {
  return {
    GET:    'bg-green-100 text-green-700',
    POST:   'bg-blue-100 text-blue-700',
    PUT:    'bg-yellow-100 text-yellow-700',
    DELETE: 'bg-red-100 text-red-600',
    WS:     'bg-purple-100 text-purple-700',
  }[m] ?? 'bg-gray-100 text-gray-600'
}

async function copy(text, key) {
  await navigator.clipboard.writeText(text)
  copied.value = key
  setTimeout(() => { copied.value = '' }, 1500)
}
</script>
