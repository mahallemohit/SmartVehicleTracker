# snapshot_saver.py

import cv2
import os
import time

def save_plate_snapshot(roi, plate_number):
    if not os.path.exists("detected_plates"):
        os.makedirs("detected_plates")
    filename = f"{plate_number}_{int(time.time())}.jpg"
    path = os.path.join("detected_plates", filename)
    cv2.imwrite(path, roi)
    return path
