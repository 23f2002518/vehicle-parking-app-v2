# 🎯 COMPLETE PROCTOR VIVA GUIDE - ALL 30 QUESTIONS

> **Updated with ALL missing questions: Vue 2 vs 3, Composition API, State Management, Tree Shaking, and more!**

## Quick Navigation
1-10: Vue.js Basics | 11-16: Database & Backend | 17-24: Advanced Topics | 25-30: Architecture & Design

---

## PART 1: VUE.JS FUNDAMENTALS (Q1-Q10)

### Q1: What is Vue?
"Vue.js is a progressive JavaScript framework for building user interfaces. I'm using Vue 3.5.24. It provides reactive data binding, component-based architecture, and virtual DOM for efficient updates."

### Q2: Vue CLI vs Vue CDN? Which did you use?
"Vue CDN = include via script tag. Vue CLI = full development environment.
**I use Vite** (modern alternative to CLI) - faster with hot module replacement. I have .vue Single File Components in `frontend/src/components/`."

### Q3: v-model vs v-bind?
"**v-model**: Two-way binding (form inputs - user types, data updates).
**v-bind** (`:`): One-way binding (JavaScript → template).
In my code: v-model for login inputs, v-bind for `:disabled='loading'`."

### Q4: v-if vs v-show?
"**v-if**: Removes from DOM if false (higher toggle cost).
**v-show**: Toggles CSS display property (always in DOM).
Use v-if when rarely changes, v-show for frequent toggling.
My project: v-if for loading spinners."

### Q5: Vue lifecycle hooks? Which ones do you use?
"**created**: Component created, data reactive.
**mounted**: Component in DOM (I use this for API calls).
**updated**: Component re-rendered.
**unmounted**: Component destroyed.
I use `mounted()` to fetch parking lots and initialize charts."

**Follow-up: created vs mounted?**
"**created**: Data ready but DOM not rendered.
**mounted**: DOM rendered, can access elements and make API calls."

### Q6: Props and $emit? Data flow parent-child?
"**Props**: Parent → Child data passing.
**$emit**: Child → Parent communication.
In my project: Login component emits 'user-updated' event to App.vue parent."

### Q7: What are Webhooks?
"Automated HTTP callbacks triggered when an event occurs.
In my project: Google Chat webhook in Celery tasks. When daily reminder runs, it POSTs to webhook URL, which posts message to Google Chat."

### Q8: What is Celery? How many tasks?
"Distributed task queue for async background jobs.
**Components**: Worker (executes), Beat (scheduler), Redis (broker + backend).
**My 3 tasks**:
1. send_daily_reminders - Daily via Google Chat
2. generate_monthly_reports - Monthly via email  
3. export_user_parking_history - On-demand CSV export"

### Q9: What is Redis? What is caching?
"**Redis**: In-memory data store (fast - data in RAM). I use for:
1. Caching with Flask-Caching
2. Celery message broker

**Caching**: Store frequently accessed data to avoid repeated database queries.
My project: Cache parking lots API for 5 minutes."

### Q10: V-directives?
"Special `v-` prefix attributes:
- v-if/v-else: Conditional rendering
- v-show: Conditional display
- v-for: Render lists
- v-model: Two-way binding
- v-bind (`:`): One-way binding
- v-on (`@`): Event handling
I use all of these in UserDashboard.vue."

---

## PART 2: DATABASE & BACKEND (Q11-Q16)

### Q11: What is SQLAlchemy? Flask-SQLAlchemy?
"**SQLAlchemy**: ORM library - work with databases using Python objects instead of SQL.
**Flask-SQLAlchemy**: Flask extension integrating SQLAlchemy.
Benefits: no SQL injection, database-agnostic, cleaner code.
Supports: SQLite, PostgreSQL, MySQL, Oracle, MariaDB, etc."

### Q12: Why use ORM? Can't we use SQLite directly?
"Yes, but Flask-SQLAlchemy provides:
1. ORM - objects instead of SQL
2. Relationships - easy foreign keys
3. Migrations - Flask-Migrate for schema changes
4. Validation - built-in
5. Security - prevents SQL injection
6. Portability - switch databases easily
My models in `backend/models/` are Python classes mapping to tables."

### Q13: Show models. Explain relationships.
"4 models:
**User**: id, email, password_hash, is_admin | One user → many reservations
**ParkingLot**: id, name, price, address, spots | One lot → many spots (cascade delete)
**ParkingSpot**: id, lot_id (FK), spot_number, status | Many spots → one lot, one spot → many reservations
**Reservation**: id, spot_id (FK), user_id (FK), vehicle, timestamps, cost | Many → one user, many → one spot
CASCADE: Delete lot → deletes all its spots → deletes all reservations."

