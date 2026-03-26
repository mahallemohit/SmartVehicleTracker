# Smart Vehicle Tracker 🚗

A real-time computer vision system built with **Python, OpenCV, Tesseract OCR, and Flask**.  
It detects and recognizes vehicle license plates, captures faces, and logs entries into an **SQLite database**.  
Includes a modern dashboard interface to view recent vehicle entries, authorized plates, and captured faces, with live camera streaming and start/stop controls.

---

## ✨ Features
- Real-time **license plate recognition** using Haar cascades + Tesseract OCR
- **Face detection and capture** with cooldown logic
- **Authorization system**: compares detected plates against registered vehicles
- **SQLite database logging** for plates, faces, and timestamps
- **Flask dashboard** with navigation tabs (Dashboard, Logs, Settings, Recent Entries, Faces Captured, Authorized Plates)
- **Camera control**: start/stop live feed directly from the web interface
- Correct **local timestamps (IST)** for all logs

---

## 🛠️ Tech Stack
- **Python** (OpenCV, Tesseract, SQLite, Flask)
- **Frontend**: HTML, CSS, Font Awesome
- **Database**: SQLite

---

## 🚀 How to Run
1. Clone the repository:
   git clone https://github.com/mahallemohit/SmartVehicleTracker.git

2.Install dependencies:
   pip install -r requirements.txt

3.Run the app:
   python app.py
   
4.Open browser at:
   http://127.0.0.1:5000/
