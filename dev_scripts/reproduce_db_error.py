import os
from pathlib import Path
from dotenv import load_dotenv

# Simulate backend/config.py logic
BASE_DIR = Path(__file__).resolve().parent

print(f"Script location: {Path(__file__).resolve()}")
print(f"BASE_DIR: {BASE_DIR}")

# Path logic from config.py
db_path_path = BASE_DIR / 'instance' / 'parking_app.db'
db_path_str = str(db_path_path)

print(f"DB Path (Path object): {db_path_path}")
print(f"DB Path (String): {db_path_str}")
print(f"Does directory exist? {db_path_path.parent.exists()}")
print(f"Does file exist? {db_path_path.exists()}")

# Try to connect using SQLAlchemy logic
try:
    from sqlalchemy import create_engine
    
    # URI from config.py
    uri = f"sqlite:///{db_path_str}"
    print(f"Testing URI: {uri}")
    
    engine = create_engine(uri)
    connection = engine.connect()
    print("✅ Connection successful!")
    connection.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
