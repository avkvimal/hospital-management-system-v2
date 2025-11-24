import { createRouter, createWebHistory } from 'vue-router'

//Import your Components
import LoginForm from './components/LoginForm.vue'
import RegisterForm from './components/RegisterForm.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import DoctorDashboard from './components/DoctorDashboard.vue'
import PatientDashboard from './components/PatientDashboard.vue'

// Define the Routes
const routes = [
  { 
    path: '/', 
    redirect: '/login' 
  },
  { 
    path: '/login', 
    name: 'Login', 
    component: LoginForm 
  },
  { 
    path: '/register', 
    name: 'Register', 
    component: RegisterForm 
  },
  
  // --- Protected Routes ---
  { 
    path: '/admin', 
    name: 'AdminDashboard', 
    component: AdminDashboard,
    meta: { requiresAuth: true, role: 'admin' }
  },
  { 
    path: '/doctor', 
    name: 'DoctorDashboard', 
    component: DoctorDashboard,
    meta: { requiresAuth: true, role: 'doctor' }
  },
  { 
    path: '/patient', 
    name: 'PatientDashboard', 
    component: PatientDashboard,
    meta: { requiresAuth: true, role: 'patient' }
  },
  
  // Catch-all 404 (Optional)
  {
    path: '/:pathMatch(.*)*',
    redirect: '/login'
  }
]

// Create Router Instance
const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation Guard (Security)
// This runs before every page change
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const userRole = localStorage.getItem('role')

  // Check if route requires auth
  if (to.meta.requiresAuth) {
    if (!token) {
      // Not logged in? Go to login
      next('/login')
    } else {
      // Logged in? Check if role matches
      if (to.meta.role && to.meta.role !== userRole) {
        // Wrong role? Redirect to their correct dashboard
        if (userRole === 'admin') next('/admin')
        else if (userRole === 'doctor') next('/doctor')
        else if (userRole === 'patient') next('/patient')
        else next('/login')
      } else {
        // Allowed
        next()
      }
    }
  } else {
    // Public route (Login/Register) - allow access
    next()
  }
})

export default router