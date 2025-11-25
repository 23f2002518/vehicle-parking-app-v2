# backend/config.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'parking_app.db'}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Redis / Celery (env var names for convenience)
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

    # Celery 5+ canonical keys (what we will actually use at runtime)
    broker_url = CELERY_BROKER_URL
    result_backend = CELERY_RESULT_BACKEND

    # ensure worker retry behaviour available if needed
    broker_connection_retry_on_startup = True

    # Mail (Flask-Mail)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "1") == "1"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", None)
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", None)
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", MAIL_USERNAME)

    # Google Chat webhook (optional)
    GOOGLE_CHAT_WEBHOOK = os.environ.get("GOOGLE_CHAT_WEBHOOK", "")

    # Scheduler / timezone config (UTC values used for crontab)
    DAILY_REMINDER_HOUR_UTC = int(os.environ.get("DAILY_REMINDER_HOUR_UTC", 12))
    DAILY_REMINDER_MINUTE_UTC = int(os.environ.get("DAILY_REMINDER_MINUTE_UTC", 30))
    SCHEDULER_TIMEZONE = os.environ.get("SCHEDULER_TIMEZONE", "UTC")


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    FLASK_ENV = "development"
    

class ProductionConfig(BaseConfig):
    DEBUG = False
