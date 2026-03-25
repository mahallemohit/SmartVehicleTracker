# from flask import Flask, render_template_string, request, redirect, Response, send_from_directory
# import sqlite3
# import cv2
# import pytesseract
# import re
# import winsound
# from collections import Counter
# import os
# from datetime import datetime, timedelta

# app = Flask(__name__)

# # Path to Tesseract OCR
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# # Haar Cascades
# face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
# plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_russian_plate_number.xml")

# # Global camera control
# camera_active = False
# camera = None
# seen_once = set()

# # Ensure face folder exists
# os.makedirs("faces", exist_ok=True)

# # Cool‑down trackers
# last_face_time = None
# last_plate_times = {}
# cooldown = timedelta(seconds=10)   # adjust here (10s)

# # ✅ Route to serve style.css directly from root
# @app.route('/style.css')
# def serve_css():
#     return send_from_directory('.', 'style.css')

# # Fetch recent logs
# def get_vehicle_logs():
#     conn = sqlite3.connect("vehicles.db")
#     cursor = conn.cursor()
#     cursor.execute("SELECT plate_number, status, timestamp FROM vehicle_logs ORDER BY timestamp DESC LIMIT 10")
#     logs = cursor.fetchall()
#     conn.close()
#     return logs

# @app.route("/")
# def index():
#     logs = get_vehicle_logs()
#     with open("index.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html, logs=logs)

# @app.route("/logs")
# def logs():
#     logs = get_vehicle_logs()
#     with open("logs.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html, logs=logs)

# @app.route("/settings")
# def settings():
#     with open("settings.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html)

# # ✅ New routes for extra pages
# @app.route("/recent_entries")
# def recent_entries():
#     logs = get_vehicle_logs()
#     with open("recent_entries.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html, logs=logs)

# @app.route("/faces")
# def faces():
#     conn = sqlite3.connect("vehicles.db")
#     cursor = conn.cursor()
#     cursor.execute("CREATE TABLE IF NOT EXISTS face_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, image_path TEXT)")
#     cursor.execute("SELECT timestamp, image_path FROM face_logs ORDER BY timestamp DESC LIMIT 10")
#     faces = cursor.fetchall()
#     conn.close()
#     with open("faces.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html, faces=faces)

# @app.route("/authorized")
# def authorized():
#     conn = sqlite3.connect("vehicles.db")
#     cursor = conn.cursor()
#     cursor.execute("SELECT plate_number, timestamp FROM vehicle_logs WHERE status='Authorized' ORDER BY timestamp DESC LIMIT 10")
#     authorized = cursor.fetchall()
#     conn.close()
#     with open("authorized.html", "r", encoding="utf-8") as f:
#         html = f.read()
#     return render_template_string(html, authorized=authorized)

# # ✅ Route to serve images directly from faces/ folder
# @app.route('/faces_storage/<filename>')
# def serve_face(filename):
#     return send_from_directory('faces', filename)

# @app.route("/add_plate", methods=["POST"])
# def add_plate():
#     plate = request.form["plate"]
#     conn = sqlite3.connect("vehicles.db")
#     cursor = conn.cursor()
#     cursor.execute("INSERT INTO registered_vehicles (plate_number) VALUES (?)", (plate,))
#     conn.commit()
#     conn.close()
#     return redirect("/settings")

# @app.route("/remove_plate", methods=["POST"])
# def remove_plate():
#     plate = request.form["plate_remove"]
#     conn = sqlite3.connect("vehicles.db")
#     cursor = conn.cursor()
#     cursor.execute("DELETE FROM registered_vehicles WHERE plate_number = ?", (plate,))
#     conn.commit()
#     conn.close()
#     return redirect("/settings")

# @app.route("/start_camera", methods=["POST"])
# def start_camera():
#     global camera_active, camera
#     if not camera_active:
#         camera = cv2.VideoCapture(0)
#         camera_active = True
#     return redirect("/")

# @app.route("/stop_camera", methods=["POST"])
# def stop_camera():
#     global camera_active, camera
#     if camera_active and camera is not None:
#         camera.release()
#         camera = None
#         camera_active = False
#     return redirect("/")

# @app.route("/video_feed")
# def video_feed():
#     def gen_frames():
#         global camera_active, camera, seen_once, last_face_time, last_plate_times
#         while camera_active and camera is not None:
#             success, frame = camera.read()
#             if not success:
#                 break

