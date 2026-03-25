import cv2
import csv
import os
from datetime import datetime, timedelta

# 🔧 Ensure snapshot folder exists
os.makedirs("faces", exist_ok=True)

# 🔧 Ensure CSV log file exists with headers
if not os.path.exists("entry_log.csv"):
    with open("entry_log.csv", "w", newline="") as log:
        writer = csv.writer(log)
        writer.writerow(["Timestamp", "Mode", "Plate", "Face Detected", "Status"])

# 📦 Load Haar cascade for face detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# 🎥 Start video capture
cap = cv2.VideoCapture(0)

# 🧊 Cooldown settings
cooldown_duration = timedelta(seconds=10)
last_logged_time = datetime.min

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
    face_detected = False
    now = datetime.now()

    for (x, y, w, h) in faces:
        face_detected = True

        # 🧊 Check cooldown
        if now - last_logged_time < cooldown_duration:
            print("🛑 Skipped duplicate face (cooldown active)")
            break  # Skip logging and saving

        # 🖼️ Draw rectangle and save cropped face
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
        face_crop = frame[y:y+h, x:x+w]
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        cv2.imwrite(f"faces/face_{timestamp}.jpg", face_crop)

        # 📝 Log detection
        with open("entry_log.csv", "a", newline="") as log:
            writer = csv.writer(log)
            writer.writerow([
                timestamp,
                "Face Only",
                "-",
                "Yes",
                "Unauthorized"
            ])

        last_logged_time = now  # Update cooldown timer
        break  # Log only one face per frame

    cv2.imshow("Face Detection", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
