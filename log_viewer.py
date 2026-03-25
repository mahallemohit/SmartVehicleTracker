import sqlite3

def view_logs():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()

    print("\n📋 Last 10 Entries from vehicle_logs:\n")

    cursor.execute("""
        SELECT plate_number, status, timestamp
        FROM vehicle_logs
        ORDER BY id DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()

    if rows:
        for row in rows:
            plate, status, timestamp = row
            emoji = "✅" if status == "Authorized" else "🚨"
            print(f"{emoji} {plate} | {status} | {timestamp}")
    else:
        print("🚫 No logs found.")

    conn.close()

if __name__ == "__main__":
    view_logs()

