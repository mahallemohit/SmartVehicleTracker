import sqlite3
from datetime import datetime

# Insert a log entry into vehicle_logs table
def insert_plate_log(plate_number, status):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()

    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute("""
        INSERT INTO vehicle_logs (plate_number, status, timestamp)
        VALUES (?, ?, ?)
    """, (plate_number, status, timestamp))

    conn.commit()
    conn.close()

# Check if a plate is registered
def is_plate_registered(plate_number):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()

    cursor.execute("SELECT plate_number FROM registered_vehicles WHERE plate_number = ?", (plate_number,))
    result = cursor.fetchone()

    conn.close()
    return result is not None
