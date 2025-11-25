# backend/celery_app.py
from celery import Celery
import redis

def make_celery(app):
    """
    Create and configure Celery instance bound to Flask app.
    NOTE: This function does NOT import backend.app (avoids circular imports).
    """

    # Use canonical (new) celery keys from app.config
    broker = app.config.get("broker_url")
    backend = app.config.get("result_backend")

    celery = Celery(
        app.import_name,
        broker=broker,
        backend=backend,
    )

    # Only set the keys Celery cares about explicitly (avoid passing full app.config)
    celery.conf.update(
        broker_url=broker,
        result_backend=backend,
        broker_connection_retry_on_startup=True,
        worker_pool="solo",  # good for local debugging on Windows
        timezone=app.config.get("SCHEDULER_TIMEZONE", "UTC"),
    )

    # Bind Flask app context to all Celery tasks
    class FlaskTaskContext(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = FlaskTaskContext

    # Redis reachability check (informational)
    try:
        redis.from_url(broker).ping()
        print("✅ Celery: Connected to Redis")
    except Exception:
        print("⚠️ Celery: Redis NOT reachable")

    return celery
