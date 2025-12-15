# MAD 2 Viva Guide - Part 3
## Security, HTTP Methods & Project-Specific

---

## Security & Authentication

### Q: What's the difference between authentication and authorization?
**Answer**: 
- **Authentication**: Verifying WHO a user is (login with username/password)
- **Authorization**: Determining WHAT a user is allowed to do (checking permissions/roles)

**Example**:
- Authentication: "Are you really John Smith?" → Login
- Authorization: "Can John Smith access the admin panel?" → Role check

**In your project**: 
- **Authentication**: Users log in with email/password in `auth_routes.py`
- **Authorization**: Checking if user `is_admin` to access admin routes

---

### Q: What is RBAC (Role-Based Access Control)?
**Answer**: RBAC is a method of restricting system access based on the roles assigned to users. Users are assigned roles (like "admin", "user", "moderator"), and each role has specific permissions.

**In your project**: You have two roles:
1. **Admin** (`is_admin=True`): Can manage parking lots
2. **User** (`is_admin=False`): Can make reservations

The role is stored in the `users` table (see `user.py` line 16):
```python
is_admin = db.Column(db.Boolean, default=False)
```

---

### Q: What is token-based authentication? What is JWT?
**Answer**: 
- **Token-based authentication**: The server issues a token after login, and the client sends this token with each request to prove identity (instead of sending username/password every time)

- **JWT (JSON Web Token)**: A specific type of token that contains user information encoded in JSON format. It has three parts: Header, Payload, Signature.

**Benefits**:
- Stateless (no need to store sessions on server)
- Can be used across different domains
- More scalable

**In your project**: You're using **session-based authentication** with Flask-Login, not JWT. However, many MAD projects use JWT via libraries like PyJWT or flask-jwt-extended.

---

### Q: What's the difference between session-based and token-based authentication?
**Answer**: 

| Feature | Session-Based | Token-Based |
|---------|---------------|-------------|
| Storage | Server stores session, client gets session ID cookie | Server doesn't store anything, client gets token |
| Scalability | Less scalable (sessions stored on server) | More scalable (stateless) |
| Cross-domain | Difficult | Easy |
| Example | Flask-Login | JWT |

**In your project**: You use **session-based** authentication with Flask-Login (see `app.py` lines 89-97).

---

### Q: How do you hash passwords? What hashing algorithm do you use?
**Answer**: Password hashing converts a password into a fixed-length string that cannot be reversed (one-way function). This protects passwords even if the database is compromised.

**In your project**: You use Werkzeug's password hashing (from `user.py` lines 22-26):
```python
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, password):
    self.password_hash = generate_password_hash(password)
    
def check_password(self, password):
    return check_password_hash(self.password_hash, password)
```

**Algorithm**: Werkzeug uses **PBKDF2** with SHA-256 by default.

---

### Q: What is SHA-256? Can it be decrypted?
**Answer**: SHA-256 (Secure Hash Algorithm 256-bit) is a cryptographic hash function that produces a fixed 256-bit (32-byte) hash value.

**Properties**:
- One-way function (cannot be reversed/decrypted)
- Same input always produces same output
- Even tiny change in input completely changes output
- Computationally infeasible to find two inputs with same hash

**Can it be decrypted?** NO. Hash functions are one-way. However, they can be attacked using:
- **Rainbow tables**: Precomputed hash tables
- **Brute force**: Trying many passwords

**Protection**: Use salt (random data added to password before hashing), which Werkzeug does automatically.

---

### Q: What is a rainbow table?
**Answer**: A rainbow table is a precomputed table mapping common passwords to their hash values. Attackers use them to quickly reverse hashes without brute-forcing.

**Example**:
```
Password | MD5 Hash
---------|----------
password | 5f4dcc3b5aa765d61d8327deb882cf99
123456   | e10adc3949ba59abbe56e057f20f883e
```

**Defense**: Use **salt** (random data added to each password before hashing), making rainbow tables useless.

---

### Q: What is SQL injection? How do you prevent it?
**Answer**: SQL injection is a security vulnerability where an attacker injects malicious SQL code into user input to manipulate database queries.

**Example attack**:
```python
# Vulnerable code
email = request.form['email']
query = f"SELECT * FROM users WHERE email = '{email}'"
# Attacker enters: ' OR '1'='1
# Final query: SELECT * FROM users WHERE email = '' OR '1'='1'
# This returns ALL users!
```

**Prevention**: 
1. **Use ORM** (like SQLAlchemy) - it automatically escapes inputs
2. **Parameterized queries**

**In your project**: You're SAFE because you use SQLAlchemy ORM, which prevents SQL injection by default.

