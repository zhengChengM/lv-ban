import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

export default defineConfig({
  // 用原生 ESM 加载 config，避免在 Windows 下写 timestamp 临时文件被 Defender 拦截（EPERM）
  experimental: { configLoader: 'native' },
  plugins: [uni()],
  server: {
    host: '0.0.0.0',
    port: 5175
  }
})
