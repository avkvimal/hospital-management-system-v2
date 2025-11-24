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
                <button type="submit" class="btn btn-primary">
                  Login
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
      error: ''
    }
  },
  methods: {
    async handleLogin() {
      this.error = '' // Clear previous errors
      
      try {
        // 1. Dispatch the 'login' action defined in store.js
        // This handles the API call AND updates the global state (Token/Role)
        await this.$store.dispatch('login', {
          username: this.username,
          password: this.password
        });

        // 2. Get the role from the store to decide where to go
        const role = this.$store.getters.userRole;

        // 3. Redirect based on the routes defined in router.js
        if (role === 'admin') {
          this.$router.push('/admin');
        } else if (role === 'doctor') {
          this.$router.push('/doctor');
        } else if (role === 'patient') {
          this.$router.push('/patient');
        } else {
          this.error = "Unknown role detected.";
        }

      } catch (err) {
        // The store throws an error if login fails
        if (err.response && err.response.data) {
          this.error = err.response.data.msg || "Invalid credentials";
        } else {
          this.error = "Server error. Is the backend running?";
        }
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