import sqlite3
import os

DB_PATH = os.path.join("instance", "parking_app.db")

def update_schema():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database file not found at {DB_PATH}")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("PRAGMA table_info(reservations)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if "is_paid" in columns:
            print("✅ Column 'is_paid' already exists.")
        else:
            print("⚠️ Column 'is_paid' missing. Adding it now...")
            cursor.execute("ALTER TABLE reservations ADD COLUMN is_paid BOOLEAN DEFAULT 0")
            conn.commit()
            print("✅ Successfully added 'is_paid' column.")
            
        conn.close()
        
    except Exception as e:
        print(f"❌ Error updating database: {e}")

if __name__ == "__main__":
    update_schema()
