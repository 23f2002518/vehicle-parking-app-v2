# MAD 2 Viva Guide - Part 2
## Flask, Database, Celery, Redis & More

---

## Flask & Backend

### Q: What is Flask?
**Answer**: Flask is a lightweight, micro web framework written in Python. It's called a "micro" framework because it doesn't require particular tools or libraries, giving you the flexibility to choose your own tools. Despite being minimal, Flask is powerful and can be scaled to build large applications.

**In your project**: You use Flask version 2.3.3 (from `requirements.txt`). Your Flask app is defined in `backend/app.py` and handles all the backend API routes.

---

### Q: What is the Model-View-Controller (MVC) architecture?
**Answer**: MVC is a design pattern that separates an application into three interconnected components:
- **Model**: Manages the data and business logic (database models)
- **View**: Handles the presentation layer (what the user sees)
- **Controller**: Handles user input and updates Model and View

**In your project**: You follow a similar pattern:
- **Model**: `backend/models/` folder (user.py, parking.py, database.py)
- **View**: Vue.js frontend components
- **Controller**: `backend/routes/` folder (auth_routes.py, admin_routes.py, user_routes.py, api_routes.py)

---

### Q: What are Flask Blueprints?
**Answer**: Blueprints are a way to organize Flask applications into modular components. They allow you to define routes, error handlers, and other functionality in separate files, making large applications more manageable.

**In your project**: You use 4 blueprints in `app.py` (lines 100-103):
```python
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(admin_bp, url_prefix="/api/admin")
app.register_blueprint(user_bp, url_prefix="/api/user")
app.register_blueprint(api_bp, url_prefix="/api")
```

---

### Q: What is jsonify?
**Answer**: `jsonify` is a Flask function that converts Python dictionaries, lists, or other data into JSON format and sets the proper HTTP response headers (Content-Type: application/json).

**Example**:
```python
from flask import jsonify

@app.route("/api/test")
def test():
    return jsonify({"message": "Hello", "status": "success"})
```

**In your project**: You use jsonify in `app.py` line 108:
```python
@app.route("/")
def index():
    return jsonify({"message": "Vehicle Parking API V2", "status": "running"})
```

---

### Q: What is an API (Application Programming Interface)?
**Answer**: An API is a set of rules and protocols that allows different software applications to communicate with each other. In web development, a REST API defines endpoints (URLs) that clients can call to perform operations like creating, reading, updating, or deleting data.

**In your project**: Your Flask backend provides REST APIs. For example:
- `/api/auth/login` - For user login
- `/api/admin/` - For admin operations
- `/api/user/` - For user operations

---

### Q: What is Flask-Mail? What is SMTP?
**Answer**: 
- **Flask-Mail**: An extension that makes it easy to send emails from your Flask application.
- **SMTP (Simple Mail Transfer Protocol)**: The protocol used to send emails across the internet. SMTP servers relay email messages from sender to recipient.

**Common SMTP ports**:
- Port 25: Standard SMTP (often blocked by ISPs)
- Port 587: SMTP with TLS (recommended)
- Port 465: SMTP with SSL

**In your project**: You use Flask-Mail version 0.9.1 (from `requirements.txt`). Configuration in `config.py` lines 31-36:
```python
MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "1") == "1"
```

You use it to send monthly reports in `tasks.py` lines 116-120.

---

### Q: What is a virtual environment? Why do we need it?
**Answer**: A virtual environment is an isolated Python environment that allows you to install packages specific to a project without affecting other projects or the system Python installation.

**Why needed**:
- Different projects may need different versions of the same package
- Keeps dependencies organized and documented
- Prevents conflicts between packages
- Makes it easy to share exact dependencies (via requirements.txt)

**In your project**: You have a `venv` folder (virtual environment) and a `requirements.txt` file that lists all dependencies.

**To create and activate**:
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
```

---

### Q: Does Flask return boolean values? What does Flask return?
**Answer**: Flask routes typically return HTTP responses, not just plain boolean values. However, you can return various types:
- **String**: Rendered as HTML
- **Dictionary/List**: Can be automatically converted to JSON (with jsonify)
- **Tuple**: (response, status_code) or (response, status_code, headers)
- **Response object**: flask.Response

If you return a boolean like `True` or `False`, Flask will convert it to string "True" or "False" in the response.

**Best practice**: Use jsonify to return structured data with proper status codes:
```python
return jsonify({"success": True}), 200
```

---

### Q: What are Python decorators?
**Answer**: Decorators are a way to modify or enhance functions without changing their code. They "wrap" a function with additional functionality. In Flask, decorators are used extensively for routing and authentication.

**Common decorators in Flask**:
- `@app.route('/path')` - Define a URL route
- `@login_required` - Ensure user is logged in
- Custom decorators for role-based access

**Example**:
```python
@app.route('/api/protect')
@login_required
def protected_route():
    return "This requires login"
