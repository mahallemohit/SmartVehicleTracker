import cv2
import face_recognition
import os
import csv
from datetime import datetime, timedelta

# 🔧 Setup folders and CSV
os.makedirs("faces", exist_ok=True)
if not os.path.exists("entry_log.csv"):
    with open("entry_log.csv", "w", newline="") as log:
        writer = csv.writer(log)
        writer.writerow(["Timestamp", "Mode", "Plate", "Face Detected", "Name", "Status"])

# 📁 Load known faces
known_encodings = []
known_names = []

for filename in os.listdir("known_faces"):
    if filename.endswith(".jpg"):
        image = face_recognition.load_image_file(f"known_faces/{filename}")
        encoding = face_recognition.face_encodings(image)[0]
        known_encodings.append(encoding)
        known_names.append(os.path.splitext(filename)[0])  # Remove .jpg

# 🎥 Start camera
cap = cv2.VideoCapture(0)

# 🧊 Cooldown settings
cooldown_duration = timedelta(seconds=10)
last_logged_time = datetime.min
cooldown_active = False

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
    now = datetime.now()

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        matches = face_recognition.compare_faces(known_encodings, face_encoding)
        name = "Unknown"
        status = "unauth"

        if True in matches:
            match_index = matches.index(True)
            name = known_names[match_index]
            status = "auth"

        # 🧊 Cooldown check
        if now - last_logged_time < cooldown_duration:
            if not cooldown_active:
                print("🛑 Skipped duplicate face (cooldown active)")
                cooldown_active = True
            break

        # 🖼️ Draw box and label
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # 📝 Save snapshot with status in filename
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"faces/face_{timestamp}_{name}_{status}.jpg"
        cv2.imwrite(filename, frame[top:bottom, left:right])

        # 📝 Log entry
        with open("entry_log.csv", "a", newline="") as log:
            writer = csv.writer(log)
            writer.writerow([
                timestamp,
                "Face Only",
                "-",
                "Yes",
                name,
                "Authorized" if status == "auth" else "Unauthorized"
            ])

        last_logged_time = now
        cooldown_active = False
        break  # Log only one face per frame

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
