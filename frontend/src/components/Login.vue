<template>
  <div class="row">
    <div class="col-md-6 offset-md-3">
      <div class="card shadow">
        <div class="card-header bg-primary text-white">
          <h4 class="mb-0"><i class="fas fa-sign-in-alt me-2"></i>Login</h4>
        </div>
        <div class="card-body">
          <form @submit.prevent="login">
            <div class="mb-3">
              <label class="form-label">Email</label>
              <input 
                type="email" 
                class="form-control" 
                v-model="form.email" 
                placeholder="Enter your email"
                required
              >
            </div>
            
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input 
                type="password" 
                class="form-control" 
                v-model="form.password" 
                placeholder="Enter your password"
                required
              >
            </div>
            
            <div class="mb-3 form-check">
              <input type="checkbox" class="form-check-input" v-model="form.remember">
              <label class="form-check-label">Remember Me</label>
            </div>
            
            <div class="d-grid">
              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Login
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer text-center">
          <p class="mb-0">Don't have an account? <router-link to="/register">Register here</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Login',
  data() {
    return {
      form: {
        email: '',
        password: '',
        remember: false
      },
      loading: false
    }
  },
  methods: {
    async login() {
      this.loading = true
      try {
        const response = await this.$http.post('/api/auth/login', this.form)
        this.$emit('user-updated', response.data.user)
        this.$emit('message', 'Login successful!', 'success')
        
        // Redirect based on user role
        if (response.data.user.is_admin) {
          this.$router.push('/admin/dashboard')
        } else {
          this.$router.push('/user/dashboard')
        }
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Login failed', 'danger')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>