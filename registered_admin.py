# registered_admin.py

import sqlite3

DB_PATH = "vehicles.db"

def show_all_registered():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT plate_number FROM registered_vehicles ORDER BY plate_number ASC")
    plates = cursor.fetchall()
    conn.close()

    print("\n🔐 Authorized Plates:")
    if plates:
        for p in plates:
            print("-", p[0])
    else:
        print("⚠️ No plates registered yet.")

def add_new_plate():
    plate = input("🔹 Enter plate to register (e.g. MH12AB1234): ").strip().upper()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO registered_vehicles (plate_number) VALUES (?)", (plate,))
        conn.commit()
        print("✅ Plate registered.")
    except sqlite3.IntegrityError:
        print("⚠️ Plate already exists.")
    conn.close()

def remove_plate():
    plate = input("🔸 Enter plate to remove: ").strip().upper()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM registered_vehicles WHERE plate_number = ?", (plate,))
    conn.commit()
    conn.close()
    print("🗑️ Plate removed if it existed.")

def menu():
    while True:
        print("\n📋 Registered Vehicles Admin Menu")
        print("1. View All Registered Plates")
        print("2. Add New Plate")
        print("3. Remove Plate")
        print("4. Exit")

        choice = input("👉 Select option [1-4]: ").strip()

        if choice == "1":
            show_all_registered()
        elif choice == "2":
            add_new_plate()
        elif choice == "3":
            remove_plate()
        elif choice == "4":
            print("👋 Exiting admin tool.")
            break
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    menu()
