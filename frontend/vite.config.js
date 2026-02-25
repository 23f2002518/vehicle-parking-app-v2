import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  base: process.env.GITHUB_ACTIONS ? '/vehicle-parking-app-v2/' : '/',
  server: {
    port: 5173,
  },
})
