import sqlite3

conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS vehicle_logs")

cursor.execute("""
CREATE TABLE vehicle_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT,
    status TEXT,
    timestamp DATETIME
)
""")

conn.commit()
conn.close()
print("✅ vehicle_logs table recreated successfully.")
v