```

**In your project**: You likely use `@login_required` and custom role-checking decorators.

---

### Q: What is WSGI?
**Answer**: WSGI (Web Server Gateway Interface) is a standard interface between web servers and Python web applications. It's what allows web servers like Gunicorn or uWSGI to communicate with Flask applications.

**In your project**: When you run Flask in development, it uses Flask's built-in WSGI server. For production, you'd use a production WSGI server like Gunicorn.

---

## Database & SQLAlchemy

### Q: What is a database?
**Answer**: A database is an organized collection of structured data stored electronically. It allows for efficient storage, retrieval, and manipulation of data.

**Types**:
- **Relational (SQL)**: MySQL, PostgreSQL, SQLite (use tables with relationships)
- **Non-relational (NoSQL)**: MongoDB, Redis (use documents, key-value pairs, etc.)

**In your project**: You use **SQLite**, a lightweight relational database stored in a file (`instance/parking_app.db`).

---

### Q: What is ORM (Object-Relational Mapping)?
**Answer**: ORM is a technique that lets you interact with a database using objects in your programming language instead of writing SQL queries. It maps database tables to Python classes, and rows to objects.

**Benefits**:
- Write Python code instead of SQL
- Database-agnostic (easy to switch databases)
- Reduces SQL injection vulnerabilities
- More maintainable code

**In your project**: You use SQLAlchemy ORM. Your models in `backend/models/` are ORM classes.

---

### Q: What is SQLAlchemy? What is Flask-SQLAlchemy?
**Answer**: 
- **SQLAlchemy**: A powerful ORM library for Python that works with any database (SQLite, PostgreSQL, MySQL, etc.)
- **Flask-SQLAlchemy**: An extension that integrates SQLAlchemy with Flask, making it easier to use

**In your project**: You use Flask-SQLAlchemy version 3.1.1 (from `requirements.txt`). Database models are defined in `backend/models/user.py` and `backend/models/parking.py`.

---

### Q: What databases are supported by SQLAlchemy?
**Answer**: SQLAlchemy supports all major databases:
- SQLite
- PostgreSQL
- MySQL / MariaDB
- Microsoft SQL Server
- Oracle
- And many others

**In your project**: You use SQLite. If you wanted to switch to PostgreSQL, you'd only need to change the `SQLALCHEMY_DATABASE_URI` in `config.py` and install the PostgreSQL driver (psycopg2). The ORM code would remain the same!

---

### Q: What is a primary key?
**Answer**: A primary key is a column (or combination of columns) in a database table that uniquely identifies each row. 

**Properties**:
- Must be unique
- Cannot be NULL
- Each table can have only ONE primary key
- Often auto-incremented (1, 2, 3, ...)

**In your project**: All your models have an `id` field as primary key. From `user.py` line 10:
```python
id = db.Column(db.Integer, primary_key=True)
```

---

### Q: What is a foreign key?
**Answer**: A foreign key is a column that creates a relationship between two tables by referencing the primary key of another table.

**In your project**: In `parking.py` line 47:
```python
lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'), nullable=False)
```
This creates a relationship where each ParkingSpot belongs to a ParkingLot.

---

### Q: What's the difference between primary key and unique key?
**Answer**: 
- **Primary Key**:
  - Uniquely identifies a row
  - Cannot be NULL
  - Only ONE per table
  - Often auto-incremented

- **Unique Key**:
  - Ensures values are unique
  - Can be NULL (depending on database)
  - Can have MULTIPLE unique keys per table

**In your project**: In `user.py` line 12:
```python
email = db.Column(db.String(120), unique=True, nullable=False)
```
This ensures email addresses are unique (no two users can have the same email).

---

### Q: What are SQL aggregate functions?
**Answer**: Aggregate functions perform calculations on multiple rows and return a single value.

**Common aggregate functions**:
- `COUNT()`: Count number of rows
- `SUM()`: Sum of values
- `AVG()`: Average of values
- `MAX()`: Maximum value
- `MIN()`: Minimum value

**Example**:
```sql
SELECT COUNT(*) FROM users WHERE is_admin = 0;
```

**In SQLAlchemy**:
```python
from sqlalchemy import func
count = db.session.query(func.count(User.id)).scalar()
```

---

### Q: What is GROUP BY in SQL? What is HAVING?
**Answer**: 
- **GROUP BY**: Groups rows with same values in specified columns, often used with aggregate functions
- **HAVING**: Filters groups (like WHERE but for groups, not individual rows)

**Example**:
```sql
SELECT lot_id, COUNT(*) as spot_count
FROM parking_spots
GROUP BY lot_id
HAVING COUNT(*) > 10;
```

---

### Q: What are SQL JOINs? What is a LEFT JOIN?
**Answer**: JOINs combine rows from two or more tables based on a related column.

**Types**:
- **INNER JOIN**: Returns only matching rows from both tables
- **LEFT JOIN**: Returns all rows from left table, and matching rows from right table (NULL for non-matching)
- **RIGHT JOIN**: Returns all rows from right table, and matching rows from left table
- **FULL OUTER JOIN**: Returns all rows from both tables

**In your project**: In `tasks.py` lines 134-136, you use SQLAlchemy joins:
```python
reservations = (
    db.session.query(Reservation, ParkingSpot, ParkingLot)
    .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)
    .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id)
    ...
)
```

---

### Q: What is `db.relationship`? What are backref and back_populates?
**Answer**: 
- **db.relationship**: Defines a relationship between two SQLAlchemy models
- **backref**: Automatically creates a reverse relationship
- **back_populates**: Similar to backref but requires explicit definition on both sides

**In your project**: In `user.py` line 20:
```python
reservations = db.relationship('Reservation', backref='user', lazy=True)
```
This allows you to access a user's reservations like `user.reservations`, and a reservation's user like `reservation.user`.

---

### Q: What is lazy loading? What does `lazy=True` mean?
**Answer**: Lazy loading means related data is only loaded from the database when you access it, not when you load the parent object.

**Options**:
- `lazy=True` (or `lazy='select'`): Load on access
- `lazy='joined'`: Load immediately with a JOIN
- `lazy='dynamic'`: Returns a query object instead of loading

**In your project**: In `parking.py` line 17:
```python
spots = db.relationship('ParkingSpot', backref='parking_lot', lazy=True, cascade='all, delete-orphan')
```

---

### Q: What is CASCADE? What is `cascade='all, delete-orphan'`?
**Answer**: CASCADE defines what happens to related records when the parent record is deleted or updated.

**In your project**: In `parking.py` line 17:
```python
cascade='all, delete-orphan'
```
This means:
- **all**: All operations (save, delete, update) cascade to children
- **delete-orphan**: If a child (ParkingSpot) is removed from the relationship, it's deleted from the database

**Example**: If you delete a ParkingLot, all its ParkingSpots are automatically deleted too.

---

### Q: What is `__repr__` in Python models?
**Answer**: `__repr__` is a special method that returns a string representation of an object, useful for debugging.

**In your project**: In `user.py` lines 39-40:
```python
def __repr__(self):
    return f'<User {self.email}>'