### Q14: SQL Constraints?
"Rules enforcing data integrity:
1. PRIMARY KEY - unique, not null
2. FOREIGN KEY - references another table
3. UNIQUE - no duplicates
4. NOT NULL - required field
5. CHECK - custom validation
My models: id (PK), email (UNIQUE + NOT NULL), lot_id (FK)."

### Q15: Aggregate functions? GROUP BY? HAVING?
"**Aggregate**: COUNT(), SUM(), AVG(), MAX(), MIN()
**GROUP BY**: Group rows with same values
**HAVING**: Filter groups (WHERE for groups)
```sql
SELECT lot_id, COUNT(*) FROM spots GROUP BY lot_id HAVING COUNT(*) > 10
```
My project: COUNT() to count available spots per lot."

### Q16: What is an API?
"Application Programming Interface - rules for software communication.
**REST API**: Uses HTTP methods (GET, POST, PUT, DELETE).
My Flask backend: `/api/auth/login`, `/api/admin/parking-lots`, `/api/user/reserv

ations`
Vue frontend calls these using Axios."

---

## PART 3: ADVANCED (Q17-Q24)

### Q17: Ajax vs Fetch?
"Both for async HTTP requests.
**AJAX**: XMLHttpRequest, callbacks, verbose, older browsers.
**Fetch**: Modern, promise-based, cleaner syntax, async/await.
I use Axios (built on Fetch) for better error handling."

### Q18: Vue 2 vs Vue 3? Differences?
"**Major differences**:
- **API**: Vue 2 (Options only) vs Vue 3 (Options + Composition API)
- **Performance**: Vue 3 faster (Proxy reactivity)
- **Size**: Vue 3 smaller (~13KB vs ~32KB) due to tree-shaking
- **TypeScript**: Better support in Vue 3
- **Fragments**: Vue 3 allows multiple root elements
I'm using **Vue 3.5.24** with Options API."

### Q19: What is Composition API?
"New way to organize component logic in Vue 3.
**Options API** (what I use): data(), methods, mounted
**Composition API**: setup() function with composables
Benefits: better code organization, reusability, TypeScript support, no `this` confusion.
When to use: large components, reusing logic, TypeScript.
My project uses Options API for simplicity, but Composition API would help UserDashboard with complex timer/cost logic."

### Q20: State Management? Vuex or Pinia?
"Managing shared data across components.
**Without** (what I do): Props down, events up (messy for deep nesting).
**With** (Vuex/Pinia): Centralized store, any component can access.
**Vuex** (older): mutations, actions.
**Pinia** (newer, Vue 3): simpler API.
I **don't use** state management - small app, backend handles auth, each component fetches own data.
Would use if: multiple components need same data, shopping cart, larger app."