---

### Q: What is a Man-in-the-Middle attack?
**Answer**: An attack where the attacker intercepts communication between two parties (e.g., your browser and the server) to steal or modify data.

**Prevention**:
- Use HTTPS (encrypts data in transit)
- Certificate pinning
- Don't use public WiFi for sensitive operations

**In your project**: In development, you use HTTP. For production, you'd use HTTPS.

---

### Q: What is CSRF (Cross-Site Request Forgery)?
**Answer**: An attack where a malicious website tricks a user's browser into making unwanted requests to another site where the user is authenticated.

**Example**: You're logged into your bank. A malicious site you visit triggers a request to transfer money from your bank account.

**Prevention**: Use CSRF tokens (random values that validate the request came from your own site).

**In your project**: If you use Flask-WTF (version 1.2.1 in requirements.txt), it provides built-in CSRF protection.

---

### Q: What is XSS (Cross-Site Scripting)?
**Answer**: An attack where malicious JavaScript is injected into a web page viewed by other users.

**Example**: User posts `<script>alert('hacked')</script>` in a comment field, and it executes for everyone viewing the page.

**Prevention**:
- Escape user input when displaying
- Use Content Security Policy (CSP) headers
- Vue.js automatically escapes content in templates

**In your project**: Vue.js provides automatic XSS protection by escaping content in `{{ }}` expressions.

---

### Q: What is the difference between security and privacy?
**Answer**: 
- **Security**: Protecting data from unauthorized access or attacks (encryption, firewalls, authentication)
- **Privacy**: Controlling what data is collected and how it's used (user consent, data minimization)

**Example**: 
- Security: Encrypting passwords
- Privacy: Not collecting unnecessary user data, providing opt-out options

---

## HTTP Methods & REST API

### Q: What are HTTP methods? What are GET, POST, PUT, PATCH, DELETE?
**Answer**: HTTP methods (also called verbs) define the type of operation to perform on a resource.

- **GET**: Retrieve data (should not modify data)
- **POST**: Create new resource
- **PUT**: Update entire resource (replace)
- **PATCH**: Update part of resource (partial update)
- **DELETE**: Delete resource

**In your project**: You use these in your API routes. For example:
- GET `/api/user/parking-lots` - Get all parking lots
- POST `/api/auth/login` - Login (create session)
- PUT `/api/admin/parking-lots/<id>` - Update entire parking lot
- DELETE `/api/admin/parking-lots/<id>` - Delete parking lot

---

### Q: What's the difference between POST and PUT?
**Answer**: 
- **POST**: Create a new resource. Calling multiple times creates multiple resources.
  - Example: `POST /api/parking-lots` - Create a new parking lot
  
- **PUT**: Update/replace an existing resource. Calling multiple times with same data has same effect (idempotent).
  - Example: `PUT /api/parking-lots/1` - Update parking lot with ID 1

**Idempotence**: PUT is idempotent (same request = same result), POST is not.

---

### Q: What's the difference between PUT and PATCH?
**Answer**: 
- **PUT**: Replace entire resource (must send all fields)
- **PATCH**: Update specific fields (send only changed fields)

**Example**:
```javascript
// PUT - must send all fields
PUT /api/parking-lots/1
{ "name": "New Name", "price": 50, "address": "...", "pin_code": "..." }

// PATCH - send only changed fields
PATCH /api/parking-lots/1
{ "price": 50 }
```

---

### Q: Can you use POST instead of PUT?
**Answer**: Technically yes, but it's not good practice. REST API conventions recommend:
- POST for creating
- PUT for updating

Using POST for updates breaks REST principles and can confuse API consumers.

---

### Q: What are HTTP status codes? What's the difference between 400, 401, 403, 404?
**Answer**: HTTP status codes indicate the result of an HTTP request.

**Common codes**:
- **200 OK**: Success
- **201 Created**: Resource created successfully
- **400 Bad Request**: Invalid request data (e.g., validation error)
- **401 Unauthorized**: Authentication required (not logged in)
- **403 Forbidden**: Logged in but don't have permission
- **404 Not Found**: Resource doesn't exist
- **500 Internal Server Error**: Server error

**In your project**: Your API routes return these codes. Example:
```python
return jsonify({"error": "Invalid credentials"}), 401
```

---

### Q: What is a RESTful API?
**Answer**: REST (Representational State Transfer) is an architectural style for designing web APIs. A RESTful API follows these principles:

1. **Stateless**: Each request is independent
2. **Resource-based**: URLs represent resources (nouns, not verbs)
3. **HTTP methods**: Use GET, POST, PUT, DELETE appropriately
4. **JSON/XML**: Standard data formats

