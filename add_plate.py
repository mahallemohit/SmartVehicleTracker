import sqlite3

# 🔁 Change this plate number whenever you want to add a new one
new_plate = "TR03MF4477"

# Connect to the database
conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

# Insert the plate into registered_vehicles
cursor.execute("INSERT OR IGNORE INTO registered_vehicles (plate_number) VALUES (?)", (new_plate,))

conn.commit()
conn.close()

print(f"✅ Plate {new_plate} added to registered_vehicles!")