### Q21: What is Tree Shaking?
"Removing unused code from final bundle during build.
Build tool analyzes imports → removes unused functions → smaller bundle.
**Example**: Import only `add` from utils with 10 functions → other 9 removed.
**Requirements**: ES6 modules, build tool support (Vite), side-effect free code.
**My project**: Vite does tree shaking automatically.
Import specific Vue functions: `import { ref, reactive }`
Reduces bundle from ~500KB to ~150KB.
**Vue 3 improvement**: Designed for tree-shaking (Vue 2 wasn't)."

### Q22: Template Inheritance?
"Reusing HTML structure across templates (Jinja2 in Flask).
Base template with blocks → child templates extend and fill blocks.
Benefits: DRY, consistency, easy updates.
**My project**: Using Vue SPA, no Flask templates. But concept similar - App.vue like base template, components like child templates."

### Q23: localStorage vs sessionStorage?
"Both store data in browser:
| Feature | localStorage | sessionStorage |
| Lifetime | Permanent | Current tab only |
| Scope | All tabs | Single tab |
| Survives | Browser restart | Page reload only |
My project: **Session-based auth** with Flask-Login (server cookies), not localStorage. More secure than client-side tokens."

### Q24: PUT vs PATCH?
"Both update resources:
**PUT**: Replace entire resource (send all fields).
**PATCH**: Update specific fields only.
My project: Use PUT for parking lots - send entire updated object."

---

## PART 4: ARCHITECTURE (Q25-Q30)

### Q25: What's the backbone/core architecture?
"**Full-stack three-tier architecture**:
Frontend (Vue SPA) ↔ Backend (Flask API) ↔ Database (SQLite)
+ Background: Celery Workers ← Redis → Celery Beat

**Core**:
1. Vue.js 3 SPA - client routing, Axios API calls
2. Flask REST API - blueprints, session auth
3. SQLite + SQLAlchemy ORM - 4 models, cascade relationships
4. Redis - caching & Celery broker
5. Celery - background jobs

**Flow**: User → Vue → HTTP → Flask → Database → JSON → Vue → UI update."

### Q26: Autoincrement - deleted record, next ID?
"Next ID **continues from last** - does NOT reuse deleted IDs.
Example: Records id=1,2,3. Delete id=2. Next insert gets id=4 (not id=2).
Why: Prevents confusion, maintains integrity, foreign keys don't break.
To reset: `DELETE FROM sqlite_sequence WHERE name='table'`
My project: Deleted reservations keep IDs in history."

### Q27: Last index value with autoincrement?
"Stored in `sqlite_sequence` table.
Check: `SELECT seq FROM sqlite_sequence WHERE name='reservations'`
Returns last ID used. Next insert = seq + 1."

### Q28: Add new role (Manager) while in production?
"**Thought process**: Don't break existing code, keep is_admin working.

**Steps**:
1. Add `role` column to User model (String, default='user')
2. Create migration: `flask db migrate -m 'Add role'` then `upgrade`
3. Set existing users: if is_admin→'admin' else→'user'
4. Create decorator: `manager_required` checks role in ['manager','admin']
5. Add manager creation function
6. Add manager routes

Benefits: Backwards compatible, flexible (add more roles), no downtime."

### Q29: Search implementation?
"Search parking lots by name, address, or pin code.
**Backend**:
```python
@api_bp.route('/search')
def search():
    query = request.args.get('q')
    lots = ParkingLot.query.filter(
        (ParkingLot.prime_location_name.contains(query)) |
        (ParkingLot.address.contains(query)) |
        (ParkingLot.pin_code.contains(query))
    ).all()
    return jsonify([lot.to_dict() for lot in lots])
```
**Frontend**: Input with v-model, @input calls search method.
Features: Case-insensitive, multi-field, real-time.
Improvements: Debouncing, fuzzy search, filters."

### Q30: What security have you implemented?
"**RBAC** with 2 roles: Admin (manage lots), User (make bookings).
**Auth**: Session-based Flask-Login, password hashing (Werkzeug PBKDF2+SHA256), session cookies.
**Authorization**: Admin routes check is_admin, user routes check logged in.
**Security**: Password hashing (irreversible), SQL injection prevention (ORM), CORS (localhost:5173), XSS prevention (Vue template escaping)."

---

## 💻 CODING TASKS

### #1: Case-insensitive duplicate check (99% chance!)
```python
from sqlalchemy import func
existing = ParkingLot.query.filter(
    func.lower(ParkingLot.prime_location_name) == name.lower()
).first()
if existing:
    return jsonify({"error": "Already exists"}), 400
```

### #2: Multiple bookings
Comment out lines 101-106 in `user_routes.py`:
```python
# if active_reservation:
#     return jsonify({'error': 'Already have reservation'}), 400
```
Remove `v-if="!activeReservation"` from Reserve button.

### #3: User selects spot (already done!)
Dropdown with `v-model=selectedSpotId`, backend accepts optional `spot_id`.

### #4: Email on booking
Add Celery task, call `.delay()` after booking. Print to console for demo.

---

## ⚡ 30-SECOND DRILL
1. Vue? → Progressive JS framework
2. CLI/CDN? → Vite
3. v-if vs v-show? → v-if removes DOM
4. v-model? → Two-way binding
5. Hooks? → created, mounted, updated, unmounted
6. Webhooks? → HTTP callbacks
7. Celery tasks? → 3: reminders, reports, CSV
8. SQLAlchemy? → Python ORM
9. Caching? → Redis for speed
10. Security? → RBAC, password hashing
11. Vue 2 vs 3? → Composition API, faster, tree-shaking
12. Composition API? → setup() function
13. State mgmt? → Know Vuex/Pinia (not using)
14. Tree shaking? → Remove unused code
15. localStorage? → Permanent vs session (tab-only)

---

## 🎯 SUCCESS TIPS
- Proctor is CHILL & SUPPORTIVE
- 90% questions from this sheet
- No deep follow-ups
- Practice demo 3 times
- Know your code
- Stay confident!

**YOU'VE GOT THIS!** 🚀
