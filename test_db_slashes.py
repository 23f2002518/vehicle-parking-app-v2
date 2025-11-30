import os
from pathlib import Path
from sqlalchemy import create_engine

# Simulate backend/config.py logic
BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR / 'instance' / 'parking_app.db'

# Ensure directory exists
os.makedirs(db_path.parent, exist_ok=True)

print(f"DB Path: {db_path}")

# Test 1: With backslashes (Current implementation)
uri_back = f"sqlite:///{str(db_path)}"
print(f"\nTesting URI (Backslashes): {uri_back}")
try:
    engine = create_engine(uri_back)
    conn = engine.connect()
    print("✅ Connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")

# Test 2: With forward slashes (Proposed fix)
uri_fwd = f"sqlite:///{str(db_path).replace(os.sep, '/')}"
print(f"\nTesting URI (Forward Slashes): {uri_fwd}")
try:
    engine = create_engine(uri_fwd)
    conn = engine.connect()
    print("✅ Connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
