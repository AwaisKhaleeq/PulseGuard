import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],
  server: {
    proxy: {
      '/health': 'http://localhost:8000',
      '/auth': 'http://localhost:8000',
      '/machines': 'http://localhost:8000',
      '/sensors': 'http://localhost:8000',
      '/ingest': 'http://localhost:8000',
      '/alarms': 'http://localhost:8000',
      '/tickets': 'http://localhost:8000',
      '/reports': 'http://localhost:8000',
      '/audit': 'http://localhost:8000',
      '/datasources': 'http://localhost:8000',
      '/user_roles': 'http://localhost:8000',
    }
  }
})
