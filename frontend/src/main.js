import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import axios from 'axios'
import API from "./api";

API.get("/auth/test").then(res => console.log(res.data)).catch(() => {});

// Import components
import Home from './components/Home.vue'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import UserDashboard from './components/UserDashboard.vue'
import ProviderDashboard from './components/ProviderDashboard.vue'
import ParkingLots from './components/ParkingLots.vue'
import UserHistory from './components/UserHistory.vue'
import UserSummary from './components/UserSummary.vue'
import Payment from './components/Payment.vue'

// Configure axios
axios.defaults.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:5000'
axios.defaults.withCredentials = true

// Routes
const routes = [
  { path: '/', component: Home },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/admin/dashboard', component: AdminDashboard, meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/user/dashboard', component: UserDashboard, meta: { requiresAuth: true } },
  { path: '/provider/dashboard', component: ProviderDashboard, meta: { requiresAuth: true, requiresProvider: true } },
  { path: '/admin/parking-lots', component: ParkingLots, meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/user/history', component: UserHistory, meta: { requiresAuth: true } },
  { path: '/user/summary', component: UserSummary, meta: { requiresAuth: true } },
  { path: '/user/payment', component: Payment, meta: { requiresAuth: true } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guards
router.beforeEach(async (to, from, next) => {
  if (to.meta.requiresAuth) {
    try {
      const response = await axios.get('/api/auth/me')
      const user = response.data.user

      if (to.meta.requiresAdmin && !user.is_admin) {
        next(user.is_provider ? '/provider/dashboard' : '/user/dashboard')
      } else if (to.meta.requiresProvider && !user.is_provider) {
        next(user.is_admin ? '/admin/dashboard' : '/user/dashboard')
      } else {
        next()
      }
    } catch (error) {
      next('/login')
    }
  } else {
    next()
  }
})

const app = createApp(App)
app.use(router)
app.config.globalProperties.$http = axios
app.mount('#app')