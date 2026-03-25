import cv2
import pytesseract
import sqlite3
import re
import winsound
from collections import Counter

# Path to Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Load Haar Cascades
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_russian_plate_number.xml")

# Connect to SQLite database
conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

# Track already processed plates (for one-time logging)
seen_once = set()

# Start video capture
cap = cv2.VideoCapture(0)

print("[INFO] Starting Smart Vehicle Tracker...")

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to read frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Optional: Face Detection
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

    # Plate Detection
    plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 20))
    detected_texts = []

    for (x, y, w, h) in plates:
        roi = gray[y:y + h, x:x + w]
        thresh = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        text = pytesseract.image_to_string(thresh, config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
        matches = re.findall(r"[A-Z]{2}\s?\d{2}\s?[A-Z]{2}\s?\d{4}", text.strip())

        if matches:
            detected_texts.extend(matches)

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    if detected_texts:
        plate_counts = Counter(detected_texts)
        final_plate = plate_counts.most_common(1)[0][0]
        clean_plate = final_plate.replace(" ", "").upper()

        if clean_plate not in seen_once:
            seen_once.add(clean_plate)

            # Log to database
            cursor.execute("INSERT INTO vehicle_logs (plate_number) VALUES (?)", (clean_plate,))
            conn.commit()

            # Check if authorized
            cursor.execute("SELECT * FROM registered_vehicles WHERE plate_number = ?", (clean_plate,))
            registered = cursor.fetchone()

            if registered:
                print(f"✅ AUTHORIZED: {clean_plate}")
                cv2.putText(frame, f"AUTHORIZED: {clean_plate}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                print(f"🚨 ALERT! UNREGISTERED: {clean_plate}")
                cv2.putText(frame, f"ALERT! {clean_plate} - Not Registered", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                # Audible alert for 10 seconds
                for _ in range(10):
                    winsound.Beep(1000, 1000)

            # Display plate
            cv2.putText(frame, f"Plate: {clean_plate}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    cv2.imshow("SmartVehicleTracker", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
conn.close()
cv2.destroyAllWindows()
print("[INFO] Session ended. All resources released.")
