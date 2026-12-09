
import argparse
import time

import cv2

if __package__:
    from .camera import open_camera
    from .profile_storage import save_profile
else:
    from camera import open_camera
    from profile_storage import save_profile

SAMPLE_COUNT = 30
SAMPLE_INTERVAL = 0.5

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


def register_face(camera_index=0, backend="opencv"):

    print("=== TAAT Care Face Registration ===")

    name = input("Enter your name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    print("\nPrivacy Notice:")
    print("Your face samples will be stored locally.")
    print("Samples will be encrypted before storage.")
    print("Registration is voluntary.")
    print("You can request deletion of your profile.")
    print("Your samples will not be uploaded to GitHub.")
    print("Only register your own face.")

    consent = input(
        "\nDo you consent to face registration? (yes/no): "
    ).strip().lower()

    if consent != "yes":
        print("Consent not provided.")
        print("Registration cancelled.")
        return

    if face_detector.empty():
        print("Error: Face detection model not loaded.")
        return

    camera = None

    samples = []
    last_capture = 0
    window_name = "TAAT Care - Face Registration"

    try:
        camera = open_camera(camera_index, backend)

        if not camera.isOpened():
            print("Error: Camera could not be opened.")
            return

        print("Camera opened successfully.")
        print("Keep only your face in front of the camera.")
        print("Press Q or Esc to cancel.")

        while len(samples) < SAMPLE_COUNT:

            success, frame = camera.read()

            if not success or frame is None:
                print("Error: Could not read camera frame.")
                return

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

            for x, y, w, h in faces:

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

            cv2.imshow(window_name, frame)

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), ord("Q"), 27):
                print("Registration cancelled.")
                return

            if cv2.getWindowProperty(
                window_name,
                cv2.WND_PROP_VISIBLE
            ) < 1:
                print("Registration cancelled.")
                return

        camera.release()
        camera = None
        cv2.destroyAllWindows()

        print("\nFace sample collection completed.")
        print(f"Total samples: {len(samples)}")

        confirmation = input(
            "Save encrypted face profile? (yes/no): "
        ).strip().lower()

        if confirmation != "yes":
            print("Profile not saved.")
            return

        profile_id = save_profile(
            name,
            True,
            samples
        )

        print("\nRegistration successful.")
        print("Encrypted profile saved: True")
        print("Profile ID:", profile_id)
        print("Keep this ID for profile deletion.")

    except KeyboardInterrupt:
        print("\nRegistration cancelled.")

    except Exception as error:
        print("Registration failed:", error)

    finally:

        if camera is not None:
            camera.release()
        cv2.destroyAllWindows()
        samples.clear()

        print("Temporary sample list cleared.")
        print("Camera closed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Register your face with TAAT Care.")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--backend", choices=("opencv", "picamera2"), default="opencv")
    args = parser.parse_args()
    if args.camera < 0:
        parser.error("--camera must be a nonnegative index")
    register_face(args.camera, args.backend)
