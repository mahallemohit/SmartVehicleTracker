# csv_export.py

import sqlite3
import csv

def export_logs_to_csv(csv_file="vehicle_logs.csv"):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT plate_number, status, timestamp FROM vehicle_logs")
    rows = cursor.fetchall()
    conn.close()

    with open(csv_file, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Plate Number", "Status", "Timestamp"])
        writer.writerows(rows)
    print(f"✅ Exported {len(rows)} logs to {csv_file}")
