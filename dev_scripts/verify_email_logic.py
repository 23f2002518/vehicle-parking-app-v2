from backend.app import create_app
from flask_mail import Message
from backend.extensions import mail
import sys

app = create_app()

print("\n--- VERIFYING EMAIL LOGIC ---")
with app.app_context():
    sender = app.config.get('MAIL_USERNAME')
    print(f"Configured Sender: '{sender}'")
    
    if not sender:
        print("❌ ERROR: MAIL_USERNAME is missing from config!")
        sys.exit(1)

    try:
        print("Attempting to send email...")
        msg = Message(
            subject="Direct Verification Test",
            sender=sender,
            recipients=[sender],  # Send to self
            body="If you get this, the logic is 100% correct."
        )
        mail.send(msg)
        print("✅ SUCCESS: Email sent without errors!")
    except Exception as e:
        print(f"❌ FAILED: {e}")
