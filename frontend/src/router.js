import { createRouter, createWebHistory } from 'vue-router'
import store from './store'  // Import Vuex store

// Import Components (adjust paths if router.js is in router/index.js)
import LoginForm from '@/components/LoginForm.vue'
import RegisterForm from '@/components/RegisterForm.vue'
import AdminDashboard from '@/components/AdminDashboard.vue'
import DoctorDashboard from '@/components/DoctorDashboard.vue'
import PatientDashboard from '@/components/PatientDashboard.vue'
import DoctorHistory from '@/components/DoctorHistory.vue';

// Define Routes
const routes = [
  { 
    path: '/', 
    redirect: '/login' 
  },
  { 
    path: '/login', 
    name: 'Login', 
    component: LoginForm,
    meta: { requiresGuest: true }  // Only for non-logged-in users
  },
  { 
    path: '/register', 
    name: 'Register', 
    component: RegisterForm,
    meta: { requiresGuest: true }  // Only for non-logged-in users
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
  
  // Catch-all 404
  {
    path: '/:pathMatch(.*)*',
    redirect: '/login'
  },

  {
    path: '/doctor/history',
    name: 'DoctorHistory',
    component: DoctorHistory
  }
]

// Create Router Instance
const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation Guard (Security)
router.beforeEach((to, from, next) => {
  // Get auth state from Vuex store (single source of truth)
  const isAuthenticated = store.getters.isAuthenticated
  const userRole = store.getters.userRole

  // Handle guest-only routes (login/register)
  if (to.meta.requiresGuest && isAuthenticated) {
    // Already logged in? Redirect to their dashboard
    if (userRole === 'admin') return next('/admin')
    if (userRole === 'doctor') return next('/doctor')
    if (userRole === 'patient') return next('/patient')
    return next('/login')
  }

  // Handle protected routes
  if (to.meta.requiresAuth) {
    if (!isAuthenticated) {
      // Not logged in? Go to login
      return next('/login')
    }
    
    // Check role-based access
    if (to.meta.role && to.meta.role !== userRole) {
      // Wrong role? Redirect to correct dashboard
      if (userRole === 'admin') return next('/admin')
      if (userRole === 'doctor') return next('/doctor')
      if (userRole === 'patient') return next('/patient')
      return next('/login')
    }
  }

  // Allow navigation
  next()
})

export default router
