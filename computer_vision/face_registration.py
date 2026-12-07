import cv2
import time

from secure_storage import PROFILE_DIR, encrypt_data


SAMPLE_COUNT = 30
SAMPLE_INTERVAL = 0.5

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


def register_face():

    print("=== TAAT Care Face Registration ===")

    name = input("Enter your name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    print("\nPrivacy Notice:")
    print("Your face samples will be used for recognition.")
    print("Registration is voluntary.")
    print("This test keeps samples temporarily in memory.")
    print("No face samples will be saved to disk.")

    consent = input(
        "\nDo you consent to face registration? (yes/no): "
    ).strip().lower()

    if consent != "yes":
        print("Consent not provided. Registration cancelled.")
        return

    print("Consent accepted.")

    if face_detector.empty():
        print("Error: Face detection model could not be loaded.")
        return

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    samples = []
    last_capture = 0

    try:

        if not camera.isOpened():
            print("Error: Camera could not be opened.")
            return

        print("Camera opened successfully.")
        print("Keep only your face in front of the camera.")
        print("Press Q to cancel.")

        while len(samples) < SAMPLE_COUNT:

            success, frame = camera.read()

            if not success:
                print("Error: Could not read camera frame.")
                break

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            faces = face_detector.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(60, 60)
            )

            if len(faces) == 0:

                message = "No face detected"
                color = (0, 0, 255)

            elif len(faces) > 1:

                message = "Multiple faces - capture paused"
                color = (0, 165, 255)

            else:

                message = "Single face detected"
                color = (0, 255, 0)

                x, y, w, h = faces[0]

                current_time = time.monotonic()

                if current_time - last_capture >= SAMPLE_INTERVAL:

                    face_sample = gray[y:y+h, x:x+w]

                    face_sample = cv2.resize(
                        face_sample,
                        (200, 200)
                    )

                    samples.append(face_sample.copy())

                    last_capture = current_time

                    print(
                        f"Sample collected: "
                        f"{len(samples)}/{SAMPLE_COUNT}"
                    )

            for (x, y, w, h) in faces:

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    color,
                    2
                )

            cv2.putText(
                frame,
                message,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            cv2.putText(
                frame,
                f"Samples: {len(samples)}/{SAMPLE_COUNT}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "TAAT Care - Face Registration",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("Registration cancelled.")
                return

        if len(samples) == SAMPLE_COUNT:

            print("\nFace sample collection completed.")
            print(f"Total samples: {len(samples)}")
            print("No samples saved to disk.")

        else:

            print("Face sample collection incomplete.")

    finally:

        camera.release()
        cv2.destroyAllWindows()
        samples.clear()

        print("Temporary sample list cleared.")
        print("Camera closed.")


if __name__ == "__main__":
    register_face()
