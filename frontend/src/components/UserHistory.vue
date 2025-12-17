<template>
  <div>
    <div class="row mb-4">
      <div class="col-md-8">
        <h2><i class="fas fa-history me-2"></i>Parking History</h2>
      </div>
      <div class="col-md-4 text-end">
        <button class="btn btn-success me-2" @click="exportHistory" :disabled="exporting">
          <span v-if="exporting" class="spinner-border spinner-border-sm me-2"></span>
          <i class="fas fa-file-csv me-2" v-else></i>Export CSV
        </button>
        <router-link to="/user/dashboard" class="btn btn-secondary">
          <i class="fas fa-arrow-left me-2"></i>Back to Dashboard
        </router-link>
      </div>
    </div>

    <div v-if="history.length > 0" class="card shadow-sm mb-4">
      <div class="card-header bg-light">
        <h5 class="mb-0">Your Reservations</h5>
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Date</th>
              <th>Parking Lot</th>
              <th>Spot #</th>
              <th>Vehicle</th>
              <th>Duration</th>
              <th>Cost</th>
              <th>Status</th>
              <th>Actions</th>
              <th>Ticket Count</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in history" :key="item.reservation.id">
              <td>{{ formatDate(item.reservation.parking_timestamp) }}</td>
              <td>{{ item.lot.prime_location_name }}</td>
              <td>{{ item.spot.spot_number }}</td>
              <td>{{ item.reservation.vehicle_number }}</td>
              <td>{{ calculateDuration(item.reservation) }}</td>
              <td>₹{{ item.reservation.parking_cost || 0 }}</td>
              <td>
                <span :class="`badge ${item.reservation.is_active ? 'bg-success' : 'bg-secondary'}`">
                  {{ item.reservation.is_active ? 'Active' : 'Completed' }}
                </span>
              </td>
              <td>
                <span v-if="item.reservation.is_paid" class="badge bg-success">
                  <i class="fas fa-check-circle me-1"></i>Payment Done
                </span>
                <button 
                  v-else-if="!item.reservation.is_active" 
                  class="btn btn-sm btn-outline-success"
                  @click="$router.push(`/user/payment?amount=${item.reservation.parking_cost || 0}&reservationId=${item.reservation.id}`)"
                >
                  <i class="fas fa-credit-card me-1"></i>Pay
                </button>
              </td>
              <td>{{item.ticket_count}}</td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <!-- Pagination -->
      <div v-if="pagination.pages > 1" class="card-footer">
        <nav class="d-flex justify-content-center">
          <ul class="pagination mb-0">
            <li :class="`page-item ${!pagination.has_prev ? 'disabled' : ''}`">
              <button class="page-link" @click="loadPage(pagination.page - 1)" :disabled="!pagination.has_prev">
                <i class="fas fa-chevron-left"></i>
              </button>
            </li>
            
            <li v-for="page in getPageNumbers()" :key="page" :class="`page-item ${page === pagination.page ? 'active' : ''}`">
              <button class="page-link" @click="loadPage(page)">{{ page }}</button>
            </li>
            
            <li :class="`page-item ${!pagination.has_next ? 'disabled' : ''}`">
              <button class="page-link" @click="loadPage(pagination.page + 1)" :disabled="!pagination.has_next">
                <i class="fas fa-chevron-right"></i>
              </button>
            </li>
          </ul>
        </nav>
      </div>
    </div>

    <div v-else class="alert alert-info">
      <i class="fas fa-info-circle me-2"></i>
      You don't have any parking history yet.
      
      <div class="text-center my-5">
        <i class="fas fa-car fa-5x text-muted mb-3"></i>
        <h4>No Parking History</h4>
        <p>Once you reserve and release parking spots, your history will appear here.</p>
        <router-link to="/user/dashboard" class="btn btn-primary mt-3">
          <i class="fas fa-car me-2"></i>Reserve a Spot Now
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserHistory',
  data() {
    return {
      history: [],
      pagination: {
        page: 1,
        pages: 1,
        per_page: 10,
        total: 0,
        has_next: false,
        has_prev: false
      },
      exporting: false
    }
  },
  async mounted() {
    await this.loadHistory()
  },
  methods: {
    async loadHistory(page = 1) {
      try {
        const response = await this.$http.get(`/api/user/history?page=${page}`)
        this.history = response.data.history
        this.pagination = response.data.pagination
      } catch (error) {
        this.$emit('message', 'Error loading history', 'danger')
      }
    },
    async loadPage(page) {
      if (page >= 1 && page <= this.pagination.pages) {
        await this.loadHistory(page)
      }
    },
    getPageNumbers() {
      const pages = []
      const start = Math.max(1, this.pagination.page - 2)
      const end = Math.min(this.pagination.pages, this.pagination.page + 2)
      
      for (let i = start; i <= end; i++) {
        pages.push(i)
      }
      
      return pages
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
    },
    calculateDuration(reservation) {
      if (!reservation.leaving_timestamp || !reservation.parking_timestamp) {
        return reservation.is_active ? 'Active' : '-'
      }
      
      const start = new Date(reservation.parking_timestamp)
      const end = new Date(reservation.leaving_timestamp)
      const diff = end - start
      const minutes = Math.floor(diff / (1000 * 60))
      
      if (minutes < 60) {
        return `${minutes} mins`
      } else {
        const hours = Math.floor(minutes / 60)
        const remainingMinutes = minutes % 60
        return `${hours} hrs ${remainingMinutes} mins`
      }
    },
    async exportHistory() {
      this.exporting = true
      try {
        // Trigger export task
        const response = await this.$http.post('/api/user/export')
        const taskId = response.data.task_id
        
        this.$emit('message', 'Export started. Please wait...', 'info')
        
        // Poll for status
        const interval = setInterval(async () => {
          try {
            const statusResponse = await this.$http.get(`/api/user/export/status/${taskId}`)
            const state = statusResponse.data.state
            
            if (state === 'SUCCESS') {
              clearInterval(interval)
              this.exporting = false
              this.$emit('message', 'Export completed! Downloading...', 'success')
              
              // Download file
              const filepath = statusResponse.data.result
              window.location.href = `http://localhost:5000/api/user/export/download?filename=${encodeURIComponent(filepath)}`
            } else if (state === 'FAILURE') {
              clearInterval(interval)
              this.exporting = false
              this.$emit('message', 'Export failed', 'danger')
            }
          } catch (error) {
            clearInterval(interval)
            this.exporting = false
            this.$emit('message', 'Error checking export status', 'danger')
          }
        }, 2000)
        
      } catch (error) {
        this.exporting = false
        this.$emit('message', 'Error triggering export', 'danger')
      }
    }
  }
}
</script>