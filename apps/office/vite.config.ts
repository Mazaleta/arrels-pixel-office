import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/orchestrator': {
        target: 'http://127.0.0.1:8765',
        changeOrigin: false,
        rewrite: (path) => path.replace(/^\/orchestrator/, ''),
      },
    },
  },
  preview: {
    port: 4173,
    strictPort: true,
  },
})
