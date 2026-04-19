import os
import cv2
import time

PERSON_NAME = "boil"
SAVE_DIR = os.path.join("faces", "known", PERSON_NAME)
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

os.makedirs(SAVE_DIR, exist_ok=True)

face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam.")

count = 0
last_save_time = 0
save_delay = 0.6  # seconds between saves

print("Press 's' to save a frame when a face is detected.")
print("Press 'a' to auto-capture.")
print("Press 'q' to quit.")

auto_mode = False

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read frame.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    # Draw boxes for preview
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.putText(
        frame,
        f"Saved: {count} | Auto: {'ON' if auto_mode else 'OFF'}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2,
    )

    cv2.imshow("Capture Faces", frame)
    key = cv2.waitKey(1) & 0xFF

    now = time.time()
    face_detected = len(faces) > 0

    if key == ord("q"):
        break

    elif key == ord("a"):
        auto_mode = not auto_mode
        print(f"Auto mode {'ON' if auto_mode else 'OFF'}")

    elif key == ord("s"):
        if face_detected:
            count += 1
            filename = os.path.join(SAVE_DIR, f"{PERSON_NAME}_{count:03d}.jpg")
            cv2.imwrite(filename, frame)
            print(f"Saved: {filename}")
        else:
            print("No face detected, not saved.")

    if auto_mode and face_detected and (now - last_save_time >= save_delay):
        count += 1
        filename = os.path.join(SAVE_DIR, f"{PERSON_NAME}_{count:03d}.jpg")
        cv2.imwrite(filename, frame)
        print(f"Saved: {filename}")
        last_save_time = now

cap.release()
cv2.destroyAllWindows()