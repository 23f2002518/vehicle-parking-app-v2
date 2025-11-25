# backend/celery_worker.py
from backend.app import create_app
from backend.celery_app import make_celery
from backend.models.database import init_db

# Create Flask app and initialize DB safely
app = create_app()
init_db(app)

# Create celery bound to the Flask app
celery = make_celery(app)

# Import tasks after celery/app are ready so tasks can be registered
import backend.tasks  # noqa: F401

print("🚀 Celery worker initialized successfully with Flask app context.")
