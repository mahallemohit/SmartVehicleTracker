# send_alert.py

import smtplib
from email.message import EmailMessage

def send_email_alert(plate_number, snapshot_path):
    msg = EmailMessage()
    msg["Subject"] = f"⚠️ Unauthorized Vehicle Detected: {plate_number}"
    msg["From"] = "your_email@example.com"
    msg["To"] = "security@example.com"
    msg.set_content(f"Vehicle {plate_number} detected. Snapshot: {snapshot_path}")

    # Attach image if available
    with open(snapshot_path, "rb") as f:
        img_data = f.read()
        msg.add_attachment(img_data, maintype="image", subtype="jpeg", filename=snapshot_path)

    try:
        with smtplib.SMTP("smtp.example.com", 587) as server:
            server.starttls()
            server.login("your_email@example.com", "your_password")
            server.send_message(msg)
            print("✅ Alert email sent.")
    except Exception as e:
        print(f"❌ Failed to send alert: {e}")
