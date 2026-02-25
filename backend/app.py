# backend/app.py
# Main Flask application file - This is where we create and configure the app

# Import necessary Flask modules
from flask import Flask, jsonify, request
from flask_cors import CORS  # Allows frontend to talk to backend
from flask_login import LoginManager  # Handles user login sessions
from flask_migrate import Migrate  # For database migrations
from flask_caching import Cache  # For Redis caching
from flask_mail import Mail  # For sending emails
from dotenv import load_dotenv  # Load environment variables from .env file

import os
import redis

# Import our database models
from backend.models.database import db, init_db
from backend.models.user import User, create_admin_user

# Import extensions (cache, mail, limiter)
from backend.extensions import cache, mail, limiter

# Import all our API routes (blueprints)
from backend.routes.auth_routes import auth_bp
from backend.routes.admin_routes import admin_bp
from backend.routes.user_routes import user_bp
from backend.routes.api_routes import api_bp
from backend.routes.provider_routes import provider_bp
from backend.routes.discover_routes import discover_bp

# Import configuration settings
from backend.config import DevelopmentConfig, ProductionConfig


def create_app(config_class=None):
    """
    Create and configure the Flask application.
    This function sets up everything needed for the app to run.
    """
    # Load environment variables from .env file
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
    print("🔍 Loaded CELERY_BROKER_URL =", os.getenv("CELERY_BROKER_URL"))
    print("🔍 Loaded REDIS_URL =", os.getenv("REDIS_URL"))

    # Create Flask app instance
    app = Flask(__name__, instance_relative_config=False)

    # Choose which config to use (development or production)
    if config_class is None:
        if os.environ.get("FLASK_DEBUG", "0") == "1":
            cfg = DevelopmentConfig
        else:
            cfg = ProductionConfig
    else:
        cfg = config_class

    # Apply configuration to app
    app.config.from_object(cfg)

    # Configure Redis and Celery URLs
    app.config["REDIS_URL"] = os.getenv("REDIS_URL", cfg.CELERY_BROKER_URL)
    app.config["CELERY_BROKER_URL"] = os.getenv("CELERY_BROKER_URL", cfg.CELERY_BROKER_URL)
    app.config["CELERY_RESULT_BACKEND"] = os.getenv("CELERY_RESULT_BACKEND", cfg.CELERY_RESULT_BACKEND)

    # Celery needs these in lowercase
    app.config["broker_url"] = app.config["CELERY_BROKER_URL"]
    app.config["result_backend"] = app.config["CELERY_RESULT_BACKEND"]

    # Create instance folder for database if it doesn't exist
    instance_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "instance"))
    os.makedirs(instance_path, exist_ok=True)

    # Initialize database
    init_db(app)
    Migrate(app, db)
    
    # Initialize cache (Redis-backed, fix null warning)
    cache.init_app(app)

    # Initialize mail AFTER config is fully loaded
    mail.init_app(app)

    # Initialize rate limiter
    limiter.init_app(app)
    
    # Enable CORS so frontend can access API
    allowed_origins = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173"
    ).split(",")
    CORS(app, supports_credentials=True, origins=allowed_origins)

    # Check if Redis is running (optional, for caching and Celery)
    try:
        redis.from_url(app.config["REDIS_URL"]).ping()
        print("✅ Connected to Redis successfully.")
    except Exception:
        print("⚠️ Warning: Redis server not running or unreachable.")

    # ── Security Headers ──────────────────────────────────────────────
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        response.headers["Cache-Control"] = "no-store"
        # Remove server header
        response.headers.pop("Server", None)
        return response

    # Setup Flask-Login for user authentication
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # This function loads a user from the database by ID
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Return JSON 401 instead of redirect for API consumers
    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "Authentication required"}), 401

    # Blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(user_bp, url_prefix="/api/user")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(provider_bp, url_prefix="/api/provider")
    app.register_blueprint(discover_bp, url_prefix="/api/discover")

    # Routes
    @app.route("/")
    def index():
        return jsonify({"message": "Vehicle Parking API V2", "status": "running"})

    # DB init
    with app.app_context():
        db.create_all()
        create_admin_user()

    # ===============================
    # TEST EMAIL ROUTE
    # ===============================
    @app.route("/api/test-email/<email>")
    def test_email(email):
        from flask_mail import Message
        import bleach

        # Sanitise the email param
        email = bleach.clean(email)

        try:
            msg = Message(
                subject="Test Email from Vehicle Parking App",
                recipients=[email],
                body="Hello! This is a test email to confirm your SMTP setup works."
            )
            mail.send(msg)
            return jsonify({"status": "success", "message": f"Email sent to {email}"}), 200

        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    return app


# Entry point for local run
if __name__ == "__main__":
    # import make_celery only when starting flask app (reduces circular imports)
    from backend.celery_app import make_celery

    app = create_app()
    app.celery = make_celery(app)

    print(f"📌 SQLAlchemy connected to: {app.config['SQLALCHEMY_DATABASE_URI']}")

    app.run(debug=app.config.get("DEBUG", True), port=5000)