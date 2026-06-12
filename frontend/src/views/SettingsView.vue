<template>
  <div class="min-h-screen bg-gray-50">

    <!-- 헤더 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-2xl mx-auto px-6 py-4 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-800">⚙️ 설정</h1>
        <button @click="router.push('/')"
          class="flex items-center gap-1.5 px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-xl hover:bg-gray-200 transition">
          ← 홈
        </button>
      </div>
    </header>

    <main class="max-w-2xl mx-auto px-6 py-8 space-y-6">

      <!-- 계정 정보 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">계정 정보</h2>
        <div v-if="profile" class="space-y-2 text-sm text-gray-600">
          <div class="flex justify-between py-2 border-b border-gray-50">
            <span class="text-gray-400">가입일</span>
            <span>{{ formatDate(profile.created_at) }}</span>
          </div>
          <div class="flex justify-between py-2">
            <span class="text-gray-400">계정 ID</span>
            <span class="font-mono text-xs">#{{ profile.id }}</span>
          </div>
        </div>
        <div v-else class="text-sm text-gray-400">불러오는 중...</div>
      </section>

      <!-- 프로필 수정 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">프로필 수정</h2>
        <form @submit.prevent="saveProfile" class="space-y-4">
          <div>
            <label class="block text-xs text-gray-500 mb-1">사용자명</label>
            <input v-model="profileForm.username" required
              class="w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"/>
          </div>
          <div>
            <label class="block text-xs text-gray-500 mb-1">이메일</label>
            <input v-model="profileForm.email" type="email" required
              class="w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"/>
          </div>
          <p v-if="profileMsg" :class="profileOk ? 'text-green-600' : 'text-red-500'" class="text-sm">{{ profileMsg }}</p>
          <button type="submit" :disabled="profileLoading"
            class="px-5 py-2.5 bg-blue-600 text-white text-sm rounded-xl hover:bg-blue-700 disabled:opacity-50 transition">
            {{ profileLoading ? '저장 중...' : '저장' }}
          </button>
        </form>
      </section>

      <!-- 비밀번호 변경 -->
      <section class="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h2 class="font-bold text-gray-800 mb-4">비밀번호 변경</h2>
        <form @submit.prevent="changePassword" class="space-y-4">
          <div>
            <label class="block text-xs text-gray-500 mb-1">현재 비밀번호</label>
            <input v-model="pwForm.current" type="password" required
              class="w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"/>
          </div>
          <div>
            <label class="block text-xs text-gray-500 mb-1">새 비밀번호</label>
            <input v-model="pwForm.next" type="password" required minlength="6"
              class="w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"/>
          </div>
          <div>
            <label class="block text-xs text-gray-500 mb-1">새 비밀번호 확인</label>
            <input v-model="pwForm.confirm" type="password" required
              class="w-full border rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"/>
          </div>
          <p v-if="pwMsg" :class="pwOk ? 'text-green-600' : 'text-red-500'" class="text-sm">{{ pwMsg }}</p>
          <button type="submit" :disabled="pwLoading"
            class="px-5 py-2.5 bg-gray-800 text-white text-sm rounded-xl hover:bg-gray-900 disabled:opacity-50 transition">
            {{ pwLoading ? '변경 중...' : '비밀번호 변경' }}
          </button>
        </form>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import http from '@/api'

const router = useRouter()
const auth   = useAuthStore()

const profile     = ref(null)
const profileForm = reactive({ username: '', email: '' })
const profileMsg  = ref('')
const profileOk   = ref(false)
const profileLoading = ref(false)

const pwForm    = reactive({ current: '', next: '', confirm: '' })
const pwMsg     = ref('')
const pwOk      = ref(false)
const pwLoading = ref(false)

async function loadProfile() {
  const { data } = await http.get('/api/v1/user/profile')
  profile.value           = data
  profileForm.username    = data.username
  profileForm.email       = data.email
}

async function saveProfile() {
  profileLoading.value = true
  profileMsg.value     = ''
  try {
    const { data } = await http.put('/api/v1/user/profile', profileForm)
    profileOk.value  = true
    profileMsg.value = data.message
    // 토큰·사용자명 갱신
    if (data.access_token) {
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('username', data.username)
      auth.token.value    = data.access_token
      auth.username.value = data.username
    }
    await loadProfile()
  } catch (e) {
    profileOk.value  = false
    profileMsg.value = e.response?.data?.detail || '저장에 실패했습니다.'
  } finally {
    profileLoading.value = false
  }
}

async function changePassword() {
  pwMsg.value = ''
  if (pwForm.next !== pwForm.confirm) {
    pwOk.value = false; pwMsg.value = '새 비밀번호가 일치하지 않습니다.'; return
  }
  pwLoading.value = true
  try {
    const { data } = await http.put('/api/v1/user/password', {
      current_password: pwForm.current,
      new_password:     pwForm.next,
    })
    pwOk.value  = true
    pwMsg.value = data.message
    pwForm.current = pwForm.next = pwForm.confirm = ''
  } catch (e) {
    pwOk.value  = false
    pwMsg.value = e.response?.data?.detail || '변경에 실패했습니다.'
  } finally {
    pwLoading.value = false
  }
}

function formatDate(dt) {
  if (!dt) return '-'
  const utc = dt.endsWith('Z') || dt.includes('+') ? dt : dt + 'Z'
  return new Date(utc).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })
}

onMounted(loadProfile)
</script>
