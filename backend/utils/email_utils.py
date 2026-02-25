import os
import requests as http_requests

# ── Supabase Edge Function email relay ──────────────────────────────
SUPABASE_FN_URL = os.getenv(
    "SUPABASE_EMAIL_FN_URL",
    "https://rhamxpvfnvzjesbaindy.supabase.co/functions/v1/send-email",
)
EDGE_FN_SECRET = os.getenv("EDGE_FN_SECRET", "")


def send_email(to, subject, body, html=True):
    """
    Send an email through the Supabase Edge Function → Resend pipeline.
    Falls back to Flask-Mail if the edge function is unreachable.
    """
    headers = {"Content-Type": "application/json"}
    if EDGE_FN_SECRET:
        headers["x-edge-secret"] = EDGE_FN_SECRET

    payload = {"to": to, "subject": subject, "html": body if html else f"<pre>{body}</pre>"}

    try:
        r = http_requests.post(SUPABASE_FN_URL, json=payload, headers=headers, timeout=15)
        if r.ok:
            print(f"📧 Email sent to {to} via Supabase Edge Function")
            return
        print(f"⚠️ Edge Function returned {r.status_code}: {r.text}")
    except Exception as e:
        print(f"⚠️ Edge Function unreachable: {e}")

    # Fallback: try Flask-Mail (works with MailHog locally)
    try:
        from flask_mail import Message
        from backend.extensions import mail

        if html:
            msg = Message(subject=subject, recipients=[to], html=body)
        else:
            msg = Message(subject=subject, recipients=[to], body=body)
        mail.send(msg)
        print(f"📧 Email sent to {to} via Flask-Mail (fallback)")
    except Exception as e:
        print(f"⚠️ Email to {to} FAILED (both methods): {e}")

