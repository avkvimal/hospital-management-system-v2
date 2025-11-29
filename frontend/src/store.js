import { createStore } from 'vuex'
import axios from 'axios'

export default createStore({
  // State: Global data
  state: {
    token: localStorage.getItem('token') || '',
    role: localStorage.getItem('role') || '',
    user_id: localStorage.getItem('user_id') || '',
    username: localStorage.getItem('username') || '',
    name: localStorage.getItem('name') || '',
    status: ''  // Added to match mutation usage
  },

  // Getters: Access state
  getters: {
    isAuthenticated: state => !!state.token,
    userRole: state => state.role,
    currentUserId: state => state.user_id,
    currentUsername: state => state.username,
    authToken: state => state.token  // CRITICAL FIX: Added for axios interceptor
  },

  // Mutations: Change state (synchronous only)
  mutations: {
    auth_success(state, payload) {
      state.token = payload.token
      state.role = payload.role
      state.user_id = payload.user_id
      state.username = payload.username
      state.name = payload.name
      state.status = 'success'
    },
    auth_error(state) {
      state.token = ''
      state.role = ''
      state.user_id = ''
      state.username = ''
      state.name = ''
      state.status = 'error'
    },
    logout(state) {
      state.token = ''
      state.role = ''
      state.user_id = ''
      state.username = ''
      state.name = ''
      state.status = ''
    }
  },

  // Actions: Async operations
  actions: {
    async login({ commit }, user) {
      try {
        // CRITICAL FIX: Use relative URL (axios.defaults.baseURL is set in main.js)
        const res = await axios.post('/api/login', user)
        
        const payload = {
          token: res.data.token,
          role: res.data.role,
          user_id: res.data.user_id,
          username: res.data.username,
          name: res.data.name
        }

        // Save to localStorage
        localStorage.setItem('token', payload.token)
        localStorage.setItem('role', payload.role)
        localStorage.setItem('user_id', payload.user_id)
        localStorage.setItem('username', payload.username)
        localStorage.setItem('name', payload.name)

        // Update Vuex state
        commit('auth_success', payload)
        
        // CRITICAL FIX: Set correct Authorization header format
        axios.defaults.headers.common['Authorization'] = `Bearer ${payload.token}`
        
        return res
      } catch (err) {
        commit('auth_error')
        
        // Clear localStorage on error
        localStorage.removeItem('token')
        localStorage.removeItem('role')
        localStorage.removeItem('user_id')
        localStorage.removeItem('username')
        localStorage.removeItem('name')
        
        throw err
      }
    },

    logout({ commit }) {
      return new Promise((resolve) => {
        commit('logout')
        localStorage.clear()
        delete axios.defaults.headers.common['Authorization']
        resolve()
      })
    },

    // Optional: Restore auth state on page refresh
    initAuth({ commit }) {
      const token = localStorage.getItem('token')
      if (token) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
      }
    }
  }
})
