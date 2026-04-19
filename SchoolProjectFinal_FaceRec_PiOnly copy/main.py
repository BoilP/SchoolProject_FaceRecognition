import cv2
from vision.camera import Camera
from alarm.alarm_logic import AlarmLogic
from utils.draw import draw_boxes
from alarm.led import cleanup

def main():
    camera = Camera()
    alarm_logic = AlarmLogic()

    try:
        while True:
            frame = camera.get_frame()
            if frame is None:
                print("[CAMERA] failed to load frame, exiting.")
                break

            results = alarm_logic.process(frame)
            draw_boxes(frame, results)

            cv2.imshow("Alarm Vision System", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        cleanup()

if __name__ == "__main__":
    main()