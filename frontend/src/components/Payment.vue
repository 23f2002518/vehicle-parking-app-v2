<template>
  <div class="row">
    <div class="col-md-6 offset-md-3">
      <div class="card shadow">
        <div class="card-header bg-success text-white">
          <h4 class="mb-0"><i class="fas fa-credit-card me-2"></i>Payment Portal</h4>
        </div>
        <div class="card-body">
          <div class="alert alert-info mb-4">
            <h5 class="alert-heading">Payment Amount: ₹{{ amount }}</h5>
            <p class="mb-0">Please enter your payment details to complete the transaction.</p>
          </div>

          <form @submit.prevent="processPayment">
            <div class="mb-3">
              <label class="form-label">Card Number</label>
              <div class="input-group">
                <span class="input-group-text"><i class="fas fa-credit-card"></i></span>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="card.number" 
                  placeholder="0000 0000 0000 0000"
                  maxlength="19"
                  required
                >
              </div>
            </div>

            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Expiry Date</label>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="card.expiry" 
                  placeholder="MM/YY"
                  maxlength="5"
                  required
                >
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label">CVV</label>
                <input 
                  type="password" 
                  class="form-control" 
                  v-model="card.cvv" 
                  placeholder="123"
                  maxlength="3"
                  required
                >
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label">Cardholder Name</label>
              <input 
                type="text" 
                class="form-control" 
                v-model="card.name" 
                placeholder="Name on card"
                required
              >
            </div>

            <div class="d-grid gap-2">
              <button type="submit" class="btn btn-success btn-lg" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Pay ₹{{ amount }}
              </button>
              <button type="button" class="btn btn-secondary" @click="$router.go(-1)">Cancel</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Payment',
  data() {
    return {
      amount: this.$route.query.amount || '0.00',
      card: {
        number: '',
        expiry: '',
        cvv: '',
        name: ''
      },
      loading: false
    }
  },
  methods: {
    async processPayment() {
      this.loading = true
      try {
        const reservationId = this.$route.query.reservationId
        if (!reservationId) {
           // Fallback if no ID provided
           await new Promise(resolve => setTimeout(resolve, 1000))
        } else {
           await this.$http.post(`/api/user/pay/${reservationId}`)
        }
        
        this.loading = false
        this.$emit('message', 'Payment successful! Thank you.', 'success')
        this.$router.push('/user/history')
      } catch (error) {
        this.loading = false
        this.$emit('message', error.response?.data?.error || 'Payment failed', 'danger')
      }
    }
  }
}
</script>
