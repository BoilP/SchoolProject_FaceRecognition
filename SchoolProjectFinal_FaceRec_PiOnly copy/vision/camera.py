import time
from picamera2 import Picamera2


class Camera:
    def __init__(self, width=640, height=480):
        cameras = Picamera2.global_camera_info()
        if not cameras:
            raise RuntimeError("No Pi camera detected.")

        self.picam2 = Picamera2()
        config = self.picam2.create_preview_configuration(
            main={"format": "BGR888", "size": (width, height)}
        )
        self.picam2.configure(config)
        self.picam2.start()
        time.sleep(1)

    def get_frame(self):
        try:
            frame = self.picam2.capture_array()
            return frame
        except Exception as e:
            print(f"[CAMERA] Failed to read frame from camera: {e}")
            return None

    def release(self):
        if self.picam2 is not None:
            self.picam2.stop()