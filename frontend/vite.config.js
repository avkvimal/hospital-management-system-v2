import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  
  // Define path aliases
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  
  // Development server configuration
  server: {
    port: 5173,
    host: true, // Expose to network (accessible via IP)
    open: true, // Auto-open browser on start
    
    // Proxy API requests to Flask backend
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
        secure: false,
        // Optional: Log proxy requests for debugging
        configure: (proxy, options) => {
          proxy.on('proxyReq', (proxyReq, req, res) => {
            console.log(`[Proxy] ${req.method} ${req.url} → ${options.target}${req.url}`)
          })
        }
      }
    }
  },
  
  // Production build configuration
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false, // Disable sourcemaps in production
    
    // Optimize build
    rollupOptions: {
      output: {
        manualChunks: {
          'vendor': ['vue', 'vue-router', 'vuex', 'axios'],
          'charts': ['chart.js', 'vue-chartjs'],
          'pdf': ['html2canvas', 'jspdf']
        }
      }
    }
  }
})
