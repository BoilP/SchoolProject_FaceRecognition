import cv2

def draw_boxes(frame, detections):
    for d in detections:
        left, top, right, bottom = d["box"]
        name = d.get("name", "unknown")

        is_intruder = name.lower() == "unknown"

        # Decide color
        color = (0, 0, 255) if is_intruder else (0, 255, 0)

        # Decide label
        label = "Intruder" if is_intruder else name

        # Draw
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(
            frame,
            label,
            (left, max(top - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )