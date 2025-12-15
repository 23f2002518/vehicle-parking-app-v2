# MAD 2 Viva - Quick Reference Cheat Sheet

## 🔥 Most Frequently Asked Questions

### Your Project Basics
- **Project**: Vehicle Parking Management System
- **Frontend**: Vue.js 3.5.24 with Vite, runs on port 5173
- **Backend**: Flask 2.3.3, runs on port 5000
- **Database**: SQLite with SQLAlchemy ORM
- **Caching**: Redis (also used as Celery broker)
- **Background Jobs**: Celery 5.3.4 (worker + beat)
- **Admin credentials**: admin@parking.com / admin123

---

## Vue.js (Frontend)

**Full forms**:
- SPA = Single Page Application
- DOM = Document Object Model
- CDN = Content Delivery Network
- CLI = Command Line Interface

**Quick Answers**:
- **What is Vue?** Progressive JavaScript framework for building UIs
- **Vue CLI vs CDN?** CLI for full dev environment with .vue files. CDN for simple script tag. You use **Vite** (modern alternative to CLI).
- **v-if vs v-show?** v-if removes from DOM, v-show toggles CSS display
- **v-model?** Two-way data binding for form inputs
- **v-bind (:)?** One-way binding from data to DOM
- **v-for?** Loop and render list of items
- **Lifecycle hooks?** beforeCreate, created, beforeMount, mounted, beforeUpdate, updated, beforeUnmount, unmounted
- **Vue Router?** Navigation library for SPAs
- **Props?** Pass data from parent to child component
- **Slots?** Pass template content from parent to child
- **SPA?** Single page that updates dynamically without full reload
- **Lazy loading?** Load components only when needed
- **Async/Await?** Makes asynchronous code look synchronous

**Your usage**:
- Using v-if in Login.vue for loading spinner
- Using v-model for form inputs
- Using :disabled binding in button
- Using $router.push() for navigation
- Using $emit for child-to-parent communication

---

## Flask (Backend)

**Full forms**:
- API = Application Programming Interface
- REST = Representational State Transfer
- WSGI = Web Server Gateway Interface
- SMTP = Simple Mail Transfer Protocol
- MVC = Model-View-Controller

**Quick Answers**:
- **What is Flask?** Lightweight Python web framework
- **Blueprints?** Organize Flask app into modular components
- **jsonify?** Convert Python dict/list to JSON response
- **Virtual environment?** Isolated Python environment for project dependencies
- **CORS?** Cross-Origin Resource Sharing - allows frontend to call backend API
- **Decorators?** Modify/enhance functions (e.g., @app.route, @login_required)

**Your blueprints**:
1. auth_bp → /api/auth
2. admin_bp → /api/admin
3. user_bp → /api/user
4. api_bp → /api

---

## Database & SQLAlchemy

**Full forms**:
- ORM = Object-Relational Mapping
- SQL = Structured Query Language
- CRUD = Create, Read, Update, Delete

**Quick Answers**:
- **ORM?** Use Python objects instead of SQL queries
- **SQLAlchemy databases?** SQLite, PostgreSQL, MySQL, SQL Server, Oracle, etc.
- **Primary key?** Unique identifier for each row (only one per table)
- **Foreign key?** References primary key of another table (creates relationship)
- **Primary vs Unique?** Primary can't be NULL, only one per table. Unique can be NULL, multiple per table.
- **db.relationship?** Define relationship between models
- **backref?** Create reverse relationship automatically
- **lazy=True?** Load related data only when accessed
- **CASCADE?** Auto-delete/update related records when parent changes
- **Aggregate functions?** COUNT, SUM, AVG, MAX, MIN
- **JOINs?** Combine data from multiple tables

**Your models**:
1. User (id, name, email, password_hash, is_admin)
2. ParkingLot (id, prime_location_name, price, address, number_of_spots)
3. ParkingSpot (id, lot_id, spot_number, status)
4. Reservation (id, spot_id, user_id, vehicle_number, parking_timestamp, parking_cost)

**Relationships**:
- User → Reservations (one-to-many)
- ParkingLot → ParkingSpots (one-to-many with cascade)
- ParkingSpot → Reservations (one-to-many with cascade)

---

## Celery & Background Jobs

**Quick Answers**:
- **What is Celery?** Distributed task queue for async tasks
- **Components?** Worker (executes), Beat (scheduler), Broker (Redis), Backend (Redis)
- **Cron/Crontab?** Unix job scheduler with time-based syntax

**Your Celery tasks**:
1. **send_daily_reminders**: Notify inactive users via Google Chat
2. **generate_monthly_reports**: Email HTML reports to users
3. **export_user_parking_history**: Export CSV of user's parking history

**Commands**:
```bash
# Worker
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo

# Beat
celery -A backend.celery_beat.celery beat --loglevel=info
```

---

## Redis & Caching

