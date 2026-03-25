import sqlite3

# Connect to the database (creates if it doesn't exist)
conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

# Table for storing detected plates
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicle_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# Table for pre-approved vehicle plate numbers
cursor.execute("""
CREATE TABLE IF NOT EXISTS registered_vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT NOT NULL UNIQUE
)
""")

conn.commit()
conn.close()
print("✅ Tables created successfully!")
