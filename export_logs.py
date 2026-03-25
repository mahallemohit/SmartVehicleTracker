import sqlite3
import csv
from datetime import datetime

def export_logs_to_csv():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT plate_number, status, timestamp
        FROM vehicle_logs
        ORDER BY timestamp DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("🚫 No logs to export.")
        return

    filename = f"plate_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Plate Number", "Status", "Timestamp"])  # Header
        writer.writerows(rows)

    print(f"✅ Logs exported to {filename}")

if __name__ == "__main__":
    export_logs_to_csv()
