# backend/config.py
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class BaseConfig:
    # ── Core Security ──────────────────────────────────────────────────
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

    # ── Database ───────────────────────────────────────────────────────
    _raw_db_url = os.environ.get("DATABASE_URL", "")
    # Render uses postgres:// but SQLAlchemy needs postgresql://
    if _raw_db_url.startswith("postgres://"):
        _raw_db_url = _raw_db_url.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_DATABASE_URI = _raw_db_url or f"sqlite:///{BASE_DIR / 'instance' / 'parking_app.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Redis / Celery ─────────────────────────────────────────────────
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    broker_url = CELERY_BROKER_URL
    result_backend = CELERY_RESULT_BACKEND
    broker_connection_retry_on_startup = True

    # ── Flask-Caching (Redis) ──────────────────────────────────────────
    CACHE_TYPE = os.environ.get("CACHE_TYPE", "RedisCache")
    CACHE_REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    CACHE_DEFAULT_TIMEOUT = 60

    # ── Mail (Flask-Mail) ──────────────────────────────────────────────
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 1025))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "0") == "1"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME") or None
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD") or None
    MAIL_DEFAULT_SENDER = os.environ.get(
        "MAIL_DEFAULT_SENDER", "noreply@vehicleparking.local"
    )

    # ── Google Chat webhook (optional) ─────────────────────────────────
    GOOGLE_CHAT_WEBHOOK = os.environ.get("GOOGLE_CHAT_WEBHOOK", "")

    # ── Scheduler / timezone ───────────────────────────────────────────
    DAILY_REMINDER_HOUR_UTC = int(os.environ.get("DAILY_REMINDER_HOUR_UTC", 12))
    DAILY_REMINDER_MINUTE_UTC = int(os.environ.get("DAILY_REMINDER_MINUTE_UTC", 30))
    SCHEDULER_TIMEZONE = os.environ.get("SCHEDULER_TIMEZONE", "UTC")

    # ── Secure Session / Cookie Defaults ───────────────────────────────
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_DURATION = 86400  # 1 day

    # ── Password Policy ────────────────────────────────────────────────
    PASSWORD_MIN_LENGTH = 8


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    FLASK_ENV = "development"
    SESSION_COOKIE_SECURE = False          # allow plain HTTP in dev


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True           # HTTPS-only in production
    REMEMBER_COOKIE_SECURE = True