#             gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#             now = datetime.now()

#             # ✅ Face Detection with Cool‑Down
#             faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
#             for (x, y, w, h) in faces:
#                 cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
#                 cv2.putText(frame, "Face Detected", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)

#                 if last_face_time is None or (now - last_face_time) > cooldown:
#                     last_face_time = now
#                     face_crop = frame[y:y+h, x:x+w]
#                     timestamp = now.strftime("%Y%m%d_%H%M%S")
#                     face_filename = f"face_{timestamp}.jpg"
#                     face_path = os.path.join("faces", face_filename)
#                     cv2.imwrite(face_path, face_crop)

#                     conn = sqlite3.connect("vehicles.db")
#                     cursor = conn.cursor()
#                     cursor.execute("CREATE TABLE IF NOT EXISTS face_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, image_path TEXT)")
#                     cursor.execute("INSERT INTO face_logs (timestamp, image_path) VALUES (?, ?)", (timestamp, face_filename))
#                     conn.commit()
#                     conn.close()

#             # ✅ Plate Detection with Cool‑Down
#             plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 20))
#             detected_texts = []

#             for (x, y, w, h) in plates:
#                 roi = gray[y:y + h, x:x + w]
#                 thresh = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
#                 text = pytesseract.image_to_string(thresh, config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
#                 matches = re.findall(r"[A-Z]{2}\d{2}[A-Z]{2}\d{4}", text.strip())
#                 if matches:
#                     detected_texts.extend(matches)
#                 cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

#             if detected_texts:
#                 plate_counts = Counter(detected_texts)
#                 final_plate = plate_counts.most_common(1)[0][0]
#                 clean_plate = final_plate.replace(" ", "").upper()

#                 if clean_plate not in last_plate_times or (now - last_plate_times[clean_plate]) > cooldown:
#                     last_plate_times[clean_plate] = now

#                     conn = sqlite3.connect("vehicles.db")
#                     cursor = conn.cursor()
#                     cursor.execute("SELECT * FROM registered_vehicles WHERE plate_number = ?", (clean_plate,))
#                     registered = cursor.fetchone()
#                     status = "Authorized" if registered else "Unauthorized"
#                     cursor.execute("INSERT INTO vehicle_logs (plate_number, status, timestamp) VALUES (?, ?, datetime('now'))", (clean_plate, status))
#                     conn.commit()
#                     conn.close()

#                     if registered:
#                         cv2.putText(frame, f"AUTHORIZED: {clean_plate}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
#                     else:
#                         cv2.putText(frame, f"ALERT! {clean_plate} - Not Registered", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
#                         winsound.Beep(1000, 500)

#             # Encode frame for streaming
#             ret, buffer = cv2.imencode('.jpg', frame)
#             frame = buffer.tobytes()
#             yield (b'--frame\r\n'
#                    b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

#     return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# if __name__ == "__main__":
#     app.run(debug=True)


from flask import Flask, render_template_string, request, redirect, Response, send_from_directory
import sqlite3
import cv2
import pytesseract
import re
import winsound
from collections import Counter
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Path to Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Haar Cascades
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_russian_plate_number.xml")

# Global camera control
camera_active = False
camera = None
seen_once = set()

# Ensure face folder exists
os.makedirs("faces", exist_ok=True)

# Cool‑down trackers
last_face_time = None
last_plate_times = {}
cooldown = timedelta(seconds=10)   # adjust here (10s)

# ✅ Route to serve style.css directly from root
@app.route('/style.css')
def serve_css():
    return send_from_directory('.', 'style.css')

# Fetch recent logs
def get_vehicle_logs():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT plate_number, status, timestamp FROM vehicle_logs ORDER BY timestamp DESC LIMIT 10")
    logs = cursor.fetchall()
    conn.close()
    return logs

@app.route("/")
def index():
    logs = get_vehicle_logs()
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html, logs=logs)

