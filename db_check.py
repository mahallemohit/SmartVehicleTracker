import sqlite3

conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

# 🎯 Show all tables
print("\n📋 Tables in vehicles.db:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    print(" -", table[0])

# 🧾 Show recent logs
print("\n🧾 Recent Entries from vehicle_logs:")
try:
    cursor.execute("SELECT plate_number, status, timestamp FROM vehicle_logs ORDER BY id DESC LIMIT 5")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"  {row[0]} | {row[1]} | {row[2]}")
    else:
        print("  🚫 No entries logged yet.")
except Exception as e:
    print("⚠️ vehicle_logs table missing or malformed:", e)

# 📋 Show all registered plates
print("\n🔐 Registered Plates:")
try:
    cursor.execute("SELECT plate_number FROM registered_vehicles ORDER BY plate_number ASC")
    registered = cursor.fetchall()
    if registered:
        for plate in registered:
            print("  -", plate[0])
    else:
        print("  🚫 No plates registered yet.")
except Exception as e:
    print("⚠️ registered_vehicles table issue:", e)

conn.close()