**Quick Answers**:
- **What is Redis?** In-memory key-value store (database, cache, broker)
- **Why Redis?** Fast (in RAM), supports multiple data types, pub/sub, persistence
- **Caching?** Store frequently accessed data for faster retrieval
- **Redis vs Memcached?** Redis has data types, persistence, pub/sub. Memcached is simpler.
- **cache.cached vs cache.memoize?** cached uses URL, memoize uses function args
- **Client or server side?** Server-side (stored on server, not browser)

**Your Redis usage**:
- Cache backend for Flask-Caching
- Message broker for Celery
- Result backend for Celery

**Port**: Redis runs on 6379

---

## Security & Authentication

**Full forms**:
- RBAC = Role-Based Access Control
- JWT = JSON Web Token
- CSRF = Cross-Site Request Forgery
- XSS = Cross-Site Scripting
- SHA = Secure Hash Algorithm
- HTTPS = HyperText Transfer Protocol Secure
- TLS/SSL = Transport Layer Security / Secure Sockets Layer

**Quick Answers**:
- **Authentication vs Authorization?** Authentication = WHO (login), Authorization = WHAT (permissions)
- **RBAC?** Assign permissions based on user roles (Admin, User)
- **Token vs Session?** Token is stateless (client stores), Session is stateful (server stores)
- **Password hashing?** One-way function, cannot reverse (uses PBKDF2 + SHA-256)
- **SHA-256 decryption?** Cannot decrypt - it's a one-way hash
- **Rainbow table?** Precomputed hash table to crack passwords
- **SQL injection?** Malicious SQL in user input. **Prevention**: Use ORM (you're safe!)
- **Man-in-the-middle?** Intercept communication. **Prevention**: Use HTTPS
- **CSRF?** Trick user's browser into unwanted request. **Prevention**: CSRF tokens
- **XSS?** Inject malicious scripts. **Prevention**: Escape user input (Vue does this)

**Your implementation**:
- Session-based authentication (Flask-Login)
- Werkzeug for password hashing
- Two roles: Admin (is_admin=True) and User (is_admin=False)
- CORS enabled for localhost:5173

---

## HTTP Methods & REST API

**Full forms**:
- HTTP = HyperText Transfer Protocol
- REST = Representational State Transfer
- AJAX = Asynchronous JavaScript And XML

**HTTP Methods**:
- **GET**: Retrieve data (shouldn't modify)
- **POST**: Create new resource
- **PUT**: Update entire resource (replace)
- **PATCH**: Update part of resource
- **DELETE**: Delete resource

**Differences**:
- **POST vs PUT**: POST creates new, PUT updates existing. PUT is idempotent.
- **PUT vs PATCH**: PUT replaces entire resource, PATCH updates specific fields.

**HTTP Status Codes**:
- **200 OK**: Success
- **201 Created**: Resource created
- **400 Bad Request**: Invalid data
- **401 Unauthorized**: Not logged in
- **403 Forbidden**: No permission
- **404 Not Found**: Resource doesn't exist
- **500 Internal Server Error**: Server error

**What is REST API?** Stateless, resource-based API using HTTP methods

**Your APIs**: Located in `backend/routes/` - auth, admin, user, api blueprints

---

## General Concepts

**Quick Answers**:
- **Frontend vs Backend?** Frontend = client browser (Vue), Backend = server (Flask)
- **AJAX?** Update page parts without full reload (modern: use fetch/axios)
- **Webhooks?** Server sends data to your endpoint when event occurs
- **SPA?** Loads once, updates dynamically (your project is SPA)
- **Responsive?** Adapts to screen sizes (you use Bootstrap grid)
- **Bootstrap?** CSS framework with components and grid (version 5.3.0)
- **Node.js?** JavaScript runtime for server (you use it for npm/vite, not backend)
- **npm?** Node package manager (install JavaScript packages)
- **Vite?** Modern, fast build tool for Vue (alternative to Vue CLI)
- **localStorage vs sessionStorage?** localStorage persists, sessionStorage clears on tab close
- **Cookies?** Small data sent with every request (for sessions)
- **Git?** Version control system
- **Horizontal vs Vertical scaling?** Horizontal = more servers, Vertical = bigger server

---

## Project-Specific Answers

### How parking cost is calculated?
1. Get time parked in hours = (leaving_timestamp - parking_timestamp) / 3600
2. Minimum 1 hour charge
3. Cost = hours * parking_lot.price
4. Round to 2 decimals

### Database relationships?
- User (1) → Reservations (many)
- ParkingLot (1) → ParkingSpots (many, cascade delete)
- ParkingSpot (1) → Reservations (many, cascade delete)

### How is admin created?
Automatically in app.py when app starts:
- Email: admin@parking.com
- Password: admin123
- is_admin = True

### Booking flow?
1. User selects available spot (status='A')
2. POST /api/user/reservations
3. Create Reservation record
4. Update spot status to 'O' (occupied)
5. Return success

### Leaving flow?
1. User clicks Leave
2. Calculate cost (time * hourly_rate)
3. Update reservation (leaving_timestamp, cost, is_active=False)
4. Update spot status to 'A' (available)
5. Redirect to payment

---

## Commands to Run Project

```bash
# 1. Activate venv
.\venv\Scripts\activate

# 2. Redis (keep running)
redis-server

# 3. Backend
python -m backend.app

# 4. Celery Worker
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo

# 5. Celery Beat
celery -A backend.celery_beat.celery beat --loglevel=info

# 6. Frontend
cd frontend
npm run dev
```

---

## File Structure Quick Guide

```
project/
├── backend/
│   ├── app.py           # Main Flask app
│   ├── config.py        # Configuration
│   ├── models/          # Database models
│   │   ├── user.py      # User model
│   │   └── parking.py   # ParkingLot, ParkingSpot, Reservation
│   ├── routes/          # API blueprints
│   ├── tasks.py         # Celery tasks
│   ├── celery_app.py    # Celery configuration
│   ├── celery_worker.py # Celery worker
│   └── celery_beat.py   # Celery scheduler
├── frontend/
│   ├── src/
│   │   ├── components/  # Vue components
│   │   ├── App.vue      # Main component
│   │   └── main.js      # Entry point
│   ├── package.json     # Dependencies
│   └── vite.config.js   # Vite config
├── instance/
│   └── parking_app.db   # SQLite database
└── requirements.txt     # Python dependencies
```

---

## Viva Pro Tips

✅ **DO**:
- Open your project in VS Code before viva
- Test all features work (login, create lot, book spot, export CSV, emails)
- Have Redis running
- Know where each feature's code is located
- Speak clearly, use full forms first time

❌ **DON'T**:
- Memorize without understanding
- Say "I used AI" without explaining what it does
- Panic if you don't know an answer - be honest
- Forget to demonstrate before explaining

**If asked to make code changes**:
1. Listen carefully to requirement
2. Ask for clarification if needed
3. Think about which file to edit
4. Make the change
5. Test it works
6. Explain what you changed and why

---

## Common Proctor Questions by Category

**Vue (Frontend)**:
- What is Vue? Why use Vue?
- CLI vs CDN? Which did you use?
- Lifecycle hooks?
- v-if vs v-show?
- What are props/slots?
- What is SPA? Is your app SPA?

**Flask (Backend)**:
- What is Flask?
- What are blueprints?
- What is ORM? Why use SQLAlchemy?
- What databases does SQLAlchemy support?

**Database**:
- Explain your models
- Primary vs Foreign key?
- What is CASCADE?
- What are relationships?
- What if you delete a parking lot?

**Celery & Redis**:
- What is Celery? Components?
- What Celery tasks did you implement?
- What is Redis? Why use it?
- What is caching?

**Security**:
- Authentication vs Authorization?
- How do you hash passwords?
- What is SQL injection? Are you safe?
- What is RBAC? How implemented?

**HTTP & API**:
- GET vs POST vs PUT vs PATCH?
- What is REST API?
- HTTP status codes (400, 401, 403, 404)?

**Project-Specific**:
- How does cost calculation work?
- How is admin created?
- Explain booking flow
- What improvements would you make?
- How would you scale to 10,000 users?

---

## Full Forms Glossary

- **AJAX**: Asynchronous JavaScript And XML
- **API**: Application Programming Interface
- **CDN**: Content Delivery Network
- **CLI**: Command Line Interface
- **CORS**: Cross-Origin Resource Sharing
- **CRUD**: Create, Read, Update, Delete
- **CSRF**: Cross-Site Request Forgery
- **CSS**: Cascading Style Sheets
- **DOM**: Document Object Model  
- **HTML**: HyperText Markup Language
- **HTTP**: HyperText Transfer Protocol
- **HTTPS**: HyperText Transfer Protocol Secure
- **JWT**: JSON Web Token
- **MVC**: Model-View-Controller
- **npm**: Node Package Manager
- **ORM**: Object-Relational Mapping
- **PWA**: Progressive Web Application
- **RAM**: Random Access Memory
- **RBAC**: Role-Based Access Control
- **REST**: Representational State Transfer
- **SHA**: Secure Hash Algorithm
- **SMTP**: Simple Mail Transfer Protocol
- **SPA**: Single Page Application
- **SQL**: Structured Query Language
- **SSL**: Secure Sockets Layer
- **TLS**: Transport Layer Security
- **UI**: User Interface
- **URL**: Uniform Resource Locator
- **WSGI**: Web Server Gateway Interface
- **XSS**: Cross-Site Scripting

---

## Remember

**You built a real, working application!** Be proud of it. The proctor wants to see:
1. You understand the concepts
2. You can explain your code
3. You can think through problems
4. You learned something

**Key to success**: Stay calm, speak clearly, and explain with confidence. If you don't know something, say "I'm not sure about that, but I think..." or "I haven't implemented that, but I would do it by..."

## Good luck! You've got this! 🎉
