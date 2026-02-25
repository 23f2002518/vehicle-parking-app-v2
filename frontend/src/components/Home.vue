<template>
  <div class="home-page">
    <!-- Hero -->
    <div class="row mb-5">
      <div class="col-md-10 offset-md-1 text-center">
        <div class="hero-section py-5">
          <div class="hero-badge mb-3">
            <span class="badge bg-primary-subtle text-primary border border-primary px-3 py-2">
              <i class="fas fa-bolt me-1"></i>Smart Parking Platform
            </span>
          </div>
          <h1 class="display-3 fw-bold mb-3">Park<span class="text-primary">Easy</span> <span class="text-muted fw-light">B2B</span></h1>
          <p class="lead text-muted mb-4 mx-auto" style="max-width:600px">
            Find &amp; reserve parking spots near you — or list your empty spots and earn money.
          </p>

          <!-- Unified Search -->
          <div class="search-box mx-auto" style="max-width:680px">
            <div class="search-tabs mb-3">
              <button :class="['search-tab', searchMode === 'smart' ? 'active' : '']" @click="searchMode = 'smart'">
                <i class="fas fa-magic me-1"></i>Smart Search
              </button>
              <button :class="['search-tab', searchMode === 'pincode' ? 'active' : '']" @click="searchMode = 'pincode'">
                <i class="fas fa-map-pin me-1"></i>PIN Code
              </button>
            </div>
            <form @submit.prevent="doSearch" class="search-form">
              <div class="input-group input-group-lg">
                <span class="input-group-text bg-white border-end-0">
                  <i class="fas fa-search text-primary"></i>
                </span>
                <input
                  v-if="searchMode === 'smart'"
                  type="text"
                  class="form-control border-start-0"
                  v-model="searchQuery"
                  placeholder="Search by name, city, area, or address..."
                  autofocus
                >
                <input
                  v-else
                  type="text"
                  class="form-control border-start-0"
                  v-model="searchPin"
                  placeholder="Enter PIN code (e.g. 560001)"
                  maxlength="10"
                >
                <button class="btn btn-primary px-4" type="submit" :disabled="searching">
                  <span v-if="searching" class="spinner-border spinner-border-sm"></span>
                  <span v-else>Search</span>
                </button>
              </div>
            </form>
            <div class="search-hints mt-2">
              <small class="text-muted">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                Try: <span class="hint-chip" @click="quickSearch('Bangalore')">Bangalore</span>
                <span class="hint-chip" @click="quickSearch('Mall')">Mall</span>
                <span class="hint-chip" @click="quickSearch('Airport')">Airport</span>
                <span class="hint-chip" @click="quickSearchPin('560001')">560001</span>
              </small>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Search Results -->
    <div v-if="searchResults !== null" class="mb-5">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h4 class="fw-bold mb-0">
          <i class="fas fa-map-marker-alt text-danger me-2"></i>
          <span v-if="searchResults.length">{{ searchResults.length }} parking lot{{ searchResults.length > 1 ? 's' : '' }} found</span>
          <span v-else>No results found</span>
        </h4>
        <button class="btn btn-sm btn-outline-secondary" @click="searchResults = null; searchQuery = ''; searchPin = ''">
          <i class="fas fa-times me-1"></i>Clear
        </button>
      </div>

      <div v-if="searchResults.length === 0" class="text-center py-5">
        <i class="fas fa-search fa-4x text-muted opacity-25 mb-3"></i>
        <h5 class="text-muted">No parking lots match your search</h5>
        <p class="text-muted small">Try a different name, city, or PIN code.</p>
      </div>

      <div class="row g-3" v-else>
        <div v-for="lot in searchResults" :key="lot.id" class="col-md-6 col-lg-4">
          <div class="result-card h-100">
            <div class="result-card-body">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <h5 class="fw-bold mb-0">{{ lot.prime_location_name }}</h5>
                <span class="price-badge">&#8377;{{ lot.price }}/hr</span>
              </div>
              <p class="text-muted small mb-1"><i class="fas fa-map-marker-alt me-1 text-danger"></i>{{ lot.address }}</p>
              <p class="text-muted small mb-3"><i class="fas fa-map-pin me-1"></i>PIN: {{ lot.pin_code }}</p>
              <div class="d-flex gap-2 mb-2">
                <span class="spot-badge available"><i class="fas fa-check-circle me-1"></i>{{ lot.available_spots }} available</span>
                <span class="spot-badge total"><i class="fas fa-th-large me-1"></i>{{ lot.number_of_spots }} total</span>
              </div>
              <p v-if="lot.provider_name" class="small mt-2 mb-0 text-muted">
                <i class="fas fa-store me-1 text-primary"></i>{{ lot.provider_name }}
              </p>
            </div>
            <div class="result-card-footer">
              <router-link to="/register" class="btn btn-primary btn-sm w-100">
                <i class="fas fa-car me-1"></i>Reserve Now
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Features -->
    <div class="row mb-5">
      <div class="col-md-10 offset-md-1">
        <div class="text-center mb-4">
          <h3 class="fw-bold">How It Works</h3>
          <p class="text-muted">Simple, fast, and reliable parking — in three easy steps</p>
        </div>
        <div class="row g-4">
          <div class="col-md-4">
            <div class="feature-card text-center">
              <div class="feature-icon" style="background:#e8f0ff;color:#2563eb">
                <i class="fas fa-search fa-2x"></i>
              </div>
              <h5 class="fw-bold mt-3">Find Parking</h5>
              <p class="text-muted small">Search by name, city, area, or PIN code to find available spots nearby</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="feature-card text-center">
              <div class="feature-icon" style="background:#d1fae5;color:#059669">
                <i class="fas fa-store fa-2x"></i>
              </div>
              <h5 class="fw-bold mt-3">List Your Spot</h5>
              <p class="text-muted small">Own a parking space? Register as a provider and start earning money</p>
            </div>
          </div>
          <div class="col-md-4">
            <div class="feature-card text-center">
              <div class="feature-icon" style="background:#fef3c7;color:#d97706">
                <i class="fas fa-wallet fa-2x"></i>
              </div>
              <h5 class="fw-bold mt-3">Fair Pricing</h5>
              <p class="text-muted small">Pay only for the time you use — providers set their own competitive rates</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- CTA -->
    <div class="row mb-4">
      <div class="col-md-8 offset-md-2">
        <div class="cta-card text-center">
          <h3 class="fw-bold text-white mb-2">Ready to get started?</h3>
          <p class="text-white opacity-75 mb-4">Join thousands of users finding smarter parking every day.</p>
          <div class="d-flex justify-content-center gap-3">
            <router-link to="/login" class="btn btn-light btn-lg">
              <i class="fas fa-sign-in-alt me-2"></i>Login
            </router-link>
            <router-link to="/register" class="btn btn-outline-light btn-lg">
              <i class="fas fa-user-plus me-2"></i>Register
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import API from '../api'
export default {
  name: 'Home',
  data() {
    return {
      searchMode: 'smart',
      searchQuery: '',
      searchPin: '',
      searchResults: null,
      searching: false,
    }
  },
  methods: {
    async doSearch() {
      const params = {}
      if (this.searchMode === 'pincode') {
        if (!this.searchPin.trim()) return
        params.pin_code = this.searchPin.trim()
      } else {
        if (!this.searchQuery.trim()) return
        // If the input looks like a pure number/pincode, search as pincode too
        const q = this.searchQuery.trim()
        if (/^\d{4,10}$/.test(q)) {
          params.pin_code = q
        } else {
          params.q = q
        }
      }
      this.searching = true
      try {
        const res = await API.get('/api/discover/search', { params })
        this.searchResults = res.data.lots || []
      } catch {
        this.searchResults = []
      } finally {
        this.searching = false
      }
    },
    quickSearch(term) {
      this.searchMode = 'smart'
      this.searchQuery = term
      this.doSearch()
    },
    quickSearchPin(pin) {
      this.searchMode = 'pincode'
      this.searchPin = pin
      this.doSearch()
    }
  }
}
</script>

