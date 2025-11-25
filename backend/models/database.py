# backend/models/database.py
from flask_sqlalchemy import SQLAlchemy
import os

# Single shared SQLAlchemy instance for the whole project
db = SQLAlchemy()


def init_db(app):
    """
    Idempotent initialization of SQLAlchemy for a Flask app.
    - safe to call multiple times (won't re-register SQLAlchemy)
    - prints engine URL for debugging
    - ensures instance directory exists so sqlite can open file
    """
    # Ensure instance folder exists (prevents sqlite "unable to open database file")
    instance_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "instance"))
    os.makedirs(instance_path, exist_ok=True)

    # Avoid registering SQLAlchemy twice on same Flask app
    if not app.extensions.get("sqlalchemy"):
        db.init_app(app)

    # Print engine URL for debugging (inside app context)
    with app.app_context():
        engine = db.get_engine()
        print(f"📌 SQLAlchemy connected to: {engine.url}")
