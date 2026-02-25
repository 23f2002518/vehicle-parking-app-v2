<template>
  <div class="provider-dashboard">
    <!-- Header -->
    <div class="row mb-4 align-items-center">
      <div class="col-md-8">
        <h2 class="fw-bold"><i class="fas fa-store me-2 text-primary"></i>Provider Dashboard</h2>
        <p class="text-muted mb-0" v-if="profile">
          <span class="badge bg-primary-subtle text-primary border border-primary me-2">{{ profile.business_type || 'Provider' }}</span>
          {{ profile.business_name }}
        </p>
      </div>
      <div class="col-md-4 text-end" v-if="profile && profile.is_verified">
        <button class="btn btn-primary btn-lg shadow-sm" @click="showCreateModal = true">
          <i class="fas fa-plus me-2"></i>Add Parking Lot
        </button>
      </div>
    </div>

    <!-- Pending Verification Banner -->
    <div v-if="profile && !profile.is_verified" class="verification-banner mb-4">
      <div class="d-flex align-items-center">
        <div class="banner-icon me-3">
          <i class="fas fa-hourglass-half fa-2x"></i>
        </div>
        <div>
          <h5 class="mb-1 fw-bold">Account Pending Verification</h5>
          <p class="mb-0 opacity-75">An admin will review your provider account shortly. You'll be able to manage parking lots once approved.</p>
        </div>
      </div>
    </div>

    <!-- Stats Row -->
    <div class="row mb-4 g-3" v-if="stats">
      <div class="col-6 col-lg-2" v-for="s in statCards" :key="s.label">
        <div class="stat-card" :style="{ background: s.gradient }">
          <div class="stat-icon-bg"><i :class="`fas ${s.icon}`"></i></div>
          <h3 class="stat-value mb-0">{{ s.value }}</h3>
          <p class="stat-label mb-0">{{ s.label }}</p>
        </div>
      </div>
    </div>

    <!-- Earnings Chart + Summary -->
    <div class="row mb-4 g-3" v-if="earnings.monthly && earnings.monthly.length">
      <div class="col-md-8">
        <div class="card shadow-sm border-0 h-100">
          <div class="card-header bg-white border-0 pt-3">
            <h5 class="mb-0 fw-bold"><i class="fas fa-chart-area text-success me-2"></i>Revenue Trend</h5>
          </div>
          <div class="card-body">
            <canvas ref="earningsChart" height="260"></canvas>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="earnings-summary h-100">
          <div class="earnings-total-card">
            <p class="mb-1 opacity-75"><i class="fas fa-wallet me-1"></i>Total Earnings</p>
            <h2 class="fw-bold mb-0">&#8377;{{ earnings.total || 0 }}</h2>
          </div>
          <div class="earnings-months mt-3">
            <div v-for="m in earnings.monthly.slice(0, 5)" :key="m.month" class="month-row">
              <div class="d-flex justify-content-between align-items-center">
                <span class="fw-semibold small">{{ m.month }}</span>
                <div>
                  <span class="badge bg-light text-dark me-1">{{ m.bookings }} bookings</span>
                  <span class="badge bg-success">&#8377;{{ m.revenue }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State when no earnings -->
    <div v-else-if="stats && stats.total_revenue === 0" class="card border-0 shadow-sm mb-4">
      <div class="card-body text-center py-5">
        <div class="empty-icon mb-3">
          <i class="fas fa-chart-line fa-4x text-muted opacity-25"></i>
        </div>
        <h5 class="text-muted">No earnings yet</h5>
        <p class="text-muted small">Revenue will appear here once users start booking your parking spots.</p>
      </div>
    </div>

    <!-- My Parking Lots -->
    <div class="card shadow-sm border-0 mb-4">
      <div class="card-header bg-white border-0 pt-3 d-flex justify-content-between align-items-center">
        <h5 class="mb-0 fw-bold"><i class="fas fa-building text-primary me-2"></i>My Parking Lots</h5>
        <span class="badge bg-primary-subtle text-primary border border-primary">{{ lots.length }} lots</span>
      </div>
      <div class="card-body">
        <div v-if="lots.length === 0" class="text-center py-5">
          <div class="mb-3"><i class="fas fa-parking fa-4x text-muted opacity-25"></i></div>
          <h5 class="text-muted">No parking lots yet</h5>
          <p class="text-muted small mb-3">Create your first parking lot to start earning.</p>
          <button v-if="profile && profile.is_verified" class="btn btn-primary" @click="showCreateModal = true">
            <i class="fas fa-plus me-1"></i>Add Your First Lot
          </button>
        </div>
        <div v-else class="row g-3">
          <div v-for="lot in lots" :key="lot.id" class="col-md-6 col-lg-4">
            <div class="lot-card h-100">
              <div class="lot-card-header">
                <h5 class="fw-bold mb-1">{{ lot.prime_location_name }}</h5>
                <span class="badge" :class="lot.is_active ? 'bg-success' : 'bg-secondary'">
                  {{ lot.is_active ? 'Active' : 'Inactive' }}
                </span>
              </div>
              <div class="lot-card-body">
                <p class="text-muted small mb-1"><i class="fas fa-map-marker-alt me-1 text-danger"></i>{{ lot.address }}</p>
                <p class="text-muted small mb-3"><i class="fas fa-map-pin me-1"></i>PIN: {{ lot.pin_code }}</p>
                <div class="d-flex gap-2 mb-2">
                  <div class="spot-badge available">
                    <i class="fas fa-check-circle me-1"></i>{{ lot.available_spots }} free
                  </div>
                  <div class="spot-badge occupied">
                    <i class="fas fa-car me-1"></i>{{ lot.occupied_spots }} used
                  </div>
                </div>
                <div class="progress mb-3" style="height: 6px;">
                  <div class="progress-bar bg-danger" :style="{ width: lot.number_of_spots > 0 ? (lot.occupied_spots / lot.number_of_spots * 100) + '%' : '0%' }"></div>
                </div>
                <h4 class="text-primary fw-bold mb-0">&#8377;{{ lot.price }}<small class="text-muted fw-normal">/hr</small></h4>
              </div>
              <div class="lot-card-footer">
                <button class="btn btn-sm btn-outline-primary flex-fill" @click="editLot(lot)">
                  <i class="fas fa-edit me-1"></i>Edit
                </button>
                <button class="btn btn-sm btn-outline-danger flex-fill" @click="deleteLot(lot.id)">
                  <i class="fas fa-trash me-1"></i>Delete
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Bookings -->
    <div class="card shadow-sm border-0 mb-4">
      <div class="card-header bg-white border-0 pt-3">
        <h5 class="mb-0 fw-bold"><i class="fas fa-history text-info me-2"></i>Recent Bookings</h5>
      </div>
      <div class="card-body p-0">
        <div v-if="recentReservations.length === 0" class="text-center py-5">
          <i class="fas fa-inbox fa-4x text-muted opacity-25 mb-3"></i>
          <h6 class="text-muted">No bookings yet</h6>
          <p class="text-muted small">Bookings will appear here once users reserve spots at your lots.</p>
        </div>
        <div v-else class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead>
              <tr class="text-uppercase small text-muted">
                <th>User</th>
                <th>Parking Lot</th>
                <th>Spot</th>
                <th>Vehicle</th>
                <th>Time</th>
                <th>Cost</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in recentReservations" :key="r.reservation.id">
                <td>
                  <div class="d-flex align-items-center">
                    <div class="avatar-circle bg-info me-2">{{ r.user.name?.charAt(0)?.toUpperCase() }}</div>
                    <span class="fw-semibold">{{ r.user.name }}</span>
                  </div>
                </td>
                <td>{{ r.lot.prime_location_name }}</td>
                <td><span class="badge bg-light text-dark border">#{{ r.spot.spot_number }}</span></td>
                <td><span class="badge bg-dark">{{ r.reservation.vehicle_number }}</span></td>
                <td><small>{{ formatDate(r.reservation.parking_timestamp) }}</small></td>
                <td><span class="fw-bold text-success">&#8377;{{ r.reservation.parking_cost || '—' }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Create / Edit Lot Modal -->
    <div class="modal fade" :class="{ show: showCreateModal || showEditModal }" :style="{ display: (showCreateModal || showEditModal) ? 'block' : 'none' }" v-if="showCreateModal || showEditModal">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-lg">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">
              <i :class="`fas ${showEditModal ? 'fa-edit' : 'fa-plus-circle'} me-2`"></i>
              {{ showEditModal ? 'Edit' : 'Create' }} Parking Lot
            </h5>
            <button type="button" class="btn-close btn-close-white" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="showEditModal ? submitEditLot() : submitCreateLot()">
              <div class="mb-3">
                <label class="form-label fw-semibold">Location Name</label>
                <input type="text" class="form-control" v-model="lotForm.prime_location_name" required placeholder="e.g. Central Mall Parking">
              </div>
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Price (₹/hr)</label>
                  <input type="number" step="0.5" class="form-control" v-model="lotForm.price" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Number of Spots</label>
                  <input type="number" min="1" class="form-control" v-model="lotForm.number_of_spots" required>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">Address</label>
                <input type="text" class="form-control" v-model="lotForm.address" required>
              </div>
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">PIN Code</label>
                  <input type="text" class="form-control" v-model="lotForm.pin_code" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Description</label>
                  <input type="text" class="form-control" v-model="lotForm.description" placeholder="Optional">
                </div>
              </div>
              <div class="d-grid">
                <button type="submit" class="btn btn-primary btn-lg" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="fas fa-check me-2"></i>
                  {{ showEditModal ? 'Update Lot' : 'Create Lot' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showCreateModal || showEditModal"></div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)

export default {
  name: 'ProviderDashboard',
  data() {
    return {
      profile: null,
      stats: null,
      lots: [],
      recentReservations: [],
      earnings: { monthly: [], total: 0 },
      showCreateModal: false,
      showEditModal: false,
      editLotId: null,
      lotForm: { prime_location_name: '', price: '', number_of_spots: '', address: '', pin_code: '', description: '' },
      loading: false,
      earningsChart: null
    }
  },
  computed: {
    statCards() {
      if (!this.stats) return []
      return [
        { label: 'Lots', value: this.stats.total_lots, icon: 'fa-building', gradient: '#1e293b' },
        { label: 'Total Spots', value: this.stats.total_spots, icon: 'fa-th-large', gradient: '#475569' },
        { label: 'Available', value: this.stats.available_spots, icon: 'fa-check-circle', gradient: '#059669' },
        { label: 'Occupied', value: this.stats.occupied_spots, icon: 'fa-car', gradient: '#d97706' },
        { label: 'Revenue', value: '₹' + (this.stats.total_revenue || 0), icon: 'fa-wallet', gradient: '#7c3aed' },
        { label: 'Bookings', value: this.stats.total_reservations, icon: 'fa-receipt', gradient: '#2563eb' },
      ]
    }
  },
  async mounted() {
    await this.loadAll()
    this.$nextTick(() => this.createEarningsChart())
  },
  beforeUnmount() {
    if (this.earningsChart) this.earningsChart.destroy()
  },
  methods: {
    async loadAll() {
      try {
        const [dash, earn] = await Promise.all([
          this.$http.get('/api/provider/dashboard'),
          this.$http.get('/api/provider/earnings'),
        ])
        this.stats = dash.data.stats
        this.lots = dash.data.lots
        this.recentReservations = dash.data.recent_reservations
        this.earnings = earn.data

        const prof = await this.$http.get('/api/provider/profile')
        this.profile = prof.data.user
      } catch (e) {
        this.$emit('message', e.response?.data?.error || 'Failed to load dashboard', 'danger')
      }
    },
    createEarningsChart() {
      if (!this.$refs.earningsChart || !this.earnings.monthly?.length) return
      const ctx = this.$refs.earningsChart.getContext('2d')
      const labels = this.earnings.monthly.map(m => m.month)
      const data = this.earnings.monthly.map(m => m.revenue)
      this.earningsChart = new Chart(ctx, {
        type: 'line',
        data: {
          labels,
          datasets: [{
            label: 'Revenue (₹)',
            data,
            fill: true,
            backgroundColor: 'rgba(102, 126, 234, 0.15)',
            borderColor: 'rgba(102, 126, 234, 1)',
            borderWidth: 3,
            pointBackgroundColor: '#fff',
            pointBorderColor: 'rgba(102, 126, 234, 1)',
            pointBorderWidth: 2,
            pointRadius: 5,
            tension: 0.4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, ticks: { callback: v => '₹' + v } }
          }
        }
      })
    },
    async submitCreateLot() {
      this.loading = true
      try {
        await this.$http.post('/api/provider/parking-lots', this.lotForm)
        this.$emit('message', 'Lot created!', 'success')
        this.closeModal()
        await this.loadAll()
        this.$nextTick(() => this.createEarningsChart())
      } catch (e) {
        this.$emit('message', e.response?.data?.error || 'Error creating lot', 'danger')
      } finally { this.loading = false }
    },
    editLot(lot) {
      this.editLotId = lot.id
      this.lotForm = {
        prime_location_name: lot.prime_location_name,
        price: lot.price,
        number_of_spots: lot.number_of_spots,
        address: lot.address,
        pin_code: lot.pin_code,
        description: lot.description || '',
      }
      this.showEditModal = true
    },
    async submitEditLot() {
      this.loading = true
      try {
        await this.$http.put(`/api/provider/parking-lots/${this.editLotId}`, this.lotForm)
        this.$emit('message', 'Lot updated!', 'success')
        this.closeModal()
        await this.loadAll()
      } catch (e) {
        this.$emit('message', e.response?.data?.error || 'Error updating lot', 'danger')
      } finally { this.loading = false }
    },
    async deleteLot(id) {
      if (!confirm('Delete this parking lot? This action cannot be undone.')) return
      try {
        await this.$http.delete(`/api/provider/parking-lots/${id}`)
        this.$emit('message', 'Lot deleted', 'success')
        await this.loadAll()
      } catch (e) {
        this.$emit('message', e.response?.data?.error || 'Error deleting lot', 'danger')
      }
    },
    closeModal() {
      this.showCreateModal = false
      this.showEditModal = false
      this.editLotId = null
      this.lotForm = { prime_location_name: '', price: '', number_of_spots: '', address: '', pin_code: '', description: '' }
    },
    formatDate(d) {
      return d ? new Date(d).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata', year: 'numeric', month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' }) : ''
    }
  }
}
</script>

