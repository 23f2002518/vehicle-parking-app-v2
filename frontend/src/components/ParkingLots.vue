<template>
  <div>
    <div class="row mb-4">
      <div class="col-md-8">
        <h2><i class="fas fa-building me-2"></i>Parking Lots</h2>
      </div>
      <div class="col-md-4 text-end">
        <button class="btn btn-primary" @click="showCreateModal = true">
          <i class="fas fa-plus me-2"></i>Add New Parking Lot
        </button>
      </div>
    </div>

    <div v-if="lots.length > 0" class="row">
      <div v-for="lot in lots" :key="lot.id" class="col-md-6 mb-4">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-light d-flex justify-content-between align-items-center">
            <h5 class="mb-0">{{ lot.prime_location_name }}</h5>
            <span class="badge bg-primary">₹{{ lot.price }}/hr</span>
          </div>
          <div class="card-body">
            <div class="mb-3">
              <p><i class="fas fa-map-marker-alt me-2 text-danger"></i>{{ lot.address }}</p>
              <p><i class="fas fa-map-pin me-2 text-secondary"></i>PIN: {{ lot.pin_code }}</p>
            </div>
            
            <div class="progress mb-3" style="height: 25px;">
              <div 
                class="progress-bar bg-success" 
                role="progressbar" 
                :style="`width: ${(lot.available_spots / lot.number_of_spots) * 100}%`"
              >
                {{ lot.available_spots }} Available
              </div>
              <div 
                class="progress-bar bg-danger" 
                role="progressbar" 
                :style="`width: ${(lot.occupied_spots / lot.number_of_spots) * 100}%`"
              >
                {{ lot.occupied_spots }} Occupied
              </div>
            </div>
            
            <div class="row text-center mb-3">
              <div class="col-4">
                <div class="border rounded p-2">
                  <h6 class="mb-0">Total</h6>
                  <h4>{{ lot.number_of_spots }}</h4>
                </div>
              </div>
              <div class="col-4">
                <div class="border rounded p-2 bg-success bg-opacity-10">
                  <h6 class="mb-0">Available</h6>
                  <h4>{{ lot.available_spots }}</h4>
                </div>
              </div>
              <div class="col-4">
                <div class="border rounded p-2 bg-danger bg-opacity-10">
                  <h6 class="mb-0">Occupied</h6>
                  <h4>{{ lot.occupied_spots }}</h4>
                </div>
              </div>
            </div>
          </div>
          <div class="card-footer bg-white d-flex justify-content-between">
            <div>
              <button class="btn btn-info" @click="viewSpots(lot)">
                <i class="fas fa-eye me-1"></i>View Spots
              </button>
            </div>
            <div>
              <button class="btn btn-warning me-2" @click="editLot(lot)">
                <i class="fas fa-edit me-1"></i>Edit
              </button>
              <button class="btn btn-danger" @click="deleteLot(lot)" :disabled="lot.occupied_spots > 0">
                <i class="fas fa-trash me-1"></i>Delete
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="alert alert-info">
      <i class="fas fa-info-circle me-2"></i>
      No parking lots found. Click "Add New Parking Lot\" to create one.
    </div>

    <!-- Create/Edit Modal -->
    <div class="modal fade" :class="{ show: showCreateModal }" :style="{ display: showCreateModal ? 'block' : 'none' }" v-if="showCreateModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editingLot ? 'Edit' : 'Add New' }} Parking Lot</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveLot">
              <div class="mb-3">
                <label class="form-label">Location Name</label>
                <input type="text" class="form-control" v-model="lotForm.prime_location_name" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Price per Hour (₹)</label>
                <input type="number" class="form-control" v-model="lotForm.price" step="0.01" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Address</label>
                <input type="text" class="form-control" v-model="lotForm.address" required>
              </div>
              <div class="mb-3">
                <label class="form-label">PIN Code</label>
                <input type="text" class="form-control" v-model="lotForm.pin_code" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Number of Spots</label>
                <input type="number" class="form-control" v-model="lotForm.number_of_spots" min="1" required>
              </div>
              <div class="d-grid">
                <button type="submit" class="btn btn-primary" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ editingLot ? 'Update' : 'Create' }} Parking Lot
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showCreateModal"></div>

    <!-- View Spots Modal -->
    <div class="modal fade" :class="{ show: showSpotsModal }" :style="{ display: showSpotsModal ? 'block' : 'none' }" v-if="showSpotsModal">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Parking Spots - {{ selectedLot?.prime_location_name }}</h5>
            <button type="button" class="btn-close" @click="showSpotsModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="row row-cols-2 row-cols-md-3 row-cols-lg-6 g-3">
              <div v-for="spot in spots" :key="spot.id" class="col">
                <div :class="`card h-100 ${spot.status === 'A' ? 'border-success' : 'border-danger'}`">
                  <div class="card-body text-center p-3">
                    <h5 class="card-title mb-2">Spot #{{ spot.spot_number }}</h5>
                    <span :class="`badge ${spot.status === 'A' ? 'bg-success' : 'bg-danger'} mb-2`">
                      {{ spot.status === 'A' ? 'Available' : 'Occupied' }}
                    </span>
                    <div class="mt-2">
                      <i :class="`fas ${spot.status === 'A' ? 'fa-parking' : 'fa-car'} fa-3x ${spot.status === 'A' ? 'text-success' : 'text-danger'}`"></i>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop fade show" v-if="showSpotsModal"></div>
  </div>
