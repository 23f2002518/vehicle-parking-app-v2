# Vehicle Parking Management System V2

A complete full-stack vehicle parking management system with Admin and User roles, background jobs, and analytics.

## Features

### User Features
- **Registration/Login**: Secure authentication.
- **Dashboard**: View available spots, active reservations, and recent history.
- **Booking**: Real-time parking spot reservation.
- **Payment**: Dummy payment portal for completing reservations.
- **History**: View past reservations and export to CSV.
- **Summary**: Visual analytics of parking habits and spending.
- **PWA**: Installable on mobile devices.

### Admin Features
- **Dashboard**: Overview of total lots, occupancy, and revenue.
- **Parking Lot Management**: Create, update, and delete parking lots.
- **Analytics**: Charts for occupancy and lot distribution.

### Background Jobs
- **Daily Reminders**: Automated emails/alerts for inactive users.
- **Monthly Reports**: HTML reports sent via email.
- **CSV Export**: Async task for exporting user history.

## Tech Stack
- **Backend**: Flask, SQLAlchemy, Redis, Celery
- **Frontend**: Vue.js, Bootstrap, Chart.js
- **Database**: SQLite

## Setup & Running

### Prerequisites
- Python 3.8+
- Node.js 14+
- Redis Server (Running)

### Backend Setup
1. Navigate to the project root.
2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the backend server:
   ```bash
   python -m backend.app
   ```

### Frontend Setup
1. Navigate to `frontend` directory.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

### Background Workers
1. Start Celery Worker:
   ```bash
   celery -A backend.celery_worker.celery worker --loglevel=info --pool=solo
   ```
2. Start Celery Beat (Scheduler):
   ```bash
   celery -A backend.celery_beat.celery beat --loglevel=info
   ```

## API Documentation
- The API runs at `http://localhost:5000`.
- Frontend runs at `http://localhost:5173`.

## Verification
Run the included verification script to test the API:
```bash
python verify_api.py
```