import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: '0.0.0.0',   // 컨테이너 외부 접근 허용
    port: 5173,
    watch: { usePolling: true },  // Docker 볼륨 환경 HMR 안정화
  },
})
