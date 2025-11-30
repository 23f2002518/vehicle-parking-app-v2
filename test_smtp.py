import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

# Get credentials
username = os.getenv("MAIL_USERNAME")
password = os.getenv("MAIL_PASSWORD")

print(f"Testing SMTP connection...")
print(f"Username: {username}")
print(f"Password length: {len(password) if password else 0} characters")
print(f"Password (first 4 chars): {password[:4] if password else 'None'}...")

try:
    # Try to connect to Gmail SMTP
    print("\n🔌 Connecting to smtp.gmail.com:587...")
    server = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
    
    print("✅ Connected! Starting TLS...")
    server.starttls()
    
    print("🔐 Logging in...")
    server.login(username, password)
    
    print("✅ Login successful!")
    print("📧 Sending test email...")
    
    # Send test email
    msg = MIMEText("Test email from Python!")
    msg['Subject'] = 'SMTP Test Success'
    msg['From'] = username
    msg['To'] = username
    
    server.send_message(msg)
    server.quit()
    
    print("✅✅✅ EMAIL SENT SUCCESSFULLY!")
    print(f"Check inbox: {username}")
    
except smtplib.SMTPAuthenticationError as e:
    print(f"\n❌ Authentication Failed!")
    print(f"Error: {e}")
    print("\nPossible issues:")
    print("1. App password is incorrect")
    print("2. App password is for a different Gmail account")
    print("3. 2-Step Verification not enabled")
    
except Exception as e:
    print(f"\n❌ Connection Error!")
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    print("\nPossible issues:")
    print("1. Firewall blocking port 587")
    print("2. No internet connection")
    print("3. Gmail SMTP service down")