@app.route("/logs")
def logs():
    logs = get_vehicle_logs()
    with open("logs.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html, logs=logs)

@app.route("/settings")
def settings():
    with open("settings.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html)

@app.route("/recent_entries")
def recent_entries():
    logs = get_vehicle_logs()
    with open("recent_entries.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html, logs=logs)

@app.route("/faces")
def faces():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS face_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, image_path TEXT)")
    cursor.execute("SELECT timestamp, image_path FROM face_logs ORDER BY timestamp DESC LIMIT 10")
    faces = cursor.fetchall()
    conn.close()
    with open("faces.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html, faces=faces)

@app.route("/authorized")
def authorized():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT plate_number, timestamp FROM vehicle_logs WHERE status='Authorized' ORDER BY timestamp DESC LIMIT 10")
    authorized = cursor.fetchall()
    conn.close()
    with open("authorized.html", "r", encoding="utf-8") as f:
        html = f.read()
    return render_template_string(html, authorized=authorized)

@app.route('/faces_storage/<filename>')
def serve_face(filename):
    return send_from_directory('faces', filename)

@app.route("/add_plate", methods=["POST"])
def add_plate():
    plate = request.form["plate"]
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO registered_vehicles (plate_number) VALUES (?)", (plate,))
    conn.commit()
    conn.close()
    return redirect("/settings")

@app.route("/remove_plate", methods=["POST"])
def remove_plate():
    plate = request.form["plate_remove"]
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM registered_vehicles WHERE plate_number = ?", (plate,))
    conn.commit()
    conn.close()
    return redirect("/settings")

@app.route("/start_camera", methods=["POST"])
def start_camera():
    global camera_active, camera
    if not camera_active:
        camera = cv2.VideoCapture(0)
        camera_active = True
    return redirect("/")

@app.route("/stop_camera", methods=["POST"])
def stop_camera():
    global camera_active, camera
    if camera_active and camera is not None:
        camera.release()
        camera = None
        camera_active = False
    return redirect("/")

@app.route("/video_feed")
def video_feed():
    def gen_frames():
        global camera_active, camera, seen_once, last_face_time, last_plate_times
        while camera_active and camera is not None:
            success, frame = camera.read()
            if not success:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            now = datetime.now()  # ✅ Local time

            # Face Detection
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                cv2.putText(frame, "Face Detected", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)

                if last_face_time is None or (now - last_face_time) > cooldown:
                    last_face_time = now
                    face_crop = frame[y:y+h, x:x+w]
                    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
                    face_filename = f"face_{timestamp.replace(':','').replace(' ','_')}.jpg"
                    cv2.imwrite(os.path.join("faces", face_filename), face_crop)

                    conn = sqlite3.connect("vehicles.db")
                    cursor = conn.cursor()
                    cursor.execute("CREATE TABLE IF NOT EXISTS face_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, image_path TEXT)")
                    cursor.execute("INSERT INTO face_logs (timestamp, image_path) VALUES (?, ?)", (timestamp, face_filename))
                    conn.commit()
                    conn.close()

            # Plate Detection
            plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 20))
            detected_texts = []

            for (x, y, w, h) in plates:
                roi = gray[y:y + h, x:x + w]
                thresh = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
                text = pytesseract.image_to_string(thresh, config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
                matches = re.findall(r"[A-Z]{2}\d{2}[A-Z]{2}\d{4}", text.strip())
                if matches:
                    detected_texts.extend(matches)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            if detected_texts:
                plate_counts = Counter(detected_texts)
                final_plate = plate_counts.most_common(1)[0][0]
                clean_plate = final_plate.replace(" ", "").upper()

                if clean_plate not in last_plate_times or (now - last_plate_times[clean_plate]) > cooldown:
                    last_plate_times[clean_plate] = now

                    conn = sqlite3.connect("vehicles.db")
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM registered_vehicles WHERE plate_number = ?", (clean_plate,))
                    registered = cursor.fetchone()
                    status = "Authorized" if registered else "Unauthorized"
                    cursor.execute("INSERT INTO vehicle_logs (plate_number, status, timestamp) VALUES (?, ?, ?)",
                                   (clean_plate, status, now.strftime("%Y-%m-%d %H:%M:%S")))
                    conn.commit()
                    conn.close()

                    if registered:
                        cv2.putText(frame, f"AUTHORIZED: {clean_plate}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    else:
                        cv2.putText(frame, f"ALERT! {clean_plate} - Not Registered", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        winsound.Beep(1000, 500)

            # Encode frame for streaming
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    # ✅ Properly closed Response call
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True)
