<template>
  <div class="row">
    <div class="col-md-8 offset-md-2">
      <div class="card shadow">
        <div class="card-header bg-primary text-white">
          <h4 class="mb-0"><i class="fas fa-user-plus me-2"></i>Register</h4>
        </div>
        <div class="card-body">
          <form @submit.prevent="register">
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Full Name</label>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="form.name" 
                  placeholder="Enter your full name"
                  required
                >
              </div>
              
              <div class="col-md-6 mb-3">
                <label class="form-label">Email</label>
                <input 
                  type="email" 
                  class="form-control" 
                  v-model="form.email" 
                  placeholder="Enter your email"
                  required
                >
              </div>
            </div>
            
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  v-model="form.password" 
                  placeholder="Create a password"
                  required
                >
              </div>
              
              <div class="col-md-6 mb-3">
                <label class="form-label">Confirm Password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  v-model="form.confirmPassword" 
                  placeholder="Confirm your password"
                  required
                >
              </div>
            </div>
            
            <div class="mb-3">
              <label class="form-label">Address</label>
              <input 
                type="text" 
                class="form-control" 
                v-model="form.address" 
                placeholder="Enter your address"
                required
              >
            </div>
            
            <div class="mb-3">
              <label class="form-label">PIN Code</label>
              <input 
                type="text" 
                class="form-control" 
                v-model="form.pin_code" 
                placeholder="Enter your PIN code"
                required
              >
            </div>
            
            <div class="d-grid">
              <button type="submit" class="btn btn-primary" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Register
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer text-center">
          <p class="mb-0">Already have an account? <router-link to="/login">Login here</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Register',
  data() {
    return {
      form: {
        name: '',
        email: '',
        password: '',
        confirmPassword: '',
        address: '',
        pin_code: ''
      },
      loading: false
    }
  },
  methods: {
    async register() {
      if (this.form.password !== this.form.confirmPassword) {
        this.$emit('message', 'Passwords do not match', 'danger')
        return
      }
      
      this.loading = true
      try {
        await this.$http.post('/api/auth/register', this.form)
        this.$emit('message', 'Registration successful! Please login.', 'success')
        this.$router.push('/login')
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Registration failed', 'danger')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>