**Example**:
- Good: `GET /api/users/1` (resource-based)
- Bad: `GET /api/getUser?id=1` (verb-based)

**In your project**: Your API follows REST principles (see `routes/api_routes.py`).

---

## General Web Development

### Q: What is Node.js? Do you use it?
**Answer**: Node.js is a JavaScript runtime that allows you to run JavaScript on the server (outside the browser). It's built on Chrome's V8 JavaScript engine.

**In your project**: You use Node.js for the frontend build process. You need it to run `npm` commands:
```bash
npm install  # Install dependencies
npm run dev  # Run Vite development server
```

But your backend is Python Flask, not Node.js.

---

### Q: What is npm? What is package.json?
**Answer**: 
- **npm (Node Package Manager)**: A package manager for JavaScript. It's the default package manager for Node.js.
- **package.json**: Configuration file that lists project dependencies and scripts.

**In your project**: Your `frontend/package.json` lists:
- Dependencies: Vue, Vue Router, Axios, Bootstrap, Chart.js
- Scripts: `dev`, `build`, `preview`

---

### Q: What is Vite?
**Answer**: Vite is a modern frontend build tool that's faster than traditional bundlers like Webpack. It provides:
- Super fast Hot Module Replacement (HMR)
- Optimized production builds
- Out-of-the-box support for Vue, React, etc.

**In your project**: You use Vite (version 7.2.2) instead of Vue CLI. Configuration is in `vite.config.js`.

---

### Q: What is Bootstrap? Why use it?
**Answer**: Bootstrap is a popular CSS framework that provides pre-built components and a responsive grid system.

**Benefits**:
- Responsive by default
- Consistent design
- Saves development time
- Cross-browser compatible

**In your project**: You use Bootstrap 5.3.0 (from `package.json`). Examples in `Login.vue`:
- `card`, `card-header`, `card-body` - Card components
- `btn btn-primary` - Button styling
- `form-control` - Input styling
- `row`, `col-md-6` - Grid layout

---

### Q: What is Chart.js? How do you use it?
**Answer**: Chart.js is a JavaScript library for creating responsive, animated charts and graphs.

**In your project**: You use Chart.js 4.3.0 and vue-chartjs 5.2.0 (from `package.json`) to display:
- Parking usage analytics
- Revenue charts
- Occupancy graphs

---

### Q: What is localStorage vs sessionStorage vs cookies?
**Answer**: Three ways to store data in the browser:

| Feature | localStorage | sessionStorage | Cookies |
|---------|--------------|----------------|---------|
| Lifetime | Permanent (until cleared) | Current tab session | Can set expiration |
| Storage size | ~5-10MB | ~5-10MB | ~4KB |
| Sent to server | No | No | Yes (with every request) |
| Accessible from | JavaScript | JavaScript | JavaScript & Server |

**In your project**: You likely use cookies for session management (Flask-Login).

---

### Q: What is horizontal vs vertical scaling?
**Answer**: 
- **Vertical Scaling (Scale Up)**: Add more power to existing server (more CPU, RAM)
  - Pros: Simple, no code changes
  - Cons: Limited by hardware, single point of failure

- **Horizontal Scaling (Scale Out)**: Add more servers
  - Pros: Unlimited scaling, redundancy
  - Cons: Complex (load balancing, distributed systems)

**Example**: 
- Vertical: Upgrade from 8GB RAM to 32GB RAM
- Horizontal: Add 3 more servers, use load balancer

---

### Q: What is Git? What is version control?
**Answer**: 
- **Version Control**: System that tracks changes to files over time, allowing you to recall specific versions
- **Git**: The most popular distributed version control system

**Benefits**:
- Track changes (who, what, when)
- Collaborate with others
- Revert to previous versions
- Work on features in separate branches

**In your project**: You have a `.git` folder, indicating Git is used for version control.

---

## Project-Specific Questions

### Q: What is the project architecture you've used?
**Answer**: The project uses a **client-server architecture** with separation of concerns:

**Frontend (Client)**:
- Vue.js 3 Single Page Application
- Runs on port 5173 (Vite)
- Communicates with backend via REST API

**Backend (Server)**:
- Flask REST API
- Runs on port 5000
- SQLite database
- Redis for caching and Celery broker

**Background Workers**:
- Celery worker for async tasks
- Celery beat for scheduled tasks

---

### Q: Explain your database models and relationships.
**Answer**: You have 4 main models in `backend/models/`:

1. **User** (`user.py`):
   - Fields: id, name, email, password_hash, address, pin_code, is_admin
   - Relationship: One user → many reservations

