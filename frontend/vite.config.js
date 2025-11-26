import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173, // Standard Vue port
    // send it to the Python backend on port 5000"
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000', // Connect to Flask
        changeOrigin: true,
        secure: false,
      }
    }
  }
})