import cv2
import pytesseract
import re

# Set Tesseract OCR path (Windows users update this)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def preprocess_image(image):
    """Enhance image for OCR readability."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  # Convert to grayscale
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)  # Reduce noise
    processed = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return processed

def extract_text(image):
    """Extract number plate text with filtering & regex validation."""
    processed_image = preprocess_image(image)
    config = "--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    text = pytesseract.image_to_string(processed_image, config=config).strip()

    # Remove duplicates & clean extra characters
    unique_words = list(set(text.split()))

    # Use regex to filter **valid number plate formats**
    plate_regex = r'[A-Z]{2}\d{1,2}[A-Z]{1,2}\d{4}'
    valid_plate = [word for word in unique_words if re.match(plate_regex, word)]

    return " ".join(valid_plate) if valid_plate else "No valid plate detected"

if __name__ == "__main__":
    img_path = r"C:\Users\mohit\OneDrive\Desktop\SmartVehicleTracker\sample_plate.jpg"
    img = cv2.imread(img_path)

    if img is None:
        print("Error: Image not found! Check file path.")
    else:
        plate_text = extract_text(img)
        print(f"Detected Plate Number: {plate_text}")
