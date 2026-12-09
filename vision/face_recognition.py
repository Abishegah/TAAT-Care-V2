import cv2
import numpy as np
import platform

if __package__:
    from .secure_storage import PROFILE_DIR
    from .profile_storage import load_profile, load_samples
else:
    from secure_storage import PROFILE_DIR
    from profile_storage import load_profile, load_samples


MATCH_THRESHOLD = 60.0
MIN_IDENTITY_MARGIN = 8.0
FACE_SIZE = (200, 200)


class FaceRecognizer:

    def __init__(self):

        self.recognizer = (
            cv2.face.LBPHFaceRecognizer_create()
        )

        self.known_people = {}
        self.trained = False
        self.on_scores = None

        self.face_detector = cv2.CascadeClassifier(
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        if self.face_detector.empty():
            raise RuntimeError(
                "Face detection model not loaded."
            )

    def train(self):

        self.trained = False
        self.known_people.clear()

        face_samples = []
        labels = []

        print("Loading encrypted face profiles...")

        PROFILE_DIR.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700,
        )

        for profile_file in sorted(
            PROFILE_DIR.glob("*.enc")
        ):

            profile_id = profile_file.stem

            profile = load_profile(profile_id)
            samples = load_samples(profile_id)

            if not samples:
                continue

            label_id = len(self.known_people)

            self.known_people[label_id] = (
                profile["name"]
            )

            for sample in samples:
                face_samples.append(sample)
                labels.append(label_id)

            print(
                f"Profile loaded: {profile['name']}"
            )

            print(
                f"Samples loaded: {len(samples)}"
            )

        if not face_samples:

            print("No registered face samples found.")
            return False

        self.recognizer.train(
            face_samples,
            np.array(labels, dtype=np.int32)
        )

        self.trained = True

        print("\nLBPH training successful.")

        print(
            f"Registered people: "
            f"{len(self.known_people)}"
        )

        print(
            f"Total training samples: "
            f"{len(face_samples)}"
        )

        face_samples.clear()
        labels.clear()

        return True

    def recognize(self, face_sample):

        if not self.trained:
            return "Unknown", None

        face_sample = cv2.resize(
            face_sample,
            FACE_SIZE
        )

        collector = cv2.face.StandardCollector_create()
        self.recognizer.predict_collect(face_sample, collector)
        results = collector.getResults(True)
        if self.on_scores is not None:
            self.on_scores(results)
        if not results:
            return "Unknown", None

        label, distance = results[0]
        # Compare with a different person, not another sample of the best match.
        runner_up = next(
            (score for other_label, score in results if other_label != label),
            float("inf"),
        )

        if (
            distance <= MATCH_THRESHOLD
            and label in self.known_people
            and runner_up - distance >= MIN_IDENTITY_MARGIN
        ):

            return (
                self.known_people[label],
                distance
            )

        return "Unknown", distance

    def start_camera(self):

        if not self.trained:

            print("Recognition model is not trained.")
            return

        if platform.system() == "Windows":
            backend = cv2.CAP_DSHOW
        else:
            backend = cv2.CAP_ANY

        camera = cv2.VideoCapture(0, backend)

        window_name = (
            "TAAT Care - Face Recognition"
        )

        try:

            if not camera.isOpened():

                print("Error: Camera could not open.")
                return

            print("\nCamera opened successfully.")
            print("Live face recognition started.")
            print("Press Q or Esc to exit.")

            while True:

                success, frame = camera.read()

                if not success or frame is None:

                    print("Could not read camera frame.")
                    break

                gray = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2GRAY
                )

                faces = self.face_detector.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(60, 60)
                )

                for x, y, w, h in faces:

                    face_sample = gray[
                        y:y+h,
                        x:x+w
                    ]

                    name, distance = self.recognize(
                        face_sample
                    )

                    if name == "Unknown":
                        color = (0, 165, 255)
                    else:
                        color = (0, 255, 0)

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x+w, y+h),
                        color,
                        2
                    )

                    display_text = name

                    if distance is not None:

                        display_text += (
                            f" | Distance: {distance:.1f}"
                        )

                    cv2.putText(
                        frame,
                        display_text,
                        (x, max(20, y-10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        color,
                        2
                    )

                cv2.putText(
                    frame,
                    f"Faces: {len(faces)}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2
                )

                cv2.imshow(
                    window_name,
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), ord("Q"), 27):
                    break

                if cv2.getWindowProperty(
                    window_name,
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

        finally:

            camera.release()
            cv2.destroyAllWindows()

            print("Camera closed successfully.")


if __name__ == "__main__":

    print("=== TAAT Care Face Recognition ===")

    try:

        recognizer = FaceRecognizer()

        if recognizer.train():

            recognizer.start_camera()

    except KeyboardInterrupt:

        print("\nRecognition stopped.")

    except Exception as error:

        print("Recognition failed:", error)
        raise SystemExit(1)
