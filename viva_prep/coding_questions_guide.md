# MAD 2 Viva - Coding & Practical Questions Guide

> **Purpose**: This guide contains ALL the coding questions asked in actual vivas - from simple CSS changes to complex API creation. Practice these to be ready for any hands-on tasks!

---

## 📋 Table of Contents

1. [Frontend UI Changes (CSS/Styling)](#1-frontend-ui-changes-cssstyling)
2. [Vue.js Coding (Notepad/In-App)](#2-vuejs-coding-notepadin-app)
3. [Backend API/Route Creation](#3-backend-apiroute-creation)
4. [Database Modifications](#4-database-modifications)
5. [Celery/Scheduling Changes](#5-celeryscheduling-changes)
6. [Validation Implementation](#6-validation-implementation)
7. [Feature Additions](#7-feature-additions)
8. [Bug Fixes & Logic Changes](#8-bug-fixes--logic-changes)
9. [Quick Practice Exercises](#9-quick-practice-exercises)

---

## 1. Frontend UI Changes (CSS/Styling)

### Q1: Change background color to red
**Task**: Change the background color of homepage/page to red

**Solution**:
```vue
<!-- In your Vue component template -->
<div class="container" style="background-color: red;">
  <!-- content -->
</div>
```

**Or in style section**:
```vue
<style scoped>
.container {
  background-color: red;
}
</style>
```

---

### Q2: Change button color to green/red
**Task**: Change all buttons from blue to another color

**Solution**:
```vue
<template>
  <button class="btn btn-success">Login</button> <!-- Green -->
  <button class="btn btn-danger">Delete</button>   <!-- Red -->
</template>
```

**Or custom color**:
```vue
<button style="background-color: #ff5733; color: white;">Custom</button>
```

---

### Q3: Change text/font color to blue/purple
**Task**: Change all text color on a page

**Solution**:
```vue
<style scoped>
/* Change all text in component */
* {
  color: blue;
}

/* Or specific elements */
h1, h2, p {
  color: purple;
}
</style>
```

---

### Q4: Move navbar to bottom/center
**Task**: Position navbar at bottom or center of page

**Solution**:
```vue
<template>
  <!-- Bottom navbar -->
  <nav class="navbar fixed-bottom bg-light">
    <!-- navbar content -->
  </nav>

  <!-- Center navbar items -->
  <nav class="navbar">
    <div class="container justify-content-center">
      <!-- navbar content -->
    </div>
  </nav>
</template>
```

---

### Q5: Add background image instead of color
**Task**: Change background from solid color to an image

**Solution**:
```vue
<style scoped>
.dashboard {
  background-image: url('/path/to/image.jpg');
  background-size: cover;
  background-position: center;
  min-height: 100vh;
}
</style>
```

---

### Q6: Center a login form/card vertically and horizontally
**Task**: Center the login card on the page

**Solution**:
```vue
<template>
  <div class="vh-100 d-flex align-items-center justify-content-center">
    <div class="card" style="width: 400px;">
      <!-- login form -->
    </div>
  </div>
</template>

<style scoped>
.vh-100 {
  min-height: 100vh;
}
</style>
```

---

### Q7: Move button to right side of navbar
**Task**: Position button on right side instead of left

**Solution**:
```vue
<nav class="navbar">
  <span class="navbar-brand">Logo</span>
  <div class="ms-auto"> <!-- ms-auto pushes to right -->
    <button class="btn btn-primary">Logout</button>
  </div>
</nav>
```

---

## 2. Vue.js Coding (Notepad/In-App)

### Q1: Write v-if / v-else in notepad
**Task**: Open notepad and write Vue v-if/v-else syntax

**Solution**:
```vue
<template>
  <div>
    <p v-if="isLoggedIn">Welcome back!</p>
    <p v-else>Please log in</p>

    <!-- With v-else-if -->
    <div v-if="role === 'admin'">Admin Panel</div>
    <div v-else-if="role === 'user'">User Dashboard</div>
    <div v-else>Guest View</div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      isLoggedIn: true,
      role: 'admin'
    }
  }
}
</script>
```

---

### Q2: Write v-for loop in notepad
**Task**: Write code to display list of users using v-for

**Solution**:
```vue
<template>
  <div>
    <ul>
      <li v-for="user in users" :key="user.id">
        {{ user.name }} - {{ user.email }}
      </li>
    </ul>

    <!-- With index -->
    <div v-for="(lot, index) in parkingLots" :key="lot.id">
      {{ index + 1 }}. {{ lot.prime_location_name }}
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      users: [
        { id: 1, name: 'John', email: 'john@example.com' },
        { id: 2, name: 'Jane', email: 'jane@example.com' }
      ]
    }
  }
}
</script>
```

---

### Q3: Write a route in Vue Router
**Task**: Create a new route in notepad

**Solution**:
```javascript
// router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import Home from '../components/Home.vue'
import Dashboard from '../components/Dashboard.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/user/:id', // Dynamic route
    name: 'UserProfile',
    component: () => import('../components/UserProfile.vue') // Lazy loading
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
```

---

### Q4: Create a component with data and methods
**Task**: Write a complete Vue component

**Solution**:
```vue
<template>
  <div class="calculator">
    <input v-model="num1" type="number" placeholder="First number">
    <input v-model="num2" type="number" placeholder="Second number">
    <button @click="add">Add</button>
    <p>Result: {{ result }}</p>
  </div>
</template>

<script>
export default {
  name: 'Calculator',
  data() {
    return {
      num1: 0,
      num2: 0,
      result: 0
    }
  },
  methods: {
    add() {
      this.result = parseInt(this.num1) + parseInt(this.num2)
    }
  }
}
</script>
```

---

## 3. Backend API/Route Creation

### Q1: Write a "Hello World" route
**Task**: Create a simple Flask route that returns "Hello World"

**Solution**:
```python
from flask import jsonify

@app.route('/api/hello')
def hello():
    return jsonify({"message": "Hello World"}), 200

# With parameter
@app.route('/api/hello/<name>')
def hello_name(name):
    return jsonify({"message": f"Hello {name}"}), 200
```

---

### Q2: Create a route to add two numbers
**Task**: API endpoint that accepts two numbers and returns sum

**Solution**:
```python
from flask import request, jsonify

@app.route('/api/add', methods=['POST'])
def add_numbers():
    data = request.get_json()
    num1 = data.get('num1', 0)
    num2 = data.get('num2', 0)
    result = num1 + num2
    return jsonify({"result": result}), 200

# Or with query parameters
@app.route('/api/add')
def add_query():
    num1 = int(request.args.get('num1', 0))
    num2 = int(request.args.get('num2', 0))
    return jsonify({"result": num1 + num2}), 200
```

---

### Q3: Create login route with GET and POST
**Task**: Write login route handling both methods

**Solution**:
```python
from flask import request, jsonify
from backend.models.user import User

@app.route('/api/auth/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return jsonify({"message": "Send POST request to login"}), 200
    
    # POST request
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    # Find user
    user = User.query.filter_by(email=email).first()
    
    if user and user.check_password(password):
        return jsonify({
            "message": "Login successful",
            "user": user.to_dict()
        }), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401
```

---

### Q4: Find substring position in string (API)
**Task**: Create endpoint that finds where substring starts in parent string

**Solution**:
```python
from flask import request, jsonify

@app.route('/api/find-substring', methods=['POST'])
def find_substring():
    data = request.get_json()
    parent = data.get('parent_string', '')
    substring = data.get('substring', '')
    
    if substring in parent:
        start_index = parent.find(substring)
        end_index = start_index + len(substring) - 1
        return jsonify({
            "found": True,
            "start": start_index,
            "end": end_index
        }), 200
    else:
        return jsonify({"found": False}), 200

# Test: POST /api/find-substring
# Body: {"parent_string": "12abc12", "substring": "abc"}
# Response: {"found": true, "start": 2, "end": 4}
```

---

### Q5: Get all occupied parking spots
**Task**: Write route to fetch all occupied spots and all users

**Solution**:
```python
from flask import jsonify
from backend.models import User, ParkingSpot

@app.route('/api/occupied-spots')
def get_occupied_spots():
    # Get occupied spots
    occupied_spots = ParkingSpot.query.filter_by(status='O').all()
    
    # Get all users
    all_users = User.query.all()
    
    return jsonify({
        "occupied_spots": [spot.to_dict() for spot in occupied_spots],
        "users": [user.to_dict() for user in all_users]
    }), 200
```

---

### Q6: Get reservations from past X days
**Task**: Create API to get reservations made in last X days

**Solution**:
```python
from flask import request, jsonify
from datetime import datetime, timedelta
from backend.models import Reservation
from backend.utils.timezone_utils import get_ist_now

@app.route('/api/reservations/recent')
def get_recent_reservations():
    days = int(request.args.get('days', 7))
    cutoff_date = get_ist_now() - timedelta(days=days)
    
    reservations = Reservation.query.filter(
        Reservation.parking_timestamp >= cutoff_date
    ).all()
    
    return jsonify({
        "count": len(reservations),
        "reservations": [r.to_dict() for r in reservations]
    }), 200

# Usage: GET /api/reservations/recent?days=30
```

---

## 4. Database Modifications

### Q1: Add unique constraint to parking lot name (case insensitive)
**Task**: Ensure parking lot names are unique (case insensitive)

**Solution**:
```python
# In models/parking.py
from sqlalchemy import func

class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    
    id = db.Column(db.Integer, primary_key=True)
    prime_location_name = db.Column(db.String(100), nullable=False)
    # ... other fields
    
    # Add unique constraint on lowercase name
    __table_args__ = (
        db.UniqueConstraint(
            func.lower(prime_location_name),
            name='unique_lot_name_case_insensitive'
        ),
    )
```

**In API validation**:
```python
@app.route('/api/admin/parking-lots', methods=['POST'])
def create_lot():
    data = request.get_json()
    name = data.get('prime_location_name')
    
    # Check if name exists (case insensitive)
    existing = ParkingLot.query.filter(
        func.lower(ParkingLot.prime_location_name) == name.lower()
    ).first()
    
    if existing:
        return jsonify({"error": "Parking lot name already exists"}), 400
    
    # Create new lot...
```

---

### Q2: Add timestamp column to a model
**Task**: Add created_at or updated_at timestamp

**Solution**:
```python
from datetime import datetime
from backend.utils.timezone_utils import get_ist_now

class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    # ... existing fields
    
    # Add timestamp
    created_at = db.Column(db.DateTime, default=get_ist_now)
    updated_at = db.Column(db.DateTime, default=get_ist_now, onupdate=get_ist_now)
```

**After adding, run migration**:
```bash
flask db migrate -m "Add timestamps"
flask db upgrade
```

---

### Q3: Change database port or switch database
**Task**: Change from SQLite to PostgreSQL

**Solution**:
```python
# In config.py
import os

class BaseConfig:
    # OLD (SQLite)
    # SQLALCHEMY_DATABASE_URI = "sqlite:///instance/parking_app.db"
    
    # NEW (PostgreSQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://username:password@localhost:5432/parking_db"
    )
    
    # For MySQL
    # SQLALCHEMY_DATABASE_URI = "mysql://user:pass@localhost:3306/parking_db"
```

**Install driver**:
```bash
pip install psycopg2-binary  # For PostgreSQL
# OR
pip install pymysql  # For MySQL
```

---

## 5. Celery/Scheduling Changes

### Q1: Change Celery task schedule to 1 minute
**Task**: Modify scheduled task to run every 1 minute instead of daily

**Solution**:
```python
# In celery_beat.py
from celery.schedules import crontab

celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'tasks.send_daily_reminders',
        # OLD: 'schedule': crontab(hour=12, minute=30),
        
        # NEW: Every 1 minute
        'schedule': crontab(minute='*/1'),  # Every minute
    },
    'generate-monthly-reports': {
        'task': 'tasks.generate_monthly_reports',
        # Test: run every 5 minutes
        'schedule': crontab(minute='*/5'),
    }
}
```

**Crontab syntax quick reference**:
- `crontab(minute='*/1')` - Every 1 minute
- `crontab(minute='*/5')` - Every 5 minutes
- `crontab(minute=0, hour='*/1')` - Every hour
- `crontab(hour=18, minute=0)` - Daily at 6:00 PM
- `crontab(day_of_week=1, hour=9, minute=0)` - Every Monday at 9 AM

---

### Q2: Change task priority (daily reminder vs monthly report)
**Task**: Make daily reminder execute before monthly report

**Solution**:
```python
# In tasks.py
from backend.celery_app import celery

@celery.task(name="tasks.send_daily_reminders", priority=10)  # Higher priority
def send_daily_reminders():
    # ... task code

@celery.task(name="tasks.generate_monthly_reports", priority=5)  # Lower priority
def generate_monthly_reports():
    # ... task code
```

**Note**: Redis doesn't support priority by default. For true priority queues, you need RabbitMQ or configure multiple queues.

---

## 6. Validation Implementation

### Q1: Password length validation (8-20 characters, at least one number)
**Task**: Add frontend AND backend validation for password

**Frontend (Vue.js)**:
```vue
<template>
  <div>
    <label>Password</label>
    <input 
      type="password" 
      v-model="password" 
      @input="validatePassword"
      :class="{'is-invalid': !isPasswordValid && password.length > 0}"
    >
    <div v-if="!isPasswordValid && password.length > 0" class="invalid-feedback">
      Password must be 8-20 characters and contain at least one number
    </div>
    <button :disabled="!isPasswordValid">Submit</button>
  </div>
</template>

<script>
export default {
  data() {
    return {
      password: '',
      isPasswordValid: false
    }
  },
  methods: {
    validatePassword() {
      const hasNumber = /\d/.test(this.password)
      const validLength = this.password.length >= 8 && this.password.length <= 20
      this.isPasswordValid = hasNumber && validLength
    }
  }
}
</script>
```

**Backend (Flask)**:
```python
import re

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    password = data.get('password', '')
    
    # Validate password
    if len(password) < 8 or len(password) > 20:
        return jsonify({"error": "Password must be 8-20 characters"}), 400
    
    if not re.search(r'\d', password):
        return jsonify({"error": "Password must contain at least one number"}), 400
    
    # Continue with registration...
```

---

### Q2: Prevent negative pricing/seats
**Task**: Add validation to ensure price and seats are positive

**Backend**:
```python
@app.route('/api/admin/parking-lots', methods=['POST'])
def create_lot():
    data = request.get_json()
    price = data.get('price', 0)
    num_spots = data.get('number_of_spots', 0)
    
    # Validation
    if price <= 0:
        return jsonify({"error": "Price must be greater than 0"}), 400
    
    if num_spots <= 0:
        return jsonify({"error": "Number of spots must be greater than 0"}), 400
    
    # Create lot...
```

**Frontend**:
```vue
<input 
  type="number" 
  v-model.number="price" 
  min="1" 
  step="0.01"
  required
>
```

---

### Q3: Email format validation
**Task**: Ensure email is valid format

**Frontend**:
```vue
<input 
  type="email" 
  v-model="email" 
  pattern="[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$"
  required
>
```

**Backend**:
```python
import re

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.route('/api/auth/register', methods=['POST'])
def register():
    email = request.get_json().get('email', '')
    
    if not is_valid_email(email):
        return jsonify({"error": "Invalid email format"}), 400
```

---

## 7. Feature Additions

### Q1: Add "Export All Venues" CSV button
**Task**: Create button to export all parking lots to single CSV

**Backend**:
```python
import csv
import io
from flask import send_file
from backend.models import ParkingLot

@app.route('/api/admin/export-all-lots')
def export_all_lots():
    lots = ParkingLot.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['ID', 'Name', 'Price', 'Address', 'Pin Code', 'Total Spots', 'Available', 'Occupied'])
    
    # Data
    for lot in lots:
        writer.writerow([
            lot.id,
            lot.prime_location_name,
            lot.price,
            lot.address,
            lot.pin_code,
            lot.number_of_spots,
            lot.count_available_spots(),
            lot.count_occupied_spots()
        ])
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name='all_parking_lots.csv'
    )
```

**Frontend**:
```vue
<button @click="exportAll" class="btn btn-success">
  <i class="fas fa-download"></i> Export All Venues
</button>

<script>
methods: {
  async exportAll() {
    const response = await this.$http.get('/api/admin/export-all-lots', {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'all_parking_lots.csv')
    document.body.appendChild(link)
    link.click()
  }
}
</script>
```

---

### Q2: Display total current bookings
**Task**: Show count of active reservations

**Backend**:
```python
@app.route('/api/admin/stats')
def get_stats():
    active_bookings = Reservation.query.filter_by(is_active=True).count()
    
    return jsonify({
        "active_bookings": active_bookings,
        "total_lots": ParkingLot.query.count(),
        "total_users": User.query.filter_by(is_admin=False).count()
    }), 200
```

**Frontend**:
```vue
<template>
  <div class="stats">
    <div class="card">
      <h3>{{ stats.active_bookings }}</h3>
      <p>Active Bookings</p>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      stats: { active_bookings: 0 }
    }
  },
  async mounted() {
    const response = await this.$http.get('/api/admin/stats')
    this.stats = response.data
  }
}
</script>
```

---

### Q3: Show number of days remaining for book access
**Task**: Calculate and display days left

**In Vue component**:
```vue
<template>
  <div>
    <span v-if="daysRemaining > 0">
      {{ daysRemaining }} days remaining
    </span>
    <span v-else class="text-danger">
      Access expired
    </span>
  </div>
</template>

<script>
export default {
  data() {
    return {
      expiryDate: '2024-12-31'
    }
  },
  computed: {
    daysRemaining() {
      const today = new Date()
      const expiry = new Date(this.expiryDate)
      const diffTime = expiry - today
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
      return diffDays
    }
  }
}
</script>
```

---

## 8. Bug Fixes & Logic Changes

### Q1: Calculate parking cost hourly (not per second)
**Task**: Change cost calculation to charge full hour even for partial hours

**Original logic in `models/parking.py`**:
```python
def calculate_cost(self):
    if self.leaving_timestamp and self.parking_timestamp:
        time_diff = self.leaving_timestamp - self.parking_timestamp
        hours_spent = time_diff.total_seconds() / 3600
        
        # OLD: Charges per second
        # return round(hours_spent * lot.price, 2)
        
        # NEW: Charge full hour (ceiling)
        import math
        hours_to_charge = math.ceil(hours_spent)  # Rounds up
        
        spot = ParkingSpot.query.get(self.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        return round(hours_to_charge * lot.price, 2)
    return 0
```

---

### Q2: Prevent booking if vehicle already has active booking
**Task**: Check if vehicle number already has active reservation

**Solution**:
```python
@app.route('/api/user/reservations', methods=['POST'])
def create_reservation():
    data = request.get_json()
    user_id = current_user.id
    vehicle_number = data.get('vehicle_number')
    spot_id = data.get('spot_id')
    
    # Check if vehicle already has active booking
    existing = Reservation.query.filter_by(
        vehicle_number=vehicle_number,
        is_active=True
    ).first()
    
    if existing:
        return jsonify({
            "error": f"Vehicle {vehicle_number} already has an active booking"
        }), 400
    
    # Check if spot is available
    spot = ParkingSpot.query.get(spot_id)
    if spot.status != 'A':
        return jsonify({"error": "Spot not available"}), 400
    
    # Create reservation...
```

---

### Q3: Prevent deleting lot/venue with active bookings
**Task**: Don't allow deletion if bookings exist

**Solution**:
```python
@app.route('/api/admin/parking-lots/<int:lot_id>', methods=['DELETE'])
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    
    # Check for active bookings in any spot of this lot
    active_bookings = db.session.query(Reservation).join(ParkingSpot).filter(
        ParkingSpot.lot_id == lot_id,
        Reservation.is_active == True
    ).count()
    
    if active_bookings > 0:
        return jsonify({
            "error": f"Cannot delete lot. {active_bookings} active booking(s) exist."
        }), 400
    
    # Safe to delete
    db.session.delete(lot)
    db.session.commit()
    return jsonify({"message": "Lot deleted successfully"}), 200
```

---

## 9. Quick Practice Exercises

### Exercise 1: Create a "Search" Feature
**Task**: Add search functionality for parking lots by name

```python
# Backend
@app.route('/api/search/parking-lots')
def search_lots():
    query = request.args.get('q', '')
    
    results = ParkingLot.query.filter(
        ParkingLot.prime_location_name.ilike(f'%{query}%')
    ).all()
    
    return jsonify([lot.to_dict() for lot in results]), 200
```

```vue
<!-- Frontend -->
<template>
  <div>
    <input v-model="searchQuery" @input="search" placeholder="Search lots...">
    <div v-for="lot in searchResults" :key="lot.id">
      {{ lot.prime_location_name }}
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      searchQuery: '',
      searchResults: []
    }
  },
methods: {
    async search() {
      if (this.searchQuery.length > 0) {
        const response = await this.$http.get(`/api/search/parking-lots?q=${this.searchQuery}`)
        this.searchResults = response.data
      }
    }
  }
}
</script>
```

---

### Exercise 2: Add a "Favorite" Feature
**Task**: Allow users to mark parking lots as favorites

```python
# Add to models
class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    created_at = db.Column(db.DateTime, default=get_ist_now)

# API
@app.route('/api/user/favorites/<int:lot_id>', methods=['POST'])
def add_favorite(lot_id):
    user_id = current_user.id
    
    # Check if already favorited
    existing = Favorite.query.filter_by(user_id=user_id, lot_id=lot_id).first()
    if existing:
        return jsonify({"error": "Already favorited"}), 400
    
    favorite = Favorite(user_id=user_id, lot_id=lot_id)
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({"message": "Added to favorites"}), 201
```

---

### Exercise 3: Show occupied spot with vehicle number
**Task**: Display vehicle number on occupied spots

```python
# Modify ParkingSpot.to_dict()
class ParkingSpot(db.Model):
    # ... existing code
    
    def to_dict(self):
        result = {
            'id': self.id,
            'lot_id': self.lot_id,
            'spot_number': self.spot_number,
            'status': self.status,
        }
        
        # If occupied, include vehicle info
        if self.status == 'O':
            active_reservation = Reservation.query.filter_by(
                spot_id=self.id,
                is_active=True
            ).first()
            
            if active_reservation:
                result['vehicle_number'] = active_reservation.vehicle_number
        
        return result
```

---

## 💡 Pro Tips for Coding Questions

### 1. **Frontend Changes**
- Know Bootstrap classes: `bg-primary`, `text-center`, `d-flex`, `justify-content-center`
- Know basic CSS: `background-color`, `color`, `position`, `display`
- Practice changing styles both inline and in `<style>` section

### 2. **Backend Routes**
- Always use proper HTTP methods (GET, POST, PUT, DELETE)
- Return proper status codes (200, 201, 400, 401, 404, 500)
- Use `request.get_json()` for POST data
- Use `request.args.get()` for query parameters

### 3. **Database Queries**
- Know basic SQLAlchemy queries: `query.all()`, `query.filter_by()`, `query.get()`
- Use `func.lower()` for case-insensitive searches
- Remember to `db.session.commit()` after changes

### 4. **Vue.js**
- Practice v-if, v-for, v-model, v-bind, @click
- Know how to use computed properties and methods
- Understand component lifecycle (mounted, created)

### 5. **General**
- **Test immediately** after making changes
- **Ask for clarification** if requirement is unclear
- **Think before coding** - plan your approach
- **Use appropriate variable names** - don't use `x`, `y`, `temp`

---

## 🎯 Common Mistakes to Avoid

❌ Forgetting to import modules  
❌ Not committing database changes (`db.session.commit()`)  
❌ Using wrong HTTP method  
❌ Forgetting `:key` in v-for loops  
❌ Not returning proper status codes  
❌ Not validating user input  
❌ Hardcoding values instead of using variables  
❌ Not testing the change before showing to proctor  

---

## 📝 Quick Command Reference

```bash
# Backend
python -m backend.app

# Celery
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo
celery -A backend.celery_beat.celery beat --loglevel=info

# Frontend
cd frontend
npm run dev

# Redis
redis-server

# Database migration (after model changes)
flask db migrate -m "Description"
flask db upgrade
```

---

## 🏆 Practice Strategy

1. **Day 1-2**: Practice all frontend styling changes
2. **Day 3-4**: Practice writing routes and APIs
3. **Day 5-6**: Practice database queries and modifications
4. **Day 7**: Practice combined tasks (frontend + backend)

**Practice method**:
1. Read the question
2. Think about the approach (don't jump to coding)
3. Write the code
4. Test it
5. Fix any errors
6. Explain what you did

---

Good luck! Remember: **Think → Code → Test → Explain** 🚀

