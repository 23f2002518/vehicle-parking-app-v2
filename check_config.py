from backend.app import create_app
import os

app = create_app()

print("\n--- DEBUG CONFIG ---")
print(f"MAIL_USERNAME from config: '{app.config.get('MAIL_USERNAME')}'")
print(f"MAIL_PASSWORD from config: '{app.config.get('MAIL_PASSWORD')}' (len: {len(str(app.config.get('MAIL_PASSWORD')))})")
print(f"MAIL_DEFAULT_SENDER from config: '{app.config.get('MAIL_DEFAULT_SENDER')}'")
print(f"Environment MAIL_USERNAME: '{os.environ.get('MAIL_USERNAME')}'")
print("--------------------\n")
