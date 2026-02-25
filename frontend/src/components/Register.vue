<template>
  <div class="row">
    <div class="col-md-8 offset-md-2">

      <!-- ═══ OTP Verification Step ═══ -->
      <div v-if="otpStep" class="card shadow-sm border-0">
        <div class="card-body text-center py-5">
          <div class="mb-3">
            <i class="fas fa-envelope-open-text fa-3x text-primary"></i>
          </div>
          <h4 class="fw-bold mb-2">Verify Your Email</h4>
          <p class="text-muted mb-4">
            We sent a 6-digit code to <strong>{{ otpEmail }}</strong>
          </p>
          <form @submit.prevent="verifyOtp" class="mx-auto" style="max-width:360px">
            <div class="mb-3">
              <input
                type="text"
                class="form-control form-control-lg text-center fw-bold"
                v-model="otpCode"
                maxlength="6"
                placeholder="Enter 6-digit code"
                style="letter-spacing:8px;font-size:1.5rem"
                autofocus
                required
              >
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
            </div>
          </form>
        </div>
      </div>

      <!-- ═══ Registration Form ═══ -->
      <div v-else class="card shadow-sm border-0">
        <div class="card-header bg-white border-0 pt-4 pb-0 text-center">
          <h4 class="fw-bold mb-1"><i class="fas fa-user-plus me-2 text-primary"></i>Create Account</h4>
          <p class="text-muted small">Join ParkEasy to find or list parking spots</p>
        </div>
        <div class="card-body pt-2">
          <!-- Role Selector -->
          <div class="mb-4 text-center">
            <div class="btn-group" role="group">
              <button type="button" class="btn" :class="form.role === 'user' ? 'btn-primary' : 'btn-outline-primary'" @click="form.role = 'user'">
                <i class="fas fa-user me-1"></i> I need parking
              </button>
              <button type="button" class="btn" :class="form.role === 'provider' ? 'btn-success' : 'btn-outline-success'" @click="form.role = 'provider'">
                <i class="fas fa-store me-1"></i> I have spots to list
              </button>
            </div>
          </div>

          <form @submit.prevent="register">
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label fw-semibold">Full Name</label>
                <input type="text" class="form-control" v-model="form.name" placeholder="John Doe" required>
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label fw-semibold">Email</label>
                <input type="email" class="form-control" v-model="form.email" placeholder="you@example.com" required>
              </div>
            </div>

            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label fw-semibold">Password</label>
                <input type="password" class="form-control" v-model="form.password" placeholder="Create a password" required>
                <small class="text-muted">Min 8 chars, upper + lower + digit + special</small>
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label fw-semibold">Confirm Password</label>
                <input type="password" class="form-control" v-model="form.confirmPassword" placeholder="Confirm password" required>
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label fw-semibold">Address</label>
              <input type="text" class="form-control" v-model="form.address" placeholder="Your address" required>
            </div>

            <div class="mb-3">
              <label class="form-label fw-semibold">PIN Code</label>
              <input type="text" class="form-control" v-model="form.pin_code" placeholder="e.g. 560001" required>
            </div>

            <!-- Provider Fields -->
            <div v-if="form.role === 'provider'" class="border rounded p-3 mb-3" style="background:#f8faf8">
              <h6 class="text-success mb-3"><i class="fas fa-store me-1"></i> Provider Details</h6>
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Business Name</label>
                  <input type="text" class="form-control" v-model="form.business_name" placeholder="e.g. Sharma Parking" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Business Type</label>
                  <select class="form-select" v-model="form.business_type" required>
                    <option value="commercial">Commercial Parking</option>
                    <option value="residential">Residential / Home Spot</option>
                  </select>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">Contact Phone</label>
                <input type="tel" class="form-control" v-model="form.contact_phone" placeholder="+91 98765 43210" required>
              </div>
              <p class="text-muted small mb-0">
                <i class="fas fa-info-circle me-1"></i>
                Provider accounts require admin verification before you can list spots.
              </p>
            </div>

            <div class="d-grid">
              <button type="submit" class="btn btn-lg" :class="form.role === 'provider' ? 'btn-success' : 'btn-primary'" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                {{ form.role === 'provider' ? 'Register as Provider' : 'Create Account' }}
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer bg-white border-0 text-center pb-4">
          <p class="mb-0 text-muted">Already have an account? <router-link to="/login" class="fw-semibold">Login here</router-link></p>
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
        name: '', email: '', password: '', confirmPassword: '',
        address: '', pin_code: '', role: 'user',
        business_name: '', business_type: 'commercial', contact_phone: '',
      },
      loading: false,
      // OTP step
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
    async register() {
      if (this.form.password !== this.form.confirmPassword) {
        this.$emit('message', 'Passwords do not match', 'danger')
        return
      }
      this.loading = true
      try {
        const response = await this.$http.post('/api/auth/register', this.form)
        if (response.data.require_otp) {
          this.otpEmail = response.data.email
          this.otpStep = true
          this.startResendCooldown()
          this.$emit('message', 'Check your email for the verification code!', 'success')
        } else {
          this.$emit('message', response.data.message || 'Registration successful!', 'success')
          this.$router.push('/login')
        }
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Registration failed', 'danger')
      } finally {
        this.loading = false
      }
    },
    async verifyOtp() {
      this.verifyLoading = true
      try {
        await this.$http.post('/api/auth/verify-otp', {
          email: this.otpEmail,
          otp: this.otpCode,
        })
        this.$emit('message', 'Email verified! You can now log in.', 'success')
        this.$router.push('/login')
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Verification failed', 'danger')
      } finally {
        this.verifyLoading = false
      }
    },
    async resendOtp() {
      try {
        await this.$http.post('/api/auth/send-otp', { email: this.otpEmail })
        this.$emit('message', 'New code sent to your email', 'success')
        this.startResendCooldown()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Could not resend code', 'danger')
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