# In backend/routes/test_routes.py (or any existing routes file)
from flask import Blueprint, jsonify
from backend.tasks import send_daily_reminders

test_bp = Blueprint("test_bp", __name__)

@test_bp.route("/test-celery")
def test_celery():
    task = send_daily_reminders.delay()  # send task to Celery
    return jsonify({
        "message": "Celery task dispatched successfully!",
        "task_id": task.id
    })
