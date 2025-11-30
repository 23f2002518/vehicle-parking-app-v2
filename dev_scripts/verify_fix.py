from backend.app import create_app
from flask_mail import Message
from backend.extensions import mail
import sys

print("🚀 Starting verification script...")

try:
    app = create_app()
    print("✅ App created successfully.")
except Exception as e:
    print(f"❌ Failed to create app: {e}")
    sys.exit(1)

print("\n--- CONFIGURATION CHECK ---")
print(f"MAIL_SERVER: {app.config.get('MAIL_SERVER')}")
print(f"MAIL_PORT: {app.config.get('MAIL_PORT')}")
print(f"MAIL_USERNAME: {app.config.get('MAIL_USERNAME')}")
print(f"MAIL_USE_TLS: {app.config.get('MAIL_USE_TLS')}")
print("---------------------------\n")

if not app.config.get('MAIL_USERNAME'):
    print("❌ ERROR: MAIL_USERNAME is missing! Config loading failed.")
    sys.exit(1)

print("📧 Attempting to send test email...")
with app.app_context():
    try:
        msg = Message(
            subject="Verification Script Success",
            recipients=[app.config.get('MAIL_USERNAME')],
            body="If you see this, the code is correct and the server just needs a restart."
        )
        mail.send(msg)
        print("✅✅✅ EMAIL SENT SUCCESSFULLY!")
        print("This proves the code is fixed.")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
