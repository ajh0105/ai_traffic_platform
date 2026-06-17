import axios from 'axios'
import router from '@/router'
import { createDemoAdapter } from '@/demo/adapter'

const DEMO = import.meta.env.VITE_DEMO_MODE === 'true'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8017',
  timeout: 30000,
  // 데모 모드: 실제 HTTP 요청 대신 목업 어댑터 사용
  adapter: DEMO ? createDemoAdapter() : undefined,
})

http.interceptors.request.use(config => {
  const t = localStorage.getItem('access_token')
  if (t) config.headers.Authorization = `Bearer ${t}`
  return config
})

http.interceptors.response.use(
  res => res,
  err => {
    if (!DEMO && err.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('username')
      router.push('/login')
    }
    return Promise.reject(err)
  }
)

export default http