</template>

<script>
export default {
  name: 'ParkingLots',
  data() {
    return {
      lots: [],
      spots: [],
      selectedLot: null,
      showCreateModal: false,
      showSpotsModal: false,
      editingLot: null,
      lotForm: {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      },
      loading: false
    }
  },
  async mounted() {
    await this.loadLots()
  },
  methods: {
    async loadLots() {
      try {
        const response = await this.$http.get('/api/admin/parking-lots')
        this.lots = response.data
      } catch (error) {
        this.$emit('message', 'Error loading parking lots', 'danger')
      }
    },
    async viewSpots(lot) {
      try {
        const response = await this.$http.get(`/api/admin/parking-spots/${lot.id}`)
        this.selectedLot = lot
        this.spots = response.data.spots
        this.showSpotsModal = true
      } catch (error) {
        this.$emit('message', 'Error loading parking spots', 'danger')
      }
    },
    editLot(lot) {
      this.editingLot = lot
      this.lotForm = { ...lot }
      this.showCreateModal = true
    },
    async deleteLot(lot) {
      if (confirm(`Are you sure you want to delete "${lot.prime_location_name}"?`)) {
        try {
          await this.$http.delete(`/api/admin/parking-lots/${lot.id}`)
          this.$emit('message', 'Parking lot deleted successfully!', 'success')
          await this.loadLots()
        } catch (error) {
          this.$emit('message', error.response?.data?.error || 'Error deleting parking lot', 'danger')
        }
      }
    },
    async saveLot() {
      this.loading = true
      try {
        if (this.editingLot) {
          await this.$http.put(`/api/admin/parking-lots/${this.editingLot.id}`, this.lotForm)
          this.$emit('message', 'Parking lot updated successfully!', 'success')
        } else {
          await this.$http.post('/api/admin/parking-lots', this.lotForm)
          this.$emit('message', 'Parking lot created successfully!', 'success')
        }
        this.closeModal()
        await this.loadLots()
      } catch (error) {
        this.$emit('message', error.response?.data?.error || 'Error saving parking lot', 'danger')
      } finally {
        this.loading = false
      }
    },
    closeModal() {
      this.showCreateModal = false
      this.editingLot = null
      this.resetForm()
    },
    resetForm() {
      this.lotForm = {
        prime_location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      }
    }
  }
}
</script>