# backend/__init__.py

"""
Backend package initializer.
Creates the Flask app and integrates Celery, DB, cache, and routes.
"""

from backend.app import create_app

# Expose the Flask app factory
__all__ = ["create_app"]
