<template>
  <div>
    <div class="row mb-4">
      <div class="col-md-8">
        <h2><i class="fas fa-tachometer-alt me-2"></i>Admin Dashboard</h2>
      </div>
      <div class="col-md-4 text-end">
        <button class="btn btn-primary" @click="showCreateLotModal = true">
          <i class="fas fa-plus me-2"></i>Add New Parking Lot
        </button>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-3">
        <div class="card text-white bg-primary">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h6 class="card-title">Total Parking Lots</h6>
                <h2 class="mb-0">{{ stats.total_lots }}</h2>
              </div>
              <i class="fas fa-building fa-3x opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-success">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h6 class="card-title">Available Spots</h6>
                <h2 class="mb-0">{{ stats.available_spots }}</h2>
              </div>
              <i class="fas fa-parking fa-3x opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-danger">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h6 class="card-title">Occupied Spots</h6>
                <h2 class="mb-0">{{ stats.occupied_spots }}</h2>
              </div>
              <i class="fas fa-car fa-3x opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-white bg-info">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h6 class="card-title">Registered Users</h6>
                <h2 class="mb-0">{{ stats.total_users }}</h2>
              </div>
              <i class="fas fa-users fa-3x opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-6">
        <div class="card shadow-sm">
          <div class="card-header bg-light">
            <h5 class="mb-0">Parking Lot Distribution</h5>
          </div>
          <div class="card-body">
            <canvas ref="lotChart" height="300"></canvas>
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card shadow-sm">
          <div class="card-header bg-light">
            <h5 class="mb-0">Occupancy Status</h5>
          </div>
          <div class="card-body">
            <canvas ref="occupancyChart" height="300"></canvas>
          </div>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-md-12">
        <div class="card shadow-sm">
          <div class="card-header bg-light d-flex justify-content-between align-items-center">
            <h5 class="mb-0">Recent Reservations</h5>
          </div>
          <div class="table-responsive">
            <table class="table table-hover align-middle">
              <thead class="table-light">
                <tr>
                  <th>User</th>
                  <th>Vehicle</th>
                  <th>Parking Lot</th>
                  <th>Spot #</th>
                  <th>Check-in Time</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in recentReservations" :key="item.reservation.id">
                  <td>
                    <div class="d-flex align-items-center">
                      <div class="bg-light rounded-circle p-2 me-2">
                        <i class="fas fa-user text-primary"></i>
                      </div>
                      <div>
                        <div class="fw-bold">{{ item.user.name }}</div>
                        <small class="text-muted">{{ item.user.email }}</small>
                      </div>
                    </div>
                  </td>
                  <td>{{ item.reservation.vehicle_number }}</td>
                  <td>{{ item.lot.prime_location_name }}</td>
                  <td>{{ item.spot.spot_number }}</td>
                  <td>{{ formatDate(item.reservation.parking_timestamp) }}</td>
                  <td>
                    <span :class="`badge ${item.reservation.is_active ? 'bg-success' : 'bg-secondary'}`">
                      {{ item.reservation.is_active ? 'Active' : 'Completed' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- Registered Users Section -->
    <div class="row mt-4">
      <div class="col-md-12">
        <div class="card shadow-sm">
          <div class="card-header bg-light d-flex justify-content-between align-items-center">
            <h5 class="mb-0"><i class="fas fa-users me-2"></i>Registered Users</h5>
            <span class="badge bg-info">{{ allUsers.length }} Total</span>
          </div>
          <div class="card-body">
            <div v-if="loadingUsers" class="text-center py-4">
              <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
              </div>
            </div>
            <div v-else-if="allUsers.length === 0" class="text-center text-muted py-4">
              <i class="fas fa-users fa-3x mb-3 opacity-25"></i>
              <p>No registered users yet</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle">
                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Registration Date</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="user in allUsers" :key="user.id">
                    <td>
                      <div class="d-flex align-items-center">
                        <div class="bg-primary bg-opacity-10 rounded-circle p-2 me-2">
                          <i class="fas fa-user text-primary"></i>
                        </div>
                        <span class="fw-bold">{{ user.name }}</span>
                      </div>
                    </td>
                    <td>
                      <i class="fas fa-envelope text-muted me-2"></i>
                      {{ user.email }}
                    </td>
                    <td>
                      <i class="fas fa-calendar text-muted me-2"></i>
                      {{ formatDate(user.created_at) }}
                    </td>
                    <td>
                      <span class="badge bg-success">
                        <i class="fas fa-check-circle me-1"></i>
                        Active
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Create Parking Lot Modal -->
    <div class="modal fade" :class="{ show: showCreateLotModal }" :style="{ display: showCreateLotModal ? 'block' : 'none' }" v-if="showCreateLotModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Add New Parking Lot</h5>
            <button type="button" class="btn-close" @click="showCreateLotModal = false"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="createParkingLot">
              <div class="mb-3">
                <label class="form-label">Location Name</label>
                <input type="text" class="form-control" v-model="newLot.prime_location_name" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Price per Hour (₹)</label>
                <input type="number" class="form-control" v-model="newLot.price" step="0.01" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Address</label>
                <input type="text" class="form-control" v-model="newLot.address" required>
              </div>
              <div class="mb-3">
                <label class="form-label">PIN Code</label>
                <input type="text" class="form-control" v-model="newLot.pin_code" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Number of Spots</label>
                <input type="number" class="form-control" v-model="newLot.number_of_spots" min="1" required>
              </div>
              <div class="d-grid">
                <button type="submit" class="btn btn-primary" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  Create Parking Lot
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showCreateLotModal"></div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

export default {
  name: 'AdminDashboard',
  data() {
    return {
      stats: {
        total_lots: 0,
        total_spots: 0,
        available_spots: 0,
        occupied_spots: 0,
        total_users: 0
      },
      recentReservations: [],
      allUsers: [],
      loadingUsers: false,
      showCreateLotModal: false,
      newLot: {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      },
      loading: false,
      lotChart: null,
      occupancyChart: null
    }
  },
  async mounted() {
    await this.loadDashboard()
    await this.loadAllUsers()
    this.createCharts()
  },
  beforeUnmount() {
    if (this.lotChart) this.lotChart.destroy()
    if (this.occupancyChart) this.occupancyChart.destroy()
  },
  methods: {
    async loadDashboard() {
      try {
        const response = await this.$http.get('/api/admin/dashboard')
        this.stats = response.data.stats
        this.recentReservations = response.data.recent_reservations
        // Re-render charts if data updates
        if (this.lotChart) {
          this.lotChart.destroy()
          this.occupancyChart.destroy()
          this.createCharts()
        }
      } catch (error) {
        this.$emit('message', 'Error loading dashboard', 'danger')
      }
    },
    async loadAllUsers() {
      this.loadingUsers = true
      try {
        const response = await this.$http.get('/api/admin/users')
        this.allUsers = response.data
      } catch (error) {
        this.$emit('message', 'Error loading users', 'danger')
      } finally {
        this.loadingUsers = false
      }
    },
    createCharts() {
      this.createLotChart()
      this.createOccupancyChart()
    },
    createLotChart() {
      const ctx = this.$refs.lotChart.getContext('2d')
      this.lotChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['Total Lots', 'Total Users'],
          datasets: [{
            label: 'Count',
            data: [this.stats.total_lots, this.stats.total_users],
            backgroundColor: ['rgba(54, 162, 235, 0.5)', 'rgba(75, 192, 192, 0.5)'],
            borderColor: ['rgba(54, 162, 235, 1)', 'rgba(75, 192, 192, 1)'],
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: { beginAtZero: true }
          }
        }
      })
    },
    createOccupancyChart() {
      const ctx = this.$refs.occupancyChart.getContext('2d')
      this.occupancyChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['Available Spots', 'Occupied Spots'],
          datasets: [{
            data: [this.stats.available_spots, this.stats.occupied_spots],
            backgroundColor: ['rgba(40, 167, 69, 0.7)', 'rgba(220, 53, 69, 0.7)'],
            borderColor: ['rgba(40, 167, 69, 1)', 'rgba(220, 53, 69, 1)'],
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    },
    async createParkingLot() {
      this.loading = true
      try {
        await this.$http.post('/api/admin/parking-lots', this.newLot)
        this.$emit('message', 'Parking lot created successfully!', 'success')
        this.showCreateLotModal = false
        this.resetForm()
        await this.loadDashboard()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Error creating parking lot', 'danger')
      } finally {
        this.loading = false
      }
    },
    resetForm() {
      this.newLot = {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      }
    },
    formatDate(dateString) {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('en-IN', { 
        timeZone: 'Asia/Kolkata',
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
  }
}
</script>