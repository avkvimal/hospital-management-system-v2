<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-8 col-lg-6">
        
        <div class="card shadow-sm">
          <div class="card-header bg-success text-white text-center">
            <h4 class="mb-0">
              <i class="bi bi-person-plus-fill"></i> Patient Registration
            </h4>
          </div>
          
          <div class="card-body">
            <form @submit.prevent="handleRegister">
              
              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Username</label>
                  <input 
                    v-model="form.username" 
                    type="text" 
                    class="form-control" 
                    required 
                    minlength="3"
                    placeholder="Pick a username"
                    :disabled="loading"
                  >
                </div>
                <div class="col-md-6">
                  <label class="form-label">Full Name</label>
                  <input 
                    v-model="form.name" 
                    type="text" 
                    class="form-control" 
                    required 
                    placeholder="Your full name"
                    :disabled="loading"
                  >
                </div>
              </div>

              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Email Address</label>
                  <input 
                    v-model="form.email" 
                    type="email" 
                    class="form-control" 
                    required 
                    placeholder="name@example.com"
                    :disabled="loading"
                  >
                </div>
                <div class="col-md-6">
                  <label class="form-label">Mobile Number</label>
                  <input 
                    v-model="form.mobile" 
                    type="tel" 
                    class="form-control" 
                    required 
                    pattern="[6-9][0-9]{9}"
                    placeholder="10-digit number"
                    :disabled="loading"
                  >
                  <small class="text-muted">Must start with 6-9</small>
                </div>
              </div>

              <div class="row mb-3">
                <div class="col-md-8">
                  <label class="form-label">Address</label>
                  <input 
                    v-model="form.address" 
                    type="text" 
                    class="form-control" 
                    required
                    placeholder="House No, Street, City"
                    :disabled="loading"
                  >
                </div>
                <div class="col-md-4">
                  <label class="form-label">Pin Code</label>
                  <input 
                    v-model="form.pin_code" 
                    type="text" 
                    class="form-control" 
                    required
                    pattern="[0-9]{6}"
                    placeholder="6 digits"
                    :disabled="loading"
                  >
                </div>
              </div>

              <div class="mb-4">
                <label class="form-label">Password</label>
                <input 
                  v-model="form.password" 
                  type="password" 
                  class="form-control" 
                  required 
                  minlength="8"
                  placeholder="Min 8 characters"
                  :disabled="loading"
                >
                <small class="text-muted">At least 8 characters</small>
              </div>

              <div class="d-grid gap-2">
                <button type="submit" class="btn btn-success text-white" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Registering...' : 'Register & Login' }}
                </button>
              </div>

              <div v-if="error" class="alert alert-danger mt-3 py-2 text-center">
                <i class="bi bi-exclamation-triangle-fill"></i> {{ error }}
              </div>

              <div v-if="success" class="alert alert-success mt-3 py-2 text-center">
                <i class="bi bi-check-circle-fill"></i> {{ success }}
              </div>

            </form>
          </div>

          <div class="card-footer text-center bg-white">
            <small class="text-muted">
              Already have an account? 
              <router-link to="/login" class="text-decoration-none">Login here</router-link>
            </small>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'RegisterForm',
  data() {
    return {
      form: {
        username: '',
        name: '',
        email: '',
        password: '',
        mobile: '',
        address: '',
        pin_code: ''
      },
      error: '',
      success: '',
      loading: false
    }
  },
  methods: {
    async handleRegister() {
      this.error = ''
      this.success = ''
      this.loading = true
      
      try {
        // CRITICAL FIX #1: Use relative URL (respects axios.defaults.baseURL)
        const res = await this.$axios.post('/api/register', this.form)

        this.success = 'Registration successful! Logging you in...'

        // CRITICAL FIX #3: Reuse login action from store (DRY principle)
        // Wait a moment to show success message
        await new Promise(resolve => setTimeout(resolve, 1000))

        // Login with the credentials
        await this.$store.dispatch('login', {
          username: this.form.username,
          password: this.form.password
        })

        // Redirect to patient dashboard
        this.$router.push('/patient')

      } catch (err) {
        if (err.response && err.response.data) {
          this.error = err.response.data.msg || 'Registration failed'
        } else {
          this.error = "Registration failed. Server might be down."
        }
      } finally {
        this.loading = false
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
