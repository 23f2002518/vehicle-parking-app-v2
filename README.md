# ParkEasy B2B — Vehicle Parking Management System

A full-stack B2B parking management platform where **providers** list parking spots and **users** discover and reserve them. Built with Flask, Vue.js, Redis, and Celery.

## Live Demo

> **Frontend**: [https://ray-sachin.github.io/vehicle-parking-app-v2/](https://ray-sachin.github.io/vehicle-parking-app-v2/)
>
> For the full working app (with backend), deploy using the included `render.yaml` — see [Deployment](#deployment).

---

## Features

### For Users
- **Email-verified registration** — OTP sent to your inbox before you can log in
- **Smart search** — find parking by name, city, area, or PIN code
- **Real-time booking** with dummy payment portal
- **Dashboard** — active reservations, history, and spending analytics
- **CSV export** of booking history
- **PWA** — installable on mobile devices

### For Providers
- Register as a provider, get verified by admin
- **List parking spots** with pricing, capacity, and location
- **Earnings dashboard** with revenue charts and occupancy stats
- Edit or remove lots anytime

### For Admins
- **Provider verification** — approve or reject provider applications
- **Parking lot management** — create, update, delete lots
- **Analytics** — occupancy charts, lot distribution, user stats

### Security
- Rate limiting on all sensitive endpoints
- Input sanitisation (bleach)
- Scrypt password hashing
- Security headers (CSP, X-Frame-Options, HSTS)
- CSRF-safe session cookies

### Background Jobs
- Daily reminder emails for inactive users
- Monthly HTML reports via email
- Async CSV exports

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Flask 2.3, SQLAlchemy, Flask-Login, Flask-Mail, Flask-Limiter |
| Frontend | Vue 3, Vite, Bootstrap 5, Chart.js, Font Awesome 6 |
| Queue | Celery 5.3 + Redis |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Deployment | Render (full stack) / GitHub Pages (frontend) |

---

## Local Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- Redis server running on `localhost:6379`
- (Optional) [MailHog](https://github.com/mailhog/MailHog) for local email testing

### Backend

```bash
# Clone and enter the project
git clone https://github.com/ray-sachin/vehicle-parking-app-v2.git
cd vehicle-parking-app-v2

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate        # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Copy and edit environment variables
cp .env.example .env           # adjust MAIL_* vars if needed

# Start the backend
python -m backend.app
```

The API runs at **http://localhost:5000**. An admin account is auto-created on first start:
- Email: `admin@parkeasy.com`
- Password: `admin123`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Opens at **http://localhost:5173**.

### Background Workers

```bash
# In separate terminals (with venv activated):
celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo
celery -A backend.celery_beat.celery beat --loglevel=info
```

### Email (Local)

Download and run [MailHog](https://github.com/mailhog/MailHog/releases):

```bash
MailHog.exe    # SMTP on :1025, Web UI at http://localhost:8025
```

All OTP and notification emails will appear in the MailHog web UI.

---

## Deployment

### One-click Render deploy

The included `render.yaml` provisions the entire stack (API, worker, frontend, PostgreSQL, Redis):

1. Push this repo to GitHub
2. Go to [Render Blueprints](https://dashboard.render.com/blueprints)
3. Click **New Blueprint Instance** and connect your repo
4. Render auto-detects `render.yaml` and provisions all services

### GitHub Pages (frontend only)

The repo includes a GitHub Actions workflow (`.github/workflows/deploy.yml`) that automatically builds and deploys the Vue frontend to GitHub Pages on every push to `main`.

To enable:
1. Go to **Settings → Pages** in your GitHub repo
2. Set source to **GitHub Actions**

---

## Project Structure

```
├── backend/
│   ├── app.py                 # Flask app factory
│   ├── config.py              # Configuration classes
│   ├── extensions.py          # Flask extensions
│   ├── models/
│   │   └── user.py            # User + EmailOTP models
│   ├── routes/
│   │   ├── auth_routes.py     # Login, register, OTP verification
│   │   ├── admin_routes.py    # Admin dashboard + CRUD
│   │   ├── user_routes.py     # User dashboard + bookings
│   │   ├── provider_routes.py # Provider dashboard + lot mgmt
│   │   └── discover_routes.py # Public search API
│   ├── utils/
│   │   ├── email_utils.py     # Email helper
│   │   ├── cache_utils.py     # Redis caching
│   │   └── timezone_utils.py  # IST conversions
│   ├── celery_app.py          # Celery configuration
│   ├── celery_worker.py       # Worker entry point
│   └── celery_beat.py         # Scheduled tasks
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js            # Router + guards
│   │   ├── api.js             # Axios instance
│   │   └── components/        # Vue components
│   ├── vite.config.js
│   └── index.html
├── render.yaml                # Render deploy blueprint
├── requirements.txt
└── .github/workflows/
    └── deploy.yml             # GitHub Pages CI/CD
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register (sends OTP) |
| POST | `/api/auth/verify-otp` | Verify email OTP |
| POST | `/api/auth/send-otp` | Resend OTP |
| POST | `/api/auth/login` | Login (blocks unverified) |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/me` | Current user |
| GET | `/api/discover/search` | Public parking search |
| GET/POST | `/api/admin/*` | Admin routes |
| GET/POST | `/api/provider/*` | Provider routes |
| GET/POST | `/api/user/*` | User routes |

---

## License

MIT