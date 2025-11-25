<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary" v-if="user">
      <div class="container">
        <router-link class="navbar-brand" to="/">
          <i class="fas fa-parking me-2"></i> Vehicle Parking System
        </router-link>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item" v-if="user.is_admin">
              <router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="user.is_admin">
              <router-link class="nav-link" to="/admin/parking-lots">Parking Lots</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin">
              <router-link class="nav-link" to="/user/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin">
              <router-link class="nav-link" to="/user/history">History</router-link>
            </li>
            <li class="nav-item" v-if="!user.is_admin">
              <router-link class="nav-link" to="/user/summary">Summary</router-link>
            </li>
            <li class="nav-item dropdown">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                <i class="fas fa-user-circle me-1"></i> {{ user.name }}
              </a>
              <ul class="dropdown-menu">
                <li><a class="dropdown-item" href="#" @click="logout">Logout</a></li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <div class="container my-4" v-if="!user">
      <nav class="navbar navbar-expand-lg navbar-light bg-light mb-4">
        <div class="container">
          <router-link class="navbar-brand" to="/">
            <i class="fas fa-parking me-2"></i> Vehicle Parking System
          </router-link>
          <div class="navbar-nav ms-auto">
            <router-link class="nav-link" to="/login">Login</router-link>
            <router-link class="nav-link" to="/register">Register</router-link>
          </div>
        </div>
      </nav>
    </div>

    <div class="container my-4">
      <div v-if="message" :class="`alert alert-${messageType} alert-dismissible fade show`">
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
      setTimeout(() => {
        this.clearMessage()
      }, 5000)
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
  background-color: #f8f9fa;
}

.card {
  border-radius: 1rem;
  border: none;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
  transition: transform 0.3s, box-shadow 0.3s;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 15px rgba(0,0,0,0.15);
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
  font-weight: 600;
  font-size: 1.4rem;
}

.form-control, .form-select {
  border-radius: 0.5rem;
  border: 2px solid #e0e0e0;
  transition: all 0.3s;
}

.form-control:focus, .form-select:focus {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
}
</style>