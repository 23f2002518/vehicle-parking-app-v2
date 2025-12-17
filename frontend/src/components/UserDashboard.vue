<template>
  <div>
    <!-- Header -->
    <div class="row mb-4">
      <div class="col-md-8">
        <h2><i class="fas fa-tachometer-alt me-2"></i>Welcome, {{ user?.name }}</h2>
      </div>
      <div class="col-md-4 text-end">
        <!-- Always show Reserve button now (removed v-if) -->
        <button class="btn btn-primary" @click="showReserveModal = true">
          <i class="fas fa-car me-2"></i>Reserve a Spot
        </button>
        
        <!-- Release button still shows if there's active reservation -->
        <button 
          v-if="activeReservation" 
          class="btn btn-danger ms-2" 
          @click="releaseSpot"
        >
          <i class="fas fa-parking me-2"></i>Release Spot
        </button>
      </div>
    </div>

    <!-- Active Reservation -->
    <div v-if="activeReservation" class="card border-primary mb-4">
      <div class="card-header bg-primary text-white">
        <h5 class="mb-0"><i class="fas fa-car me-2"></i>Active Reservation</h5>
      </div>
      <div class="card-body">
        <div class="row">
          <div class="col-md-8">
            <h4>{{ activeReservation.lot.prime_location_name }}</h4>
            <p><i class="fas fa-map-marker-alt me-2 text-danger"></i>{{ activeReservation.lot.address }}, {{ activeReservation.lot.pin_code }}</p>
            <p><i class="fas fa-car me-2 text-primary"></i>Vehicle: {{ activeReservation.reservation.vehicle_number }}</p>
            <p><i class="fas fa-parking me-2 text-success"></i>Spot #{{ activeReservation.spot.spot_number }}</p>
            <p><i class="fas fa-clock me-2 text-secondary"></i>Parked at: {{ formatDate(activeReservation.reservation.parking_timestamp) }}</p>
            <p><i class="fas fa-money-bill-wave me-2 text-success"></i>Rate: ₹{{ activeReservation.lot.price }}/hour</p>
          </div>

          <div class="col-md-4 text-center">
            <div class="parking-timer mb-3">
              <h6>Time Elapsed</h6>
              <div class="display-6 mb-2">{{ timeElapsed }}</div>
              <p class="text-muted">hh:mm:ss</p>
            </div>
            <div class="estimated-cost">
              <h6>Estimated Cost</h6>
              <h3 class="text-danger">₹{{ estimatedCost }}</h3>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- No Active Reservation -->
    <div v-else class="alert alert-info mb-4">
      <i class="fas fa-info-circle me-2"></i>
      You don't have any active reservations. Reserve a parking spot now!
    </div>

    <!-- Available Lots -->
    <div v-if="availableLots.length > 0 && !activeReservation" class="card shadow-sm mb-4">
      <div class="card-header bg-light">
        <h5 class="mb-0"><i class="fas fa-building me-2"></i>Available Parking Lots</h5>
      </div>
      <div class="card-body">
        <div class="row">
          <div v-for="lot in availableLots" :key="lot.id" class="col-md-6 mb-3">
            <div class="card h-100">
              <div class="card-body">
                <h5 class="card-title">{{ lot.prime_location_name }}</h5>
                <p class="text-muted">
                  <i class="fas fa-map-marker-alt me-2 text-danger"></i>{{ lot.address }}
                </p>
                <p class="text-muted">
                  <i class="fas fa-map-pin me-2 text-secondary"></i>PIN: {{ lot.pin_code }}
                </p>
                <p>
                  <span class="badge bg-success">{{ lot.available_spots }} spots available</span>
                </p>
                <p class="text-primary fw-bold">
                  <i class="fas fa-money-bill-wave me-2"></i>₹{{ lot.price }}/hour
                </p>
              </div>
              <div class="card-footer bg-white">
                <button class="btn btn-primary" @click="selectLot(lot)">
                  <i class="fas fa-car me-2"></i>Reserve Here
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Reservations -->
    <div v-if="recentReservations.length > 0" class="card shadow-sm">
      <div class="card-header bg-light d-flex justify-content-between align-items-center">
        <h5 class="mb-0"><i class="fas fa-history me-2"></i>Recent Reservations</h5>
        <router-link to="/user/history" class="btn btn-sm btn-primary">View All</router-link>
      </div>
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr>
              <th>Date</th>
              <th>Location</th>
              <th>Vehicle</th>
              <th>Duration</th>
              <th>Cost</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in recentReservations" :key="item.reservation.id">
              <td>{{ formatDate(item.reservation.parking_timestamp) }}</td>
              <td>{{ item.lot.prime_location_name }}</td>
              <td>{{ item.reservation.vehicle_number }}</td>
              <td>{{ calculateDuration(item.reservation) }}</td>
              <td>₹{{ item.reservation.parking_cost || 0 }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Reserve Modal -->
    <div class="modal fade" :class="{ show: showReserveModal }" :style="{ display: showReserveModal ? 'block' : 'none' }" v-if="showReserveModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reserve Parking Spot</h5>
            <button type="button" class="btn-close" @click="showReserveModal = false"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="reserveSpot">
              <div class="mb-3">
                <label class="form-label">Select Parking Lot</label>
                <select class="form-select" v-model="reserveForm.lot_id" required>
                  <option value="">Choose a parking lot</option>
                  <option v-for="lot in availableLots" :key="lot.id" :value="lot.id">
                    {{ lot.prime_location_name }} - ₹{{ lot.price }}/hr ({{ lot.available_spots }} spots)
                  </option>
                </select>
              </div>
              <div v-if="reserveForm.lot_id" class="mb-3">
                <label>Select Spot (optional - will auto-assign if not selected):</label>
                <select v-model="selectedSpotId" class="form-control">
                  <option value="">-- Choose a spot or auto-assign --</option>
                  <template v-if="selectedLot && selectedLot.spots">
                    <option 
                      v-for="spot in selectedLot.spots.filter(s => s.status === 'A')" 
                      :key="spot.id" 
                      :value="spot.id"
                    >
                      Spot #{{ spot.spot_number }}
                    </option>
                  </template>
                  <option v-else disabled>Loading spots...</option>
                </select>
                <small class="text-muted">Debug: {{ selectedLot ? 'Lot selected' : 'No lot' }} | Spots: {{ selectedLot?.spots?.length || 0 }}</small>
              </div>

              <div class="mb-3">
                <label class="form-label">Vehicle Number</label>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="reserveForm.vehicle_number" 
                  placeholder="Enter your vehicle number (e.g., MH01 AB1234)"
                  required
                >
              </div>
              <div class="d-grid">
                <button type="submit" class="btn btn-primary" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  Reserve Spot
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showReserveModal"></div>
  </div>
</template>

<script>
export default {
  name: 'UserDashboard',
  data() {
    return {
      user: null,
      activeReservation: null,
      availableLots: [],
      recentReservations: [],
      showReserveModal: false,
      reserveForm: { lot_id: '', vehicle_number: '' },
      selectedSpotId: null,  // ADDED for spot selection
      loading: false,
      timeElapsed: '00:00:00',
      estimatedCost: '0.00',
      timer: null
    }
  },
  computed: {
    selectedLot() {
      return this.availableLots.find(lot => lot.id === this.reserveForm.lot_id)
    }
  },
  async mounted() {
    await this.loadDashboard()
    if (this.activeReservation) this.startTimer()
  },
  beforeUnmount() {
    if (this.timer) clearInterval(this.timer)
  },
  methods: {
    async loadDashboard() {
      try {
        const [dashboardResponse, lotsResponse] = await Promise.all([
          this.$http.get('/api/user/dashboard'),
          this.$http.get('/api/parking-lots')
        ])
        
        this.activeReservation = dashboardResponse.data.active_reservation
        this.recentReservations = dashboardResponse.data.recent_reservations
        
        // Filter lots that have available spots
        this.availableLots = lotsResponse.data.filter(lot => lot.available_spots > 0)
        
        const userResponse = await this.$http.get('/api/auth/me')
        this.user = userResponse.data.user
      } catch {
        this.$emit('message', 'Error loading dashboard', 'danger')
      }
    },
    selectLot(lot) {
      this.reserveForm.lot_id = lot.id
      this.showReserveModal = true
    },
    async reserveSpot() {
      this.loading = true
      try {
        // MODIFIED: Include spot_id if selected
        const payload = {
          ...this.reserveForm,
          spot_id: this.selectedSpotId || null
        }
        await this.$http.post('/api/user/reserve', payload)
        this.$emit('message', 'Parking spot reserved successfully!', 'success')
        this.showReserveModal = false
        this.resetReserveForm()
        await this.loadDashboard()
        if (this.activeReservation) this.startTimer()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Error reserving spot', 'danger')
      } finally {
        this.loading = false
      }
    },
    async releaseSpot() {
      if (confirm('Are you sure you want to release this parking spot?')) {
        try {
          const response = await this.$http.post('/api/user/release')
          this.$emit('message', `Spot released! Cost: ₹${response.data.cost}`, 'success')
          await this.loadDashboard()
          if (this.timer) clearInterval(this.timer)
        } catch (error) {
          this.$emit('message', error.response?.data?.error || 'Error releasing spot', 'danger')
        }
      }
    },
    resetReserveForm() {
      this.reserveForm = { lot_id: '', vehicle_number: '' }
      this.selectedSpotId = null  // ADDED: Reset spot selection
    },
    startTimer() {
      if (this.timer) clearInterval(this.timer)

      this.timer = setInterval(() => {
        if (!this.activeReservation) return

        // Backend now returns IST timestamps directly
        const parkingTime = new Date(this.activeReservation.reservation.parking_timestamp)
        const now = new Date()
        const diff = now - parkingTime

        const hours = Math.floor(diff / 3600000)
        const minutes = Math.floor((diff % 3600000) / 60000)
        const seconds = Math.floor((diff % 60000) / 1000)

        this.timeElapsed = `${hours.toString().padStart(2, '0')}:${minutes
          .toString()
          .padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`

        const hoursDecimal = diff / 3600000
        this.estimatedCost = (hoursDecimal * this.activeReservation.lot.price).toFixed(2)
      }, 1000)
    },
    formatDate(dateString) {
      if (!dateString) return ''
      return new Date(dateString).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })
    },
    calculateDuration(res) {
      if (!res.leaving_timestamp || !res.parking_timestamp) return '-'
      const start = new Date(res.parking_timestamp)
      const end = new Date(res.leaving_timestamp)
      const diff = (end - start) / 60000
      return diff < 60
        ? `${Math.floor(diff)} mins`
        : `${Math.floor(diff / 60)} hrs ${Math.floor(diff % 60)} mins`
    }
  }
}
</script>
