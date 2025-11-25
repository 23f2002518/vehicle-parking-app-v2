<template>
  <div>
    <div class="row mb-4">
      <div class="col-md-8">
        <h2><i class="fas fa-chart-pie me-2"></i>Parking Summary</h2>
      </div>
      <div class="col-md-4 text-end">
        <router-link to="/user/dashboard" class="btn btn-secondary">
          <i class="fas fa-arrow-left me-2"></i>Back to Dashboard
        </router-link>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-6">
        <div class="card bg-light mb-3">
          <div class="card-body text-center">
            <h6 class="card-title text-muted">Total Reservations</h6>
            <h1 class="display-4 mb-0 fw-bold">{{ summary.total_reservations }}</h1>
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card bg-light mb-3">
          <div class="card-body text-center">
            <h6 class="card-title text-muted">Total Spending</h6>
            <h1 class="display-4 mb-0 fw-bold text-danger">₹{{ summary.total_spending.toFixed(2) }}</h1>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-lg-8">
        <div class="card shadow-sm">
          <div class="card-header bg-light">
            <h5 class="mb-0">Monthly Parking Activity</h5>
          </div>
          <div class="card-body">
            <canvas ref="monthlyChart" height="300"></canvas>
          </div>
        </div>
      </div>
      <div class="col-lg-4">
        <div class="card shadow-sm">
          <div class="card-header bg-light">
            <h5 class="mb-0">Favorite Parking Lots</h5>
          </div>
          <div class="card-body">
            <canvas ref="favoriteChart" height="300"></canvas>
          </div>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-md-12">
        <div class="card shadow-sm">
          <div class="card-header bg-light">
            <h5 class="mb-0">Your Parking Stats</h5>
          </div>
          <div class="card-body">
            <div class="row">
              <div class="col-md-4 mb-3">
                <div class="card h-100 border-0 shadow-sm">
                  <div class="card-body text-center">
                    <i class="fas fa-calendar-alt fa-3x text-primary mb-3"></i>
                    <h5>First Reservation</h5>
                    <p class="small">
                      {{ summary.monthly_data.length > 0 ? summary.monthly_data[0].month : 'No reservations yet' }}
                    </p>
                  </div>
                </div>
              </div>
              <div class="col-md-4 mb-3">
                <div class="card h-100 border-0 shadow-sm">
                  <div class="card-body text-center">
                    <i class="fas fa-star fa-3x text-primary mb-3"></i>
                    <h5>Most Visited</h5>
                    <p class="small">
                      {{ summary.favorite_lots.length > 0 ? summary.favorite_lots[0].name : 'No favorite spots yet' }}
                    </p>
                  </div>
                </div>
              </div>
              <div class="col-md-4 mb-3">
                <div class="card h-100 border-0 shadow-sm">
                  <div class="card-body text-center">
                    <i class="fas fa-money-bill-wave fa-3x text-primary mb-3"></i>
                    <h5>Average Cost</h5>
                    <p class="small">
                      {{ getAverageCost() }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

export default {
  name: 'UserSummary',
  data() {
    return {
      summary: {
        total_reservations: 0,
        total_spending: 0,
        monthly_data: [],
        favorite_lots: []
      },
      monthlyChart: null,
      favoriteChart: null
    }
  },
  async mounted() {
    await this.loadSummary()
    this.createCharts()
  },
  beforeUnmount() {
    if (this.monthlyChart) {
      this.monthlyChart.destroy()
    }
    if (this.favoriteChart) {
      this.favoriteChart.destroy()
    }
  },
  methods: {
    async loadSummary() {
      try {
        const response = await this.$http.get('/api/user/summary')
        this.summary = response.data
      } catch (error) {
        this.$emit('message', 'Error loading summary', 'danger')
      }
    },
    createCharts() {
      this.createMonthlyChart()
      this.createFavoriteChart()
    },
    createMonthlyChart() {
      const ctx = this.$refs.monthlyChart.getContext('2d')
      
      this.monthlyChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: this.summary.monthly_data.map(d => d.month),
          datasets: [
            {
              label: 'Number of Reservations',
              data: this.summary.monthly_data.map(d => d.count),
              backgroundColor: 'rgba(54, 162, 235, 0.5)',
              borderColor: 'rgba(54, 162, 235, 1)',
              borderWidth: 1,
              yAxisID: 'y'
            },
            {
              label: 'Total Cost (₹)',
              data: this.summary.monthly_data.map(d => d.cost),
              backgroundColor: 'rgba(255, 99, 132, 0.5)',
              borderColor: 'rgba(255, 99, 132, 1)',
              borderWidth: 1,
              type: 'line',
              yAxisID: 'y1'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              position: 'left',
              title: {
                display: true,
                text: 'Number of Reservations'
              }
            },
            y1: {
              beginAtZero: true,
              position: 'right',
              title: {
                display: true,
                text: 'Cost (₹)'
              },
              grid: {
                drawOnChartArea: false
              }
            }
          }
        }
      })
    },
    createFavoriteChart() {
      const ctx = this.$refs.favoriteChart.getContext('2d')
      
      this.favoriteChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: this.summary.favorite_lots.map(l => l.name),
          datasets: [{
            data: this.summary.favorite_lots.map(l => l.count),
            backgroundColor: [
              'rgba(255, 99, 132, 0.7)',
              'rgba(54, 162, 235, 0.7)',
              'rgba(255, 206, 86, 0.7)',
              'rgba(75, 192, 192, 0.7)',
              'rgba(153, 102, 255, 0.7)'
            ],
            borderColor: [
              'rgba(255, 99, 132, 1)',
              'rgba(54, 162, 235, 1)',
              'rgba(255, 206, 86, 1)',
              'rgba(75, 192, 192, 1)',
              'rgba(153, 102, 255, 1)'
            ],
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom'
            }
          }
        }
      })
    },
    getAverageCost() {
      if (this.summary.total_reservations === 0) {
        return 'No data available'
      }
      
      const average = this.summary.total_spending / this.summary.total_reservations
      return `₹${average.toFixed(2)} per parking`
    }
  }
}
</script>