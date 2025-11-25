<template>
  <div class="row">
    <div class="col-md-6 offset-md-3 text-center">
      <div class="hero-section py-5">
        <h1 class="display-4 mb-4">Vehicle Parking System</h1>
        <p class="lead mb-4">A modern solution for managing parking spaces efficiently.</p>
        
        <div class="features mb-5">
          <div class="row">
            <div class="col-md-4 mb-3">
              <div class="card h-100 border-0 shadow-sm">
                <div class="card-body text-center">
                  <i class="fas fa-car-side fa-3x text-primary mb-3"></i>
                  <h5>Easy Parking</h5>
                  <p class="small">Reserve your parking spot in seconds</p>
                </div>
              </div>
            </div>
            <div class="col-md-4 mb-3">
              <div class="card h-100 border-0 shadow-sm">
                <div class="card-body text-center">
                  <i class="fas fa-clock fa-3x text-primary mb-3"></i>
                  <h5>Time Saving</h5>
                  <p class="small">No more searching for parking spots</p>
                </div>
              </div>
            </div>
            <div class="col-md-4 mb-3">
              <div class="card h-100 border-0 shadow-sm">
                <div class="card-body text-center">
                  <i class="fas fa-money-bill-wave fa-3x text-primary mb-3"></i>
                  <h5>Fair Pricing</h5>
                  <p class="small">Pay only for the time you use</p>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="cta-buttons">
          <router-link to="/login" class="btn btn-primary btn-lg me-2">
            <i class="fas fa-sign-in-alt me-2"></i>Login
          </router-link>
          <router-link to="/register" class="btn btn-outline-primary btn-lg">
            <i class="fas fa-user-plus me-2"></i>Register
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>