```

When you print a User object, you'll see `<User admin@parking.com>` instead of `<User object at 0x...>`.

---

### Q: What would happen if you try to insert a string in an integer column?
**Answer**: SQLAlchemy will raise an exception (IntegrityError or DataError) before the data reaches the database. The exact error depends on the database and the data.

**In your project**: If you try to set `user.id = "abc"`, you'll get an error during validation.

---

## Celery & Background Jobs

### Q: What is Celery?
**Answer**: Celery is a distributed task queue system for Python. It allows you to run tasks asynchronously (in the background) without blocking the main application. It's useful for long-running tasks like sending emails, generating reports, or processing files.

**Components**:
- **Worker**: Executes the tasks
- **Beat**: Scheduler that triggers tasks at specific times
- **Broker**: Message queue (e.g., Redis, RabbitMQ) that stores tasks
- **Backend**: Stores task results (optional)

**In your project**: You use Celery version 5.3.4 (from `requirements.txt`).

---

### Q: What are the components of Celery?
**Answer**: See above. In your project:

1. **Celery Worker** (`celery_worker.py`): Runs the background tasks
2. **Celery Beat** (`celery_beat.py`):  Schedules periodic tasks
3. **Broker** (Redis): Stores task queue
4. **Result Backend** (Redis): Stores task results

**To run**:
```bash
# Worker
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo

