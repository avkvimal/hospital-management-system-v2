import { createApp } from 'vue'
import App from './App.vue'
import router from './router' 
import store from './store'
import axios from 'axios'

// Axios Configuration (API Client)
axios.defaults.baseURL = 'http://localhost:5000'  // Flask backend URL
axios.defaults.headers.common['Content-Type'] = 'application/json'

// Request interceptor: Add JWT token to all requests
axios.interceptors.request.use(
  config => {
    const token = store.getters.authToken
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// Response interceptor: Handle 401 Unauthorized globally
axios.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      // Token expired or invalid - logout user
      store.dispatch('logout')
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

// Make axios available globally
const app = createApp(App)

// Attach axios to global properties (accessible via this.$axios in components)
app.config.globalProperties.$axios = axios

// Vue Plugins
app.use(router)
app.use(store)

// Global Error Handler
app.config.errorHandler = (err, vm, info) => {
  console.error('Global error:', err)
  console.error('Error info:', info)
}

// Mount App
app.mount('#app')
