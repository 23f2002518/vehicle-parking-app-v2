# backend/celery_beat.py
from celery.schedules import crontab
from backend.app import create_app
from backend.celery_app import make_celery
from backend.models.database import init_db

# create app and init db idempotently
app = create_app()
init_db(app)

celery = make_celery(app)

# Import tasks so Celery knows about them
import backend.tasks  # noqa: F401

celery.conf.beat_schedule = {
    "send-daily-reminders": {
        "task": "tasks.send_daily_reminders",
        "schedule": crontab(
            hour=app.config["DAILY_REMINDER_HOUR_UTC"],
            minute=app.config["DAILY_REMINDER_MINUTE_UTC"],
        ),
        "options": {"queue": "reminders"},
    },
    "generate-monthly-reports": {
        "task": "tasks.generate_monthly_reports",
        "schedule": crontab(
            day_of_month=1,
            hour=app.config["DAILY_REMINDER_HOUR_UTC"],
            minute=app.config["DAILY_REMINDER_MINUTE_UTC"],
        ),
        "options": {"queue": "reports"},
    },
}

celery.conf.timezone = app.config["SCHEDULER_TIMEZONE"]

print("📅 Celery Beat scheduler initialized successfully.")
