import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { localApiProxy } from './local-api-proxy.mjs'
import { pwaBuild } from './pwa-build.mjs'

export default defineConfig(({ mode }) => ({
  plugins: [localApiProxy(), react(), tailwindcss(), mode !== 'demo' && pwaBuild()],
  server: { host: '127.0.0.1', port: mode === 'demo' ? 5174 : 5173, strictPort: true, cors: false },
  preview: { host: '127.0.0.1', port: mode === 'demo' ? 5174 : 5173, strictPort: true, cors: false },
}))
