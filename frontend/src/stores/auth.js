import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import { DEMO_TOKEN, DEMO_USER, DEMO_CREDENTIALS } from '@/demo/data'

const DEMO = import.meta.env.VITE_DEMO_MODE === 'true'
const http  = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8017' })

export const useAuthStore = defineStore('auth', () => {
  const token    = ref(localStorage.getItem('access_token') || '')
  const username = ref(localStorage.getItem('username') || '')
  const isAuth   = computed(() => !!token.value)

  async function login(payload) {
    if (DEMO) {
      const id = payload.identifier
      const ok = (id === DEMO_CREDENTIALS.identifier || id === DEMO_USER.email) &&
                 payload.password === DEMO_CREDENTIALS.password
      if (!ok) throw { response: { data: { detail: `데모 계정: ${DEMO_CREDENTIALS.identifier} / ${DEMO_CREDENTIALS.password}` } } }
      _save({ access_token: DEMO_TOKEN, username: DEMO_USER.username })
      return
    }
    const { data } = await http.post('/api/v1/auth/login', payload)
    _save(data.data || data)
  }

  async function signup(payload) {
    if (DEMO) throw { response: { data: { detail: '데모 모드에서는 회원가입을 사용할 수 없습니다.' } } }
    const { data } = await http.post('/api/v1/auth/signup', payload)
    _save(data.data || data)
  }

  function logout() {
    token.value = ''; username.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('username')
  }

  function _save(d) {
    const at = d.access_token || d.accessToken
    const un = d.username
    if (at) { token.value = at; localStorage.setItem('access_token', at) }
    if (un) { username.value = un; localStorage.setItem('username', un) }
  }

  return { token, username, isAuth, login, signup, logout }
})