2. **ParkingLot** (`parking.py`):
   - Fields: id, prime_location_name, price, address, pin_code, number_of_spots
   - Relationship: One parking lot → many parking spots
   - Cascade: Deleting a lot deletes its spots

3. **ParkingSpot** (`parking.py`):
   - Fields: id, lot_id (FK), spot_number, status ('A' or 'O')
   - Relationships:
     - Many spots → one parking lot
     - One spot → many reservations
   - Cascade: Deleting a spot deletes its reservations

4. **Reservation** (`parking.py`):
   - Fields: id, spot_id (FK), user_id (FK), vehicle_number, parking_timestamp, leaving_timestamp, parking_cost, is_active, is_paid
   - Relationships:
     - Many reservations → one user
     - Many reservations → one parking spot

---

### Q: How does the parking cost calculation work?
**Answer**: In `parking.py`, the `Reservation` model has a `calculate_cost()` method (lines 93-111):

```python
def calculate_cost(self):
    if self.leaving_timestamp and self.parking_timestamp:
        # Calculate hours spent
        time_diff = self.leaving_timestamp - self.parking_timestamp
        hours_spent = time_diff.total_seconds() / 3600
        
        # Minimum 1 hour charge
        if hours_spent < 1:
            hours_spent = 1
        
        # Get hourly rate from parking lot
        spot = ParkingSpot.query.get(self.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        
        # Calculate: hours * hourly_rate
        return round(hours_spent * lot.price, 2)
    return 0
```

**Logic**: 
1. Calculate time parked in hours
2. Minimum charge is 1 hour
3. Multiply hours by lot's hourly rate
4. Round to 2 decimal places

---

### Q: How do the Celery scheduled tasks work?
**Answer**: In `tasks.py`:

**1. Daily Reminders** (line 41):
- Runs daily at configured time
- Finds inactive users (no reservations in 7 days)
- Sends reminder via Google Chat webhook
- Also notifies about new parking lots

**2. Monthly Reports** (line 99):
- Runs monthly
- Generates HTML report for each user
- Includes: total reservations, hours parked, total cost
- Sends via email (Flask-Mail)

**3. CSV Export** (line 126):
- Triggered manually (not scheduled)
- Exports user's parking history to CSV file
- Saves in `exports/` folder

---

### Q: What validation have you implemented?
**Answer**: 
**Backend validations** (should be in API routes):
- Email uniqueness (database constraint)
- Required fields (nullable=False in models)
- Data types (Integer, String, Boolean)

**Frontend validations** (in Vue components):
- Required fields (`required` attribute)
- Email format (`type="email"`)
- Form validation before submission

---

### Q: How would you scale this application to 10,000+ users?
**Answer**: 

**Database**:
- Migrate from SQLite to PostgreSQL (better for production)
- Add database indexes on frequently queried fields
- Use database connection pooling

**Caching**:
- Cache frequently accessed data (parking lots, spot availability)
- Use Redis cache for API responses
- Implement cache invalidation strategy

**Backend**:
- Deploy multiple Flask application servers
- Use load balancer (Nginx, HAProxy)
- Use production WSGI server (Gunicorn)
- Move static files to CDN

**Celery**:
- Add more Celery workers
- Use message queue clustering

**Frontend**:
- Implement code splitting for faster load times
- Use CDN for static assets
- Enable browser caching
- Implement pagination for large lists

---

### Q: What features could you add to improve the application?
**Answer**: 

**Core Features**:
- Real-time availability updates (WebSockets)
- Booking cancellation and refunds
- Multiple vehicle support per user
- Parking spot reservations (book in advance)
- QR code for entry/exit
- Mobile app (PWA or native)

**Analytics**:
- Peak usage times
- Revenue forecasting
- User behavior analytics

**User Experience**:
- Search and filters (by location, price)
- Favorite parking lots
- Push notifications
- Payment gateway integration (Razorpay, Stripe)
- Reviews and ratings

**Admin**:
- Revenue reports
- Occupancy heatmaps
- User management
- Dynamic pricing

---

### Q: What is lazy loading? How would you implement it in Vue?
**Answer**: Lazy loading loads components only when needed.

**Implementation**:
```javascript
// router/index.js
const routes = [
  {
    path: '/user/dashboard',
    component: () => import('../components/UserDashboard.vue')  // Lazy loaded
  }
]
```

**Benefits**:
- Faster initial page load
- Smaller JavaScript bundle
- Better performance

---

### Q: Explain the flow of a user making a parking reservation.
**Answer**: 

