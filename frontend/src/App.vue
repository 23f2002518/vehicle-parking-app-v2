<template>
  <div id="app">
    <!-- Logged-in Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark" style="background:#1e293b" v-if="user">
      <div class="container">
        <router-link class="navbar-brand fw-bold" to="/">
          <i class="fas fa-parking me-2"></i>ParkEasy <span class="fw-light opacity-75">B2B</span>
        </router-link>
        
        <button class="navbar-toggler border-0" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto align-items-lg-center gap-1">
            <li class="nav-item" v-if="user.is_admin">
              <router-link class="nav-link" to="/admin/dashboard"><i class="fas fa-tachometer-alt me-1"></i>Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="user.is_admin">
              <router-link class="nav-link" to="/admin/parking-lots"><i class="fas fa-building me-1"></i>Parking Lots</router-link>
            </li>
            <li class="nav-item" v-if="user.is_provider">
              <router-link class="nav-link" to="/provider/dashboard"><i class="fas fa-store me-1"></i>Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin && !user.is_provider">
              <router-link class="nav-link" to="/user/dashboard"><i class="fas fa-home me-1"></i>Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin && !user.is_provider">
              <router-link class="nav-link" to="/user/history"><i class="fas fa-history me-1"></i>History</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin && !user.is_provider">
              <router-link class="nav-link" to="/user/summary"><i class="fas fa-chart-pie me-1"></i>Summary</router-link>
            </li>
            <li class="nav-item dropdown ms-lg-2">
              <a class="nav-link dropdown-toggle d-flex align-items-center" href="#" role="button" data-bs-toggle="dropdown">
                <span class="user-avatar me-2">{{ user.name?.charAt(0)?.toUpperCase() }}</span>
                {{ user.name }}
              </a>
              <ul class="dropdown-menu dropdown-menu-end shadow border-0">
                <li>
                  <span class="dropdown-item-text small text-muted">
                    <i class="fas fa-envelope me-1"></i>{{ user.email }}
                  </span>
                </li>
                <li><hr class="dropdown-divider"></li>
                <li><a class="dropdown-item text-danger" href="#" @click="logout"><i class="fas fa-sign-out-alt me-2"></i>Logout</a></li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <!-- Guest Navbar -->
    <div class="container my-4" v-if="!user">
      <nav class="navbar navbar-expand-lg navbar-light bg-white rounded-3 shadow-sm mb-4 px-3">
        <div class="container-fluid">
          <router-link class="navbar-brand fw-bold" to="/">
            <i class="fas fa-parking me-2 text-primary"></i>ParkEasy <span class="text-muted fw-light">B2B</span>
          </router-link>
          <div class="navbar-nav ms-auto gap-2">
            <router-link class="btn btn-outline-primary btn-sm" to="/login"><i class="fas fa-sign-in-alt me-1"></i>Login</router-link>
            <router-link class="btn btn-primary btn-sm" to="/register"><i class="fas fa-user-plus me-1"></i>Register</router-link>
          </div>
        </div>
      </nav>
    </div>

    <div class="container my-4">
      <div v-if="message" :class="`alert alert-${messageType} alert-dismissible fade show shadow-sm border-0`">
        <i :class="`fas ${messageType === 'success' ? 'fa-check-circle' : messageType === 'danger' ? 'fa-exclamation-circle' : 'fa-info-circle'} me-2`"></i>
        {{ message }}
        <button type="button" class="btn-close" @click="clearMessage"></button>
      </div>
      
      <router-view @message="showMessage" @user-updated="updateUser"></router-view>
    </div>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      user: null,
      message: '',
      messageType: 'info'
    }
  },
  async mounted() {
    await this.checkAuth()
  },
  methods: {
    async checkAuth() {
      try {
        const response = await this.$http.get('/api/auth/me')
        this.user = response.data.user
      } catch (error) {
        this.user = null
      }
    },
    async logout() {
      try {
        await this.$http.post('/api/auth/logout')
        this.user = null
        this.$router.push('/')
        this.showMessage('Logged out successfully', 'success')
      } catch (error) {
        this.showMessage('Error logging out', 'danger')
      }
    },
    updateUser(user) {
      this.user = user
    },
    showMessage(message, type = 'info') {
      this.message = message
      this.messageType = type
      setTimeout(() => { this.clearMessage() }, 5000)
    },
    clearMessage() {
      this.message = ''
    }
  }
}
</script>

<style>
body {
  font-family: 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #f0f2f5;
}

.card {
  border-radius: 1rem;
  border: none;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  transition: transform 0.3s, box-shadow 0.3s;
}
.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
}

.btn {
  border-radius: 0.5rem;
  font-weight: 500;
  transition: all 0.3s;
}
.btn:hover {
  transform: translateY(-1px);
}

.navbar-brand {
  font-weight: 700;
  font-size: 1.4rem;
}

.user-avatar {
  width: 32px; height: 32px;
  background: rgba(255,255,255,.25);
  border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: .85rem;
}

.form-control, .form-select {
  border-radius: 0.5rem;
  border: 2px solid #e0e0e0;
  transition: all 0.3s;
}
.form-control:focus, .form-select:focus {
  border-color: #4f7cff;
  box-shadow: 0 0 0 0.2rem rgba(79, 124, 255, 0.15);
}

.alert {
  border-radius: 0.75rem;
}

/* Smooth page transitions */
.container { transition: opacity .3s; }
</style>