<style scoped>
.home-page { animation: fadeInUp .4s ease; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

/* Search */
.search-box {
  background: #fff;
  border-radius: 1.25rem;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(0,0,0,.1);
}
.search-tabs { display: flex; gap: .5rem; justify-content: center; }
.search-tab {
  background: #f0f0f0; border: none; border-radius: .5rem;
  padding: .4rem 1rem; font-size: .85rem; font-weight: 600;
  cursor: pointer; transition: all .2s; color: #666;
}
.search-tab.active { background: #0d6efd; color: #fff; }
.search-tab:hover:not(.active) { background: #e0e0e0; }

.search-form .input-group { border-radius: .75rem; overflow: hidden; }
.search-form .form-control { border-left: none; }
.search-form .form-control:focus { box-shadow: none; }
.search-form .input-group-text { border-right: none; }

.search-hints { text-align: center; }
.hint-chip {
  background: #e8f0ff; color: #0d6efd; padding: .15rem .5rem;
  border-radius: .25rem; cursor: pointer; margin: 0 .15rem;
  transition: background .2s; font-weight: 500;
}
.hint-chip:hover { background: #0d6efd; color: #fff; }

/* Result Cards */
.result-card {
  border-radius: 1rem; border: 1px solid #e9ecef;
  overflow: hidden; display: flex; flex-direction: column;
  transition: transform .25s, box-shadow .25s;
}
.result-card:hover { transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,.12); }
.result-card-body { padding: 1.25rem; flex: 1; }
.result-card-footer { padding: .75rem 1.25rem; border-top: 1px solid #f0f0f0; background: #fafafa; }

.price-badge {
  background: #1e293b;
  color: #fff; padding: .25rem .65rem; border-radius: .5rem;
  font-weight: 700; font-size: .85rem; white-space: nowrap;
}
.spot-badge {
  padding: .2rem .5rem; border-radius: .4rem; font-size: .75rem; font-weight: 600;
}
.spot-badge.available { background: #d1fae5; color: #065f46; }
.spot-badge.total { background: #e8f0ff; color: #1e40af; }

/* Feature Cards */
.feature-card {
  padding: 2rem 1.5rem; border-radius: 1rem;
  background: #fff; border: 1px solid #e9ecef;
  transition: transform .25s, box-shadow .25s;
}
.feature-card:hover { transform: translateY(-4px); box-shadow: 0 10px 24px rgba(0,0,0,.1); }
.feature-icon {
  width: 70px; height: 70px; border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  color: #fff;
}

/* CTA */
.cta-card {
  background: #1e293b;
  border-radius: 1.25rem; padding: 3rem 2rem;
}
</style>