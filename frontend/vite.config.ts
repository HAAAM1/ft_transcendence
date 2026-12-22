import { reactRouter } from '@react-router/dev/vite'
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  optimizeDeps: {
    include: ['react-voice-visualizer'],
  },
  plugins: [
    tailwindcss(),
    reactRouter()
  ],
})
