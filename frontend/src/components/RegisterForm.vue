<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-8 col-lg-6">
        
        <div class="card shadow-sm">
          <div class="card-header bg-success text-white text-center">
            <h4 class="mb-0">Patient Registration</h4>
          </div>
          
          <div class="card-body">
            <form @submit.prevent="handleRegister">
              
              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Username</label>
                  <input v-model="form.username" type="text" class="form-control" required placeholder="Pick a username">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Full Name</label>
                  <input v-model="form.name" type="text" class="form-control" required placeholder="Your full name">
                </div>
              </div>

              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Email Address</label>
                  <input v-model="form.email" type="email" class="form-control" required placeholder="name@example.com">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Mobile Number</label>
                  <input v-model="form.mobile" type="text" class="form-control" required placeholder="10-digit number">
                </div>
              </div>

              <div class="row mb-3">
                <div class="col-md-8">
                  <label class="form-label">Address</label>
                  <input v-model="form.address" type="text" class="form-control" placeholder="House No, Street, City">
                </div>
                <div class="col-md-4">
                  <label class="form-label">Pin Code</label>
                  <input v-model="form.pin_code" type="text" class="form-control" required>
                </div>
              </div>

              <div class="mb-4">
                <label class="form-label">Password</label>
                <input v-model="form.password" type="password" class="form-control" required placeholder="Create a strong password">
              </div>

              <div class="d-grid gap-2">
                <button type="submit" class="btn btn-success text-white">
                  Register & Login
                </button>
              </div>

              <div v-if="error" class="alert alert-danger mt-3 py-2 text-center">
                {{ error }}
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
import axios from 'axios';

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
      error: ''
    }
  },
  methods: {
    async handleRegister() {
      this.error = '';
      
      try {
        // 1. Send Data to Backend
        const res = await axios.post('http://127.0.0.1:5000/api/register', this.form);

        // 2. Prepare Payload for Store (Backend returns token, role, user_id)
        const payload = {
          token: res.data.token,
          role: res.data.role,        
          user_id: res.data.user_id,
          username: this.form.username
        };

        // 3. Manually Update Store (Simulating a Login)
        // We use commit() because we already have the token, no need to dispatch 'login' action again
        this.$store.commit('auth_success', payload);

        // 4. Save to LocalStorage for persistence
        localStorage.setItem('token', payload.token);
        localStorage.setItem('role', payload.role);
        localStorage.setItem('user_id', payload.user_id);
        localStorage.setItem('username', payload.username);
        
        // 5. Set Axios Header
        axios.defaults.headers.common['Authorization'] = payload.token;

        // 6. Redirect to Patient Dashboard
        this.$router.push('/patient');

      } catch (err) {
        if (err.response && err.response.data) {
          this.error = err.response.data.msg;
        } else {
          this.error = "Registration failed. Server might be down.";
        }
      }
    }
  }
}
</script>