# Beat (scheduler)
celery -A backend.celery_beat.celery beat --loglevel=info
```

---

### Q: What Celery tasks have you implemented?
**Answer**: In `tasks.py`, you have 3 Celery tasks:

1. **send_daily_reminders** (line 41): Sends daily reminders to inactive users via Google Chat
2. **generate_monthly_reports** (line 99): Generates and emails monthly parking reports to users
3. **export_user_parking_history** (line 126): Exports a user's parking history to CSV

---

### Q: What is a cron job? What is crontab?
**Answer**: 
- **Cron**: A time-based job scheduler in Unix-like systems
- **Crontab**: The configuration file/syntax for scheduling cron jobs

**Crontab format**: `minute hour day month day_of_week command`

**Examples**:
- `0 9 * * *` - Every day at 9:00 AM
- `0 0 * * 0` - Every Sunday at midnight
- `*/30 * * * *` - Every 30 minutes

**In your project**: Celery Beat uses crontab-style scheduling. In `celery_beat.py`, you'd configure scheduled tasks with crontab syntax.

---

### Q: How to change Celery task priority?
**Answer**: In Celery, you can set task priority when calling the task:

```python
task.apply_async(args=[...], priority=0)  # Higher number = lower priority
```

For RabbitMQ (0-9 scale), or configure priority in task decorator:
```python
@celery.task(priority=5)
def high_priority_task():
    pass
```

**Note**: Redis (your broker) doesn't support priority queues by default. You'd need to use RabbitMQ for this feature.

---

## Redis & Caching

### Q: What is Redis?
**Answer**: Redis (Remote Dictionary Server) is an in-memory data structure store used as a database, cache, message broker, and streaming engine. It stores data in key-value pairs and is extremely fast because data is stored in RAM.

**Use cases**:
- Caching frequently accessed data
- Session storage
- Message broker for Celery
- Real-time analytics

**In your project**: You use Redis version 4.6.0 (from `requirements.txt`) for:
1. Caching (via Flask-Caching)
2. Celery broker and result backend

**Configuration in `config.py` lines 20-21**:
```python
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
```

---

### Q: What is caching? Why do we use it?
**Answer**: Caching stores frequently accessed data in a fast storage location (like memory) so it can be retrieved quickly without querying the database or performing expensive calculations again.

**Benefits**:
- Faster response times
- Reduced database load
- Better scalability

**In your project**: You use Flask-Caching version 2.1.0 with Redis as the backend (configured in `extensions.py` and `app.py`).

---

### Q: What's the difference between cache.cached and cache.memoize?
**Answer**: 
- **@cache.cached**: Caches the result based on the request URL and query parameters
- **@cache.memoize**: Caches the result based on the function arguments

**Example**:
```python
@cache.cached(timeout=300)  # Cache for 5 minutes
def get_all_lots():
    return ParkingLot.query.all()

@cache.memoize(timeout=300)
def get_lot_by_id(lot_id):  # Different cache for each lot_id
    return ParkingLot.query.get(lot_id)
```

---

### Q: What's the difference between caching and memoization?
**Answer**: 
- **Caching**: General technique of storing data for faster access (can be at various levels: browser, CDN, server, database)
- **Memoization**: Specific optimization technique that caches function results based on input arguments

Memoization is a type of caching specifically for function return values.

---

### Q: What's the difference between Memcached and Redis cache?
**Answer**: 

| Feature | Redis | Memcached |
|---------|-------|-----------|
| Data Types | Strings, Lists, Sets, Hashes, etc. | Only strings |
| Persistence | Can save to disk | No persistence (RAM only) |
| Replication | Supports master-slave | No built-in replication |
| Transactions | Yes | No |
| Pub/Sub | Yes | No |
| Use as broker | Yes (for Celery) | No |

**In your project**: You use Redis because it's more versatile and supports additional features needed for Celery.

---

### Q: Where is Redis data stored? (Client-side or server-side?)
**Answer**: Redis is **server-side**. Data is stored in the server's RAM (memory), not in the client's browser. For persistence, Redis can optionally save snapshots to disk.

**Difference from client-side storage**:
- **Client-side**: localStorage, sessionStorage, cookies (stored in browser)
- **Server-side**: Redis, databases (stored on server)

---

(Continued in Part 3...)
