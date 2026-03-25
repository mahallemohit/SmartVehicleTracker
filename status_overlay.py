# status_overlay.py

import cv2

def draw_plate_status(frame, plate, status, x, y, w, h):
    color = (0, 255, 0) if status == "Authorized" else (0, 0, 255)
    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
    cv2.putText(frame, f"{status}: {plate}", (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
