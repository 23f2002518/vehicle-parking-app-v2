"""
Quick test script to manually trigger the daily reminder task
"""
from backend.tasks import send_daily_reminders

print("🚀 Manually triggering daily reminder task...")
print("=" * 50)

result = send_daily_reminders()

print("=" * 50)
print(f"✅ Result: {result}")
print("\n📱 Check your Google Chat space for the message!")
