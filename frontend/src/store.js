import { createStore } from 'vuex'
import axios from 'axios'

export default createStore({
  // 1. State: The data we want to track globally
  state: {
    token: localStorage.getItem('token') || '',
    role: localStorage.getItem('role') || '',
    user_id: localStorage.getItem('user_id') || '',
    username: localStorage.getItem('username') || '',
    name: localStorage.getItem('name') || ''
  },

  // 2. Getters: Helper functions to access state
  getters: {
    isAuthenticated: state => !!state.token,
    userRole: state => state.role,
    currentUserId: state => state.user_id,
    currentUsername: state => state.username
  },

  // 3. Mutations: The ONLY way to actually change the state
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
      state.status = 'error'
    },
    logout(state) {
      state.token = ''
      state.role = ''
      state.user_id = ''
      state.username = ''
    }
  },

  // 4. Actions: Async functions (like API calls) that commit mutations
  actions: {
    async login({ commit }, user) {
      try {
        // Call the Flask Login API
        const res = await axios.post('http://127.0.0.1:5000/api/login', user)
        
        // Prepare data
        const payload = {
            token: res.data.token,
            role: res.data.role,
            user_id: res.data.user_id,
            username: res.data.username,
            name: res.data.name
        }

        // Save to LocalStorage (so data persists on refresh)
        localStorage.setItem('token', payload.token)
        localStorage.setItem('role', payload.role)
        localStorage.setItem('user_id', payload.user_id)
        localStorage.setItem('username', payload.username)
        localStorage.setItem('name', payload.name)

        // Update State
        commit('auth_success', payload)
        
        // Set Axios default header for future requests
        axios.defaults.headers.common['Authorization'] = payload.token
        
        return res
      } catch (err) {
        commit('auth_error')
        localStorage.removeItem('token')
        localStorage.removeItem('role')
        localStorage.removeItem('user_id')
        localStorage.removeItem('username')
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
    }
  }
})