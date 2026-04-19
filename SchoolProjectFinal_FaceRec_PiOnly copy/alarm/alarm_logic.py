import os
import cv2
import time
from datetime import datetime
from vision.face_recognizer import FaceRecognizer
from alarm.led import authorized, intruder, off

class AlarmLogic:
    def __init__(self, cooldown_seconds=10):
        self.snapshot_dir = "logs"
        os.makedirs(self.snapshot_dir, exist_ok=True)

        self.log_file = os.path.join(self.snapshot_dir, "events.log")
        self.cooldown_seconds = cooldown_seconds
        self.last_trigger_time = 0

        self.face_recognizer = FaceRecognizer(tolerance=0.5)
        self.AUTH_TIMEOUT = 3
        self.authorized_until = 0

        self.INTRUDER_CONFIRM_SECONDS = 2.0
        self.intruder_start_time = None

        self.frame_count = 0
        self.last_results = []

    def process(self, frame):
        now = time.time()
        self.frame_count += 1

        # Process every 2nd frame for speed
        if self.frame_count % 2 == 0:
            self.last_results = self.face_recognizer.recognize_faces(frame, scale=0.5)

        results = self.last_results

        is_authorized = False
        found_face = len(results) > 0

        for result in results:
            name = result["name"]
            distance = result["distance"]

            if name != "unknown":
                is_authorized = True
                self.authorized_until = now + self.AUTH_TIMEOUT
                self.intruder_start_time = None
                break

        if not is_authorized and not found_face and now < self.authorized_until:
            is_authorized = True

        if is_authorized:
            authorized()
        elif found_face:
            intruder()
        else:
            off()

        if found_face and not is_authorized:
            if self.intruder_start_time is None:
                self.intruder_start_time = now

            if now - self.intruder_start_time >= self.INTRUDER_CONFIRM_SECONDS:
                if now - self.last_trigger_time >= self.cooldown_seconds:
                    self.trigger_alarm(frame)
        else:
            self.intruder_start_time = None

        return results

    def trigger_alarm(self, frame):
        now = time.time()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.snapshot_dir}/intruder_{timestamp}.jpg"
        cv2.imwrite(filename, frame)

        with open(self.log_file, "a") as f:
            f.write(
                f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
                f"intruder | snapshot={os.path.basename(filename)}\n"
            )

        print("Alarm triggered")
        self.last_trigger_time = now