<style scoped>
.provider-dashboard { animation: fadeInUp .4s ease; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

/* Verification Banner */
.verification-banner {
  background: #fffbeb;
  border-radius: 1rem;
  padding: 1.5rem;
  border-left: 5px solid #ffc107;
}
.banner-icon { color: #856404; }

/* Stat Cards */
.stat-card {
  border-radius: 1rem;
  padding: 1.25rem;
  color: #fff;
  position: relative;
  overflow: hidden;
  text-align: center;
  transition: transform .25s, box-shadow .25s;
  min-height: 120px;
}
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 24px rgba(0,0,0,.15); }
.stat-icon-bg { font-size: 1.5rem; opacity: .4; margin-bottom: .5rem; }
.stat-value { font-size: 1.5rem; font-weight: 700; }
.stat-label { font-size: .78rem; opacity: .85; font-weight: 500; }

/* Lot Cards */
.lot-card {
  border-radius: 1rem;
  border: 1px solid #e9ecef;
  overflow: hidden;
  transition: transform .25s, box-shadow .25s;
  display: flex; flex-direction: column;
}
.lot-card:hover { transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,.12); }
.lot-card-header {
  padding: 1rem 1.25rem .5rem;
  display: flex; justify-content: space-between; align-items: flex-start;
}
.lot-card-body { padding: 0 1.25rem 1rem; flex: 1; }
.lot-card-footer {
  padding: .75rem 1.25rem;
  border-top: 1px solid #f0f0f0;
  display: flex; gap: .5rem;
  background: #fafafa;
}

.spot-badge {
  padding: .25rem .6rem;
  border-radius: .5rem;
  font-size: .78rem;
  font-weight: 600;
}
.spot-badge.available { background: #d1fae5; color: #065f46; }
.spot-badge.occupied { background: #fee2e2; color: #991b1b; }

/* Earnings Summary */
.earnings-summary {
  display: flex; flex-direction: column;
}
.earnings-total-card {
  background: #1e293b;
  color: #fff;
  border-radius: 1rem;
  padding: 1.5rem;
  text-align: center;
}
.month-row {
  padding: .6rem .75rem;
  border-bottom: 1px solid #f0f0f0;
  transition: background .2s;
}
.month-row:hover { background: #f8f9ff; }
.month-row:last-child { border-bottom: none; }

/* Avatar */
.avatar-circle {
  width: 36px; height: 36px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: .85rem; flex-shrink: 0;
}

.table thead tr { border-bottom: 2px solid #e9ecef; }
.table td, .table th { padding: .75rem 1rem; }
</style>
