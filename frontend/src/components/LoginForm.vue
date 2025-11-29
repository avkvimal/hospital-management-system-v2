<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-4">
        
        <div class="card shadow-sm">
          <div class="card-header bg-primary text-white text-center">
            <h4 class="mb-0">HMS Login</h4>
          </div>
          
          <div class="card-body">
            <form @submit.prevent="handleLogin">
              
              <div class="mb-3">
                <label for="username" class="form-label">Username</label>
                <input 
                  type="text" 
                  id="username" 
                  v-model="username" 
                  class="form-control" 
                  placeholder="Enter username" 
                  required 
                />
              </div>

              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input 
                  type="password" 
                  id="password" 
                  v-model="password" 
                  class="form-control" 
                  placeholder="Enter password" 
                  required 
                />
              </div>

              <div class="d-grid gap-2">
                <button type="submit" class="btn btn-primary" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
                  {{ loading ? 'Logging in...' : 'Login' }}
                </button>
              </div>

              <div v-if="error" class="alert alert-danger mt-3 py-2 text-center" role="alert">
                <i class="bi bi-exclamation-triangle-fill"></i> {{ error }}
              </div>

            </form>
          </div>
          
          <div class="card-footer text-center bg-white">
            <small class="text-muted">
              Don't have an account? 
              <router-link to="/register" class="text-decoration-none">Register here</router-link>
            </small>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'LoginForm',
data() {
  return {
    username: '',
    password: '',
    error: '',
    loading: false  // Add loading state
  }
},
  methods: {
    async handleLogin() {
      this.error = ''
      this.loading = true  // Show loading
      
      try {
        await this.$store.dispatch('login', {
          username: this.username,
          password: this.password
        })
        
        const role = this.$store.getters.userRole
        const roleRoutes = {
          admin: '/admin',
          doctor: '/doctor',
          patient: '/patient'
        }

        if (roleRoutes[role]) {
          this.$router.push(roleRoutes[role])
        } else {
          this.error = "Unknown role detected."
        }
      } catch (err) {
        if (err.response && err.response.data) {
          this.error = err.response.data.msg || "Invalid credentials"
        } else {
          this.error = "Server error. Is the backend running?"
        }
      } finally {
        this.loading = false  // Hide loading
      }
    }
  }
}
</script>

<style scoped>
.card {
  border: none;
  border-radius: 10px;
}
.card-header {
  border-radius: 10px 10px 0 0;
}
</style>