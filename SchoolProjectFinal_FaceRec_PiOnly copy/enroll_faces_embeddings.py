import os
import pickle
import face_recognition

KNOWN_DIR = "faces/known"
OUTPUT_PATH = "models/face_encodings.pkl"

def load_image_paths(root_dir):
    people = []
    for name in sorted(os.listdir(root_dir)):
        person_dir = os.path.join(root_dir, name)
        if not os.path.isdir(person_dir):
            continue
        images = [
            os.path.join(person_dir, f)
            for f in os.listdir(person_dir)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]
        if images:
            people.append((name, sorted(images)))
    return people

def main():
    os.makedirs("models", exist_ok=True)

    known_encodings = []
    known_names = []

    people = load_image_paths(KNOWN_DIR)
    if not people:
        raise RuntimeError(f"No person folders found in {KNOWN_DIR}")

    used = skipped = 0

    for person_name, image_paths in people:
        print(f"\n[INFO] Processing: {person_name}")
        for path in image_paths:
            try:
                image = face_recognition.load_image_file(path)
                encodings = face_recognition.face_encodings(image)

                if len(encodings) != 1:
                    print(f"[SKIP] {os.path.basename(path)} -> faces found: {len(encodings)}")
                    skipped += 1
                    continue

                known_encodings.append(encodings[0])
                known_names.append(person_name)
                used += 1

            except Exception as e:
                print(f"[SKIP] {os.path.basename(path)} -> {e}")
                skipped += 1

    if used < 5:
        raise RuntimeError("Too few valid encodings for training.")

    data = {
        "encodings": known_encodings,
        "names": known_names,
    }

    with open(OUTPUT_PATH, "wb") as f:
        pickle.dump(data, f)

    print("\n--- Enrollment Summary ---")
    print(f"Used:    {used}")
    print(f"Skipped: {skipped}")
    print(f"Saved:   {OUTPUT_PATH}")

if __name__ == "__main__":
    main()