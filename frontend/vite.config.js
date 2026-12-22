/** Vite 由 npm 脚本调用，负责 Vue 编译、同源代理和生产构建时的图表拆包。 */
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

/** 把 ECharts 的绘图引擎单独缓存，仅统计页面需要它。 */
function chartChunk(id) {
  if (id.includes('/node_modules/zrender/')) return 'chart-renderer'
}

export default defineConfig({
  plugins: [vue()],
  build: { rollupOptions: { output: { manualChunks: chartChunk } } },
  server: {
    host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
