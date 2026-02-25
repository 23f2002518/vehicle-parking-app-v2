<template>
  <div class="admin-dashboard">
    <!-- Header -->
    <div class="row mb-4 align-items-center">
      <div class="col-md-8">
        <h2 class="fw-bold"><i class="fas fa-tachometer-alt me-2 text-primary"></i>Admin Dashboard</h2>
        <p class="text-muted mb-0">Manage parking lots, providers, and users from one place.</p>
      </div>
      <div class="col-md-4 text-end">
        <button class="btn btn-primary btn-lg shadow-sm" @click="showCreateLotModal = true">
          <i class="fas fa-plus me-2"></i>Add Parking Lot
        </button>
      </div>
    </div>

    <!-- Stat Cards Row 1 -->
    <div class="row mb-4 g-3">
      <div class="col-6 col-lg-3" v-for="card in topStatCards" :key="card.label">
        <div class="stat-card" :style="{ background: card.gradient }">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <p class="stat-label mb-1">{{ card.label }}</p>
              <h2 class="stat-value mb-0">{{ card.value }}</h2>
            </div>
            <div class="stat-icon">
              <i :class="`fas ${card.icon}`"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Stat Cards Row 2 — Provider-specific -->
    <div class="row mb-4 g-3">
      <div class="col-6 col-lg-4">
        <div class="stat-card" style="background:#334155">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <p class="stat-label mb-1">Total Providers</p>
              <h2 class="stat-value mb-0">{{ stats.total_providers || 0 }}</h2>
            </div>
            <div class="stat-icon"><i class="fas fa-store"></i></div>
          </div>
        </div>
      </div>
      <div class="col-6 col-lg-4">
        <div class="stat-card" :style="{ background: stats.pending_providers > 0 ? '#dc3545' : '#64748b' }">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <p class="stat-label mb-1">Pending Verification</p>
              <h2 class="stat-value mb-0">{{ stats.pending_providers || 0 }}</h2>
            </div>
            <div class="stat-icon">
              <i class="fas fa-user-clock"></i>
              <span v-if="stats.pending_providers > 0" class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger pulse-badge">!</span>
            </div>
          </div>
        </div>
      </div>
      <div class="col-12 col-lg-4">
        <div class="stat-card" style="background:#059669">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <p class="stat-label mb-1">Registered Users</p>
              <h2 class="stat-value mb-0">{{ stats.total_users }}</h2>
            </div>
            <div class="stat-icon"><i class="fas fa-users"></i></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Charts -->
    <div class="row mb-4 g-3">
      <div class="col-md-6">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0 pt-3">
            <h5 class="mb-0 fw-bold"><i class="fas fa-chart-bar text-primary me-2"></i>Parking Overview</h5>
          </div>
          <div class="card-body">
            <canvas ref="lotChart" height="280"></canvas>
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0 pt-3">
            <h5 class="mb-0 fw-bold"><i class="fas fa-chart-pie text-success me-2"></i>Occupancy Status</h5>
          </div>
          <div class="card-body">
            <canvas ref="occupancyChart" height="280"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- ═══════ PROVIDER VERIFICATION SECTION ═══════ -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0 pt-3 pb-0">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <h5 class="mb-0 fw-bold">
                <i class="fas fa-user-shield text-warning me-2"></i>Provider Verification
                <span v-if="pendingProviders.length" class="badge bg-danger ms-2 pulse-badge">{{ pendingProviders.length }} pending</span>
              </h5>
              <div class="btn-group btn-group-sm" role="group">
                <button :class="['btn', providerTab === 'pending' ? 'btn-warning' : 'btn-outline-secondary']" @click="providerTab = 'pending'">
                  <i class="fas fa-clock me-1"></i>Pending
                </button>
                <button :class="['btn', providerTab === 'verified' ? 'btn-success' : 'btn-outline-secondary']" @click="providerTab = 'verified'">
                  <i class="fas fa-check-circle me-1"></i>Verified
                </button>
                <button :class="['btn', providerTab === 'all' ? 'btn-primary' : 'btn-outline-secondary']" @click="providerTab = 'all'">
                  <i class="fas fa-list me-1"></i>All
                </button>
              </div>
            </div>
          </div>
          <div class="card-body">
            <div v-if="loadingProviders" class="text-center py-5">
              <div class="spinner-border text-primary" role="status"></div>
              <p class="text-muted mt-2">Loading providers...</p>
            </div>

            <div v-else-if="filteredProviders.length === 0" class="text-center py-5">
              <i class="fas fa-store-slash fa-4x text-muted opacity-25 mb-3"></i>
              <p class="text-muted h6">No {{ providerTab === 'all' ? '' : providerTab }} providers found</p>
            </div>

            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead>
                  <tr class="text-uppercase small text-muted">
                    <th>Provider</th>
                    <th>Business</th>
                    <th>Contact</th>
                    <th>Registered</th>
                    <th>Status</th>
                    <th class="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="p in filteredProviders" :key="p.id" class="provider-row">
                    <td>
                      <div class="d-flex align-items-center">
                        <div class="avatar-circle me-2" :class="p.is_verified ? 'bg-success' : 'bg-warning'">
                          {{ p.name?.charAt(0)?.toUpperCase() || '?' }}
                        </div>
                        <div>
                          <div class="fw-bold">{{ p.name }}</div>
                          <small class="text-muted">{{ p.email }}</small>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span class="fw-semibold">{{ p.business_name || '—' }}</span><br>
                      <small class="text-muted">{{ p.business_type || '—' }}</small>
                    </td>
                    <td>
                      <span v-if="p.contact_phone"><i class="fas fa-phone-alt text-muted me-1"></i>{{ p.contact_phone }}</span>
                      <span v-else class="text-muted">—</span>
                    </td>
                    <td>
                      <small>{{ formatDate(p.created_at) }}</small>
                    </td>
                    <td>
                      <span v-if="p.is_verified" class="badge bg-success-subtle text-success border border-success">
                        <i class="fas fa-check-circle me-1"></i>Verified
                      </span>
                      <span v-else class="badge bg-warning-subtle text-warning border border-warning">
                        <i class="fas fa-hourglass-half me-1"></i>Pending
                      </span>
                    </td>
                    <td class="text-center">
                      <div class="btn-group btn-group-sm">
                        <button v-if="!p.is_verified" class="btn btn-success" @click="verifyProvider(p.id)" :disabled="verifyingId === p.id" title="Approve">
                          <i class="fas fa-check me-1"></i>Verify
                        </button>
                        <button v-if="p.is_verified" class="btn btn-outline-danger" @click="rejectProvider(p.id)" :disabled="verifyingId === p.id" title="Revoke">
                          <i class="fas fa-ban me-1"></i>Revoke
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Reservations -->
    <div class="row mb-4">
      <div class="col-md-12">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0 pt-3">
            <h5 class="mb-0 fw-bold"><i class="fas fa-history text-info me-2"></i>Recent Reservations</h5>
          </div>
          <div class="card-body p-0">
            <div v-if="recentReservations.length === 0" class="text-center py-5">
              <i class="fas fa-inbox fa-4x text-muted opacity-25 mb-3"></i>
              <p class="text-muted h6">No reservations yet</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead>
                  <tr class="text-uppercase small text-muted">
                    <th>User</th>
                    <th>Vehicle</th>
                    <th>Parking Lot</th>
                    <th>Spot #</th>
                    <th>Check-in</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in recentReservations" :key="item.reservation.id">
                    <td>
                      <div class="d-flex align-items-center">
                        <div class="avatar-circle bg-primary me-2">{{ item.user.name?.charAt(0)?.toUpperCase() }}</div>
                        <div>
                          <div class="fw-bold">{{ item.user.name }}</div>
                          <small class="text-muted">{{ item.user.email }}</small>
                        </div>
                      </div>
                    </td>
                    <td><span class="badge bg-dark">{{ item.reservation.vehicle_number }}</span></td>
                    <td>{{ item.lot.prime_location_name }}</td>
                    <td><span class="badge bg-light text-dark border">#{{ item.spot.spot_number }}</span></td>
                    <td><small>{{ formatDate(item.reservation.parking_timestamp) }}</small></td>
                    <td>
                      <span :class="`badge ${item.reservation.is_active ? 'bg-success' : 'bg-secondary'}`">
                        <i :class="`fas ${item.reservation.is_active ? 'fa-circle' : 'fa-check-circle'} me-1`"></i>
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
    </div>

    <!-- Registered Users Section -->
    <div class="row mb-4">
      <div class="col-md-12">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0 pt-3 d-flex justify-content-between align-items-center">
            <h5 class="mb-0 fw-bold"><i class="fas fa-users text-primary me-2"></i>Registered Users</h5>
            <span class="badge bg-primary-subtle text-primary border border-primary">{{ allUsers.length }} Total</span>
          </div>
          <div class="card-body p-0">
            <div v-if="loadingUsers" class="text-center py-5">
              <div class="spinner-border text-primary" role="status"></div>
            </div>
            <div v-else-if="allUsers.length === 0" class="text-center text-muted py-5">
              <i class="fas fa-users fa-4x mb-3 opacity-25"></i>
              <p class="h6">No registered users yet</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead>
                  <tr class="text-uppercase small text-muted">
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Registered</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="user in allUsers" :key="user.id">
                    <td>
                      <div class="d-flex align-items-center">
                        <div class="avatar-circle me-2" :class="user.role === 'provider' ? 'bg-warning' : 'bg-info'">
                          {{ user.name?.charAt(0)?.toUpperCase() }}
                        </div>
                        <span class="fw-bold">{{ user.name }}</span>
                      </div>
                    </td>
                    <td><small>{{ user.email }}</small></td>
                    <td>
                      <span :class="`badge ${user.role === 'provider' ? 'bg-warning-subtle text-warning border border-warning' : 'bg-info-subtle text-info border border-info'}`">
                        {{ user.role === 'provider' ? 'Provider' : 'User' }}
                      </span>
                    </td>
                    <td><small>{{ formatDate(user.created_at) }}</small></td>
                    <td>
                      <span class="badge bg-success-subtle text-success border border-success">
                        <i class="fas fa-check-circle me-1"></i>Active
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
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-lg">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title"><i class="fas fa-plus-circle me-2"></i>Add New Parking Lot</h5>
            <button type="button" class="btn-close btn-close-white" @click="showCreateLotModal = false"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="createParkingLot">
              <div class="mb-3">
                <label class="form-label fw-semibold">Location Name</label>
                <input type="text" class="form-control" v-model="newLot.prime_location_name" required placeholder="e.g. Central Business District">
              </div>
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Price / Hour (₹)</label>
                  <input type="number" class="form-control" v-model="newLot.price" step="0.01" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Number of Spots</label>
                  <input type="number" class="form-control" v-model="newLot.number_of_spots" min="1" required>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">Address</label>
                <input type="text" class="form-control" v-model="newLot.address" required>
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">PIN Code</label>
                <input type="text" class="form-control" v-model="newLot.pin_code" required>
              </div>
              <div class="d-grid">
                <button type="submit" class="btn btn-primary btn-lg" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="fas fa-check me-2"></i>Create Parking Lot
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
        total_lots: 0, total_spots: 0, available_spots: 0, occupied_spots: 0,
        total_users: 0, total_providers: 0, pending_providers: 0
      },
      recentReservations: [],
      allUsers: [],
      loadingUsers: false,
      // Provider verification
      allProviders: [],
      loadingProviders: false,
      providerTab: 'pending',
      verifyingId: null,
      // Lot creation
      showCreateLotModal: false,
      newLot: { prime_location_name: '', price: '', address: '', pin_code: '', number_of_spots: '' },
      loading: false,
      lotChart: null,
      occupancyChart: null
    }
  },
  computed: {
    topStatCards() {
      return [
        { label: 'Parking Lots', value: this.stats.total_lots, icon: 'fa-building', gradient: '#1e293b' },
        { label: 'Total Spots', value: this.stats.total_spots, icon: 'fa-th-large', gradient: '#475569' },
        { label: 'Available', value: this.stats.available_spots, icon: 'fa-check-circle', gradient: '#059669' },
        { label: 'Occupied', value: this.stats.occupied_spots, icon: 'fa-car', gradient: '#d97706' },
      ]
    },
    pendingProviders() {
      return this.allProviders.filter(p => !p.is_verified)
    },
    filteredProviders() {
      if (this.providerTab === 'pending') return this.allProviders.filter(p => !p.is_verified)
      if (this.providerTab === 'verified') return this.allProviders.filter(p => p.is_verified)
      return this.allProviders
    }
  },
  async mounted() {
    await Promise.all([this.loadDashboard(), this.loadAllUsers(), this.loadProviders()])
    this.$nextTick(() => this.createCharts())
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
    async loadProviders() {
      this.loadingProviders = true
      try {
        const response = await this.$http.get('/api/admin/providers')
        this.allProviders = response.data
      } catch (error) {
        this.$emit('message', 'Error loading providers', 'danger')
      } finally {
        this.loadingProviders = false
      }
    },
    async verifyProvider(id) {
      this.verifyingId = id
      try {
        await this.$http.post(`/api/admin/providers/${id}/verify`)
        this.$emit('message', 'Provider verified successfully!', 'success')
        await this.loadProviders()
        await this.loadDashboard()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Error verifying provider', 'danger')
      } finally {
        this.verifyingId = null
      }
    },
    async rejectProvider(id) {
      if (!confirm('Revoke verification for this provider?')) return
      this.verifyingId = id
      try {
        await this.$http.post(`/api/admin/providers/${id}/reject`)
        this.$emit('message', 'Provider verification revoked', 'warning')
        await this.loadProviders()
        await this.loadDashboard()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Error rejecting provider', 'danger')
      } finally {
        this.verifyingId = null
      }
    },
    createCharts() {
      this.createLotChart()
      this.createOccupancyChart()
    },
    createLotChart() {
      if (!this.$refs.lotChart) return
      const ctx = this.$refs.lotChart.getContext('2d')
      this.lotChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['Lots', 'Users', 'Providers', 'Pending'],
          datasets: [{
            label: 'Count',
            data: [this.stats.total_lots, this.stats.total_users, this.stats.total_providers || 0, this.stats.pending_providers || 0],
            backgroundColor: [
              'rgba(102, 126, 234, 0.7)',
              'rgba(67, 233, 123, 0.7)',
              'rgba(240, 147, 251, 0.7)',
              'rgba(250, 112, 154, 0.7)'
            ],
            borderColor: [
              'rgba(102, 126, 234, 1)',
              'rgba(67, 233, 123, 1)',
              'rgba(240, 147, 251, 1)',
              'rgba(250, 112, 154, 1)'
            ],
            borderWidth: 2,
            borderRadius: 8
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
        }
      })
    },
    createOccupancyChart() {
      if (!this.$refs.occupancyChart) return
      const ctx = this.$refs.occupancyChart.getContext('2d')
      this.occupancyChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['Available', 'Occupied'],
          datasets: [{
            data: [this.stats.available_spots, this.stats.occupied_spots],
            backgroundColor: ['rgba(67, 233, 123, 0.8)', 'rgba(250, 112, 154, 0.8)'],
            borderColor: ['#fff', '#fff'],
            borderWidth: 3,
            hoverOffset: 10
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '65%',
          plugins: {
            legend: { position: 'bottom', labels: { padding: 20, usePointStyle: true, pointStyle: 'circle' } }
          }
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
      this.newLot = { prime_location_name: '', price: '', address: '', pin_code: '', number_of_spots: '' }
    },
    formatDate(dateString) {
      if (!dateString) return ''
      return new Date(dateString).toLocaleString('en-IN', {
        timeZone: 'Asia/Kolkata', year: 'numeric', month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit'
      })
    }
  }
}
</script>

<style scoped>
.admin-dashboard { animation: fadeInUp .4s ease; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

.stat-card {
  border-radius: 1rem;
  padding: 1.25rem 1.5rem;
  color: #fff;
  position: relative;
  overflow: hidden;
  transition: transform .25s, box-shadow .25s;
}
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 24px rgba(0,0,0,.15); }
.stat-label { font-size: .85rem; opacity: .85; font-weight: 500; }
.stat-value { font-size: 1.75rem; font-weight: 700; }
.stat-icon { font-size: 2.2rem; opacity: .35; position: relative; }

.avatar-circle {
  width: 36px; height: 36px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: .85rem; flex-shrink: 0;
}

.pulse-badge { animation: pulse 1.5s infinite; }
@keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.3); } }

.provider-row { transition: background .2s; }
.provider-row:hover { background: #f8f9ff !important; }

.table thead tr { border-bottom: 2px solid #e9ecef; }
.table td, .table th { padding: .75rem 1rem; }
</style>