import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { localApiProxy } from './local-api-proxy.mjs'

export default defineConfig({
  plugins: [localApiProxy(), react(), tailwindcss()],
  server: { host: '127.0.0.1', port: 5173, strictPort: true, cors: false },
  preview: { host: '127.0.0.1', port: 5173, strictPort: true, cors: false },
})
