import cv2
import pytesseract
import re
import time
from collections import Counter
import winsound  # 🔊 For audio alert

from database_setup import insert_plate_log, is_plate_registered
from cooldown_buffer import is_plate_allowed
from snapshot_saver import save_plate_snapshot
from status_overlay import draw_plate_status
# from send_alert import send_email_alert  # Optional alerts

# 🧠 Set Tesseract OCR path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# 🚦 Load Haar cascade for number plate detection
plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_russian_plate_number.xml")

# 🎥 Start video capture
cap = cv2.VideoCapture(0)
print("🚦 Plate recognition started. Press 'q' to stop.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Camera feed not available.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 20))
    detected_texts = []

    for (x, y, w, h) in plates:
        roi = gray[y:y+h, x:x+w]
        thresh = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        text = pytesseract.image_to_string(
            thresh,
            config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        )
        matches = re.findall(r'[A-Z]{2}\d{2}[A-Z]{2}\d{4}', text.replace(" ", "").strip())

        if matches:
            detected_texts.extend(matches)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

    if detected_texts:
        final_plate = Counter(detected_texts).most_common(1)[0][0]

        if is_plate_allowed(final_plate):
            status = "Authorized" if is_plate_registered(final_plate) else "Unauthorized"
            print(f"📸 Detected Plate: {final_plate} | Status: {status}")

            if status == "Unauthorized":
                print("🔔 Alert: Unauthorized vehicle detected!")
                try:
                    for _ in range(4):
                        winsound.Beep(1000, 1000)  # 4 short beeps = 4 seconds
                except Exception as e:
                    print(f"⚠️ Beep failed: {e}")

            snapshot_path = save_plate_snapshot(gray[y:y+h, x:x+w], final_plate)
            insert_plate_log(final_plate, status)
            draw_plate_status(frame, final_plate, status, x, y, w, h)
        else:
            print(f"🛑 Skipped duplicate: {final_plate} (cooldown active)")

    cv2.imshow("Plate Recognition", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("\n🛑 Detection stopped.")
        break

cap.release()
cv2.destroyAllWindows()
