import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

const backend = 'http://127.0.0.1:8000'

export default defineConfig({
  // 用原生 ESM 加载 config，避免在 Windows 下写 timestamp 临时文件被 Defender 拦截（EPERM）
  experimental: { configLoader: 'native' },
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5180,
    open: false,
    proxy: {
      '/api': { target: backend, changeOrigin: true },
      '/static': { target: backend, changeOrigin: true },
      '/uploads': { target: backend, changeOrigin: true }
    }
  }
})
