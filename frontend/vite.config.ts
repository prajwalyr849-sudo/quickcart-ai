import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// FastAPI backend runs on port 8000. Proxy /api/v1 so the frontend's
// shared fetchRecipes() (and other API clients) reach the backend in dev.
const API_PROXY_TARGET = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  // Default base ('/') so nested SPA routes resolve hashed assets correctly.
  base: '/',
  server: {
    proxy: {
      '/api/v1': {
        target: API_PROXY_TARGET,
        changeOrigin: true,
      },
    },
  },
})