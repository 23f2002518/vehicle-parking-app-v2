<template>
  <div class="row">
    <div class="col-md-6 offset-md-3">

      <!-- ═══ OTP Verification (shown when email unverified) ═══ -->
      <div v-if="otpStep" class="card shadow-sm border-0">
        <div class="card-body text-center py-5">
          <div class="mb-3"><i class="fas fa-envelope-open-text fa-3x text-primary"></i></div>
          <h4 class="fw-bold mb-2">Email Not Verified</h4>
          <p class="text-muted mb-4">Enter the 6-digit code sent to <strong>{{ otpEmail }}</strong></p>
          <form @submit.prevent="verifyOtp" class="mx-auto" style="max-width:360px">
            <div class="mb-3">
              <input type="text" class="form-control form-control-lg text-center fw-bold" v-model="otpCode"
                maxlength="6" placeholder="Enter code" style="letter-spacing:8px;font-size:1.5rem" autofocus required>
            </div>
            <div class="d-grid gap-2">
              <button type="submit" class="btn btn-primary btn-lg" :disabled="verifyLoading || otpCode.length < 6">
                <span v-if="verifyLoading" class="spinner-border spinner-border-sm me-2"></span>
                Verify Email
              </button>
              <button type="button" class="btn btn-outline-secondary btn-sm" @click="resendOtp" :disabled="resendCooldown > 0">
                <i class="fas fa-redo me-1"></i>
                {{ resendCooldown > 0 ? `Resend in ${resendCooldown}s` : 'Resend Code' }}
              </button>
              <button type="button" class="btn btn-link btn-sm text-muted" @click="otpStep = false">
                <i class="fas fa-arrow-left me-1"></i> Back to login
              </button>
            </div>
          </form>
        </div>
      </div>

      <!-- ═══ Login Form ═══ -->
      <div v-else class="card shadow-sm border-0">
        <div class="card-header bg-white border-0 pt-4 pb-0 text-center">
          <h4 class="fw-bold mb-1"><i class="fas fa-sign-in-alt me-2 text-primary"></i>Welcome Back</h4>
          <p class="text-muted small">Sign in to your ParkEasy account</p>
        </div>
        <div class="card-body pt-2">
          <form @submit.prevent="login">
            <div class="mb-3">
              <label class="form-label fw-semibold">Email</label>
              <input type="email" class="form-control" v-model="form.email" placeholder="you@example.com" required>
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Password</label>
              <input type="password" class="form-control" v-model="form.password" placeholder="Your password" required>
            </div>
            <div class="mb-3 form-check">
              <input type="checkbox" class="form-check-input" v-model="form.remember" id="rememberCheck">
              <label class="form-check-label" for="rememberCheck">Remember me</label>
            </div>
            <div class="d-grid">
              <button type="submit" class="btn btn-primary btn-lg" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Sign In
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer bg-white border-0 text-center pb-4">
          <p class="mb-0 text-muted">Don't have an account? <router-link to="/register" class="fw-semibold">Register here</router-link></p>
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
      form: { email: '', password: '', remember: false },
      loading: false,
      // OTP verification
      otpStep: false,
      otpEmail: '',
      otpCode: '',
      verifyLoading: false,
      resendCooldown: 0,
      resendTimer: null,
    }
  },
  beforeUnmount() {
    if (this.resendTimer) clearInterval(this.resendTimer)
  },
  methods: {
    async login() {
      this.loading = true
      try {
        const response = await this.$http.post('/api/auth/login', this.form)
        this.$emit('user-updated', response.data.user)
        this.$emit('message', 'Login successful!', 'success')
        if (response.data.user.is_admin) this.$router.push('/admin/dashboard')
        else if (response.data.user.is_provider) this.$router.push('/provider/dashboard')
        else this.$router.push('/user/dashboard')
      } catch (error) {
        const data = error.response?.data
        if (data?.email_unverified) {
          this.otpEmail = this.form.email
          this.otpStep = true
          this.resendOtp()          // auto-send a fresh code
          this.$emit('message', 'Please verify your email first', 'warning')
        } else {
          this.$emit('message', data?.error || 'Login failed', 'danger')
        }
      } finally {
        this.loading = false
      }
    },
    async verifyOtp() {
      this.verifyLoading = true
      try {
        await this.$http.post('/api/auth/verify-otp', { email: this.otpEmail, otp: this.otpCode })
        this.$emit('message', 'Email verified! You can now log in.', 'success')
        this.otpStep = false
        this.otpCode = ''
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Verification failed', 'danger')
      } finally {
        this.verifyLoading = false
      }
    },
    async resendOtp() {
      try {
        await this.$http.post('/api/auth/send-otp', { email: this.otpEmail })
        this.$emit('message', 'Verification code sent to your email', 'success')
        this.startResendCooldown()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Could not send code', 'danger')
      }
    },
    startResendCooldown() {
      this.resendCooldown = 60
      if (this.resendTimer) clearInterval(this.resendTimer)
      this.resendTimer = setInterval(() => {
        this.resendCooldown--
        if (this.resendCooldown <= 0) clearInterval(this.resendTimer)
      }, 1000)
    }
  }
}
</script>