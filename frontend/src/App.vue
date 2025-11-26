<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">Leopardo HMS Portal</a>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto">
            
            <li class="nav-item" v-if="!isLoggedIn">
              <router-link class="nav-link" to="/login">Login</router-link>
            </li>
            <li class="nav-item" v-if="!isLoggedIn">
              <router-link class="nav-link" to="/register">Register</router-link>
            </li>

            <li class="nav-item" v-if="role === 'admin'">
              <router-link class="nav-link" to="/admin">Admin Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="role === 'doctor'">
              <router-link class="nav-link" to="/doctor">Doctor Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="role === 'patient'">
              <router-link class="nav-link" to="/patient">Patient Dashboard</router-link>
            </li>
          </ul>
          
          <div class="d-flex align-items-center" v-if="isLoggedIn">
            <span class="navbar-text me-3 text-light">
              <i class="bi bi-person-circle"></i> {{ username }} ({{ role }})
            </span>
            <button class="btn btn-outline-danger btn-sm" @click="logout">
              Logout
            </button>
          </div>
        </div>
      </div>
    </nav>

    <div class="container">
      <router-view />
    </div>

  </div>
</template>

<script>
export default {
  name: 'App',
  computed: {
    // These functions look at store.js to see if we are logged in
    isLoggedIn() { 
      return this.$store.getters.isAuthenticated 
    },
    role() { 
      return this.$store.getters.userRole 
    },
    username() { 
      return this.$store.getters.currentUsername 
    }
  },
  methods: {
    logout() {
      // Dispatch the logout action in store.js
      this.$store.dispatch('logout')
        .then(() => {
          // Redirect to login page after logout
          this.$router.push('/login')
        })
    }
  }
}
</script>

<style>
/* Optional: Global styles can go here */
#app {
  min-height: 100vh;
}
</style>