**Frontend (Vue.js)**:
1. User logs in → receives session/token
2. Views available parking lots → GET `/api/user/parking-lots`
3. Selects a spot → sends reservation data
4. POST `/api/user/reservations` with:
   - spot_id
   - vehicle_number
   - parking_timestamp

**Backend (Flask)**:
1. Validates user is authenticated
2. Checks if spot is available (status='A')
3. Creates Reservation record
4. Updates ParkingSpot status to 'O' (occupied)
5. Returns success response

**Database**:
1. INSERT into reservations table
2. UPDATE parking_spots SET status='O'

**When leaving**:
1. User clicks "Leave" → PUT `/api/user/reservations/<id>/complete`
2. Backend calculates cost using `calculate_cost()`
3. Updates reservation (leaving_timestamp, parking_cost, is_active=False)
4. Updates spot status to 'A' (available)
5. Redirects to payment

---

### Q: How is the admin created?
**Answer**: In `user.py`, there's a `create_admin_user()` function (lines 42-64):

```python
def create_admin_user():
    # Check if admin already exists
    existing_admin = User.query.filter_by(email='admin@parking.com').first()
    if existing_admin:
        return existing_admin
    
    # Create new admin
    admin = User(
        name='Admin',
        email='admin@parking.com',
        address='Admin Office',
        pin_code='000000',
        is_admin=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    return admin
```

This is called in `app.py` (line 113) when the application starts:
```python
with app.app_context():
    db.create_all()
    create_admin_user()
```

**Credentials**:
- Email: `admin@parking.com`
- Password: `admin123`

---

### Q: What libraries/frameworks have you used?
**Answer**: 

**Backend**:
- Flask 2.3.3 - Web framework
- Flask-SQLAlchemy 3.1.1 - ORM
- Flask-Login 0.6.2 - Session management
- Flask-CORS 4.0.0 - Cross-origin requests
- Flask-Caching 2.1.0 - Caching
- Flask-Mail 0.9.1 - Email sending
- Celery 5.3.4 - Background tasks
- Redis 4.6.0 - Cache and broker
- Werkzeug 2.3.7 - Security utilities

**Frontend**:
- Vue.js 3.5.24 - Framework
- Vue Router 4.2.4 - Routing
- Axios 1.4.0 - HTTP client
- Bootstrap 5.3.0 - CSS framework
- Chart.js 4.3.0 - Charts
- Vite 7.2.2 - Build tool

---

### Q: What did you learn from MAD 1 to MAD 2?
**Answer**: 

**MAD 1**:
- Used Jinja2 templates (server-side rendering)
- Multi-page application
- Simpler architecture
- Flask-only approach

**MAD 2 improvements**:
- **Separation of concerns**: Frontend (Vue) and Backend (Flask API) separated
- **Better UX**: Single Page Application, no page reloads
- **Async operations**: Background jobs with Celery
- **Caching**: Redis for performance
- **Modern stack**: Vue.js, Vite, REST API
- **Better code organization**: Components, blueprints
- **Real-world practices**: API-based architecture

---

## Quick Reference - Common Commands

### Running the Application

```bash
# 1. Activate virtual environment
.\venv\Scripts\activate

# 2. Start Redis (in separate terminal)
redis-server

# 3. Start Flask backend
python -m backend.app

# 4. Start Celery worker (in separate terminal)
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo

# 5. Start Celery beat (in separate terminal)  
celery -A backend.celery_beat.celery beat --loglevel=info

# 6. Start Vue frontend (in frontend folder)
cd frontend
npm run dev
```

### Testing Endpoints
```bash
# Using curl
curl http://localhost:5000/api/user/parking-lots

# Or use Postman/Thunder Client in VS Code
```

---

## Final Tips for Viva

1. **Know your project inside out**: Be able to explain any file or function
2. **Practice explaining**: Verbally explain your code flow to yourself
3. **Have code open**: Be ready to navigate to specific files quickly
4. **Test everything**: Make sure all features work before viva
5. **Understand basics**: Don't just memorize, understand the concepts
6. **Prepare for follow-ups**: Every answer might lead to a deeper question
7. **Be honest**: If you don't know something, say so (better than making things up)
8. **Speak clearly**: Use full forms, explain abbreviations
9. **Show enthusiasm**: Show that you enjoyed building the project
10. **Demonstrate first**: Show your project working before explaining code

**Common mistakes to avoid**:
- Not running Redis before Celery
- Not activating virtual environment
- Forgetting to run migrations after model changes
- Not clearing cache when testing changes
- Mixing up lifecycle hooks
- Confusing authentication with authorization

---

## Good luck with your viva! 🚀

Remember: The proctor wants to see that you understand what you built, not just that you can code it. Be confident, be clear, and be honest!

