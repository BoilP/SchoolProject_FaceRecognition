import cv2
import pickle
import face_recognition
import numpy as np

class FaceRecognizer:
    def __init__(self, encodings_path="models/face_encodings.pkl", tolerance=0.5):
        with open(encodings_path, "rb") as f:
            data = pickle.load(f)

        self.known_encodings = data["encodings"]
        self.known_names = data["names"]
        self.tolerance = tolerance

    def recognize_faces(self, frame_bgr, scale=0.5):
        small_frame = frame_bgr
        if scale != 1.0:
            small_frame = cv2.resize(frame_bgr, (0, 0), fx=scale, fy=scale)

        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        rgb_small = np.ascontiguousarray(rgb_small)

        locations = face_recognition.face_locations(rgb_small, model="hog")
        encodings = face_recognition.face_encodings(rgb_small, locations)

        results = []

        for (top, right, bottom, left), encoding in zip(locations, encodings):
            distances = face_recognition.face_distance(self.known_encodings, encoding)

            name = "unknown"
            distance = 1.0

            if len(distances) > 0:
                best_idx = int(np.argmin(distances))
                best_distance = float(distances[best_idx])

                if best_distance <= self.tolerance:
                    name = self.known_names[best_idx]
                    distance = best_distance
                else:
                    distance = best_distance

            if scale != 1.0:
                top = int(top / scale)
                right = int(right / scale)
                bottom = int(bottom / scale)
                left = int(left / scale)

            results.append({
                "name": name,
                "distance": distance,
                "box": (left, top, right, bottom),
            })

        return results