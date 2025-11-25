from flask_mail import Message
from backend.app import mail

def send_email(to, subject, body):
    msg = Message(
        subject=subject,
        recipients=[to],
        body=body
    )
    mail.send(msg)
