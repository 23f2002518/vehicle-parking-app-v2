from flask_mail import Message
from backend.extensions import mail


def send_email(to, subject, body, html=True):
    """
    Send an email via Flask-Mail.
    - Supports HTML body by default (monthly reports send HTML).
    - Falls back gracefully if SMTP is unreachable.
    """
    try:
        if html:
            msg = Message(subject=subject, recipients=[to], html=body)
        else:
            msg = Message(subject=subject, recipients=[to], body=body)
        mail.send(msg)
        print(f"📧 Email sent to {to}")
    except Exception as e:
        # Don't crash the Celery task — log and continue
        print(f"⚠️ Email to {to} FAILED: {e}")
