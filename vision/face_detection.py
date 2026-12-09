
"""TAAT Care camera testing and human face detection."""

import argparse
import sys

import cv2

if __package__:
    from .camera import open_camera
else:
    from camera import open_camera


def detect_faces(classifier, frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    return classifier.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(40, 40)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Camera index"
    )

    parser.add_argument(
        "--probe",
        action="store_true",
        help="Test camera without opening a preview"
    )

    parser.add_argument("--backend", choices=("opencv", "picamera2"), default="opencv")
    args = parser.parse_args()

    if args.camera < 0:
        parser.error("Camera index must be zero or positive.")

    camera = None
    window_open = False

    try:
        camera = open_camera(args.camera, args.backend)
        if not camera.isOpened():
            print("Error: Camera could not be opened.")
            return 1

        print("Camera opened successfully.")

        if args.probe:
            success, frame = camera.read()

            if not success or frame is None:
                print("Error: Could not read camera frame.")
                return 1

            height, width = frame.shape[:2]

            print(f"Camera resolution: {width} x {height}")
            print("Camera probe successful.")
            return 0

        model_path = (
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        classifier = cv2.CascadeClassifier(model_path)

        if classifier.empty():
            print("Error: Face detection model not loaded.")
            return 1

        window_name = "TAAT Care - Face Detection"

        print("Face detection started.")
        print("Press Q or Esc to exit.")

        while True:
            success, frame = camera.read()

            if not success or frame is None:
                print("Error: Could not read camera frame.")
                return 1

            faces = detect_faces(classifier, frame)

            for x, y, w, h in faces:
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Face Detected",
                    (x, max(20, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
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

            cv2.imshow(window_name, frame)
            window_open = True

            key = cv2.waitKey(1) & 0xFF

            if key in (27, ord("q"), ord("Q")):
                return 0

            if cv2.getWindowProperty(
                window_name,
                cv2.WND_PROP_VISIBLE
            ) < 1:
                return 0

    except KeyboardInterrupt:
        return 0

    except (ImportError, OSError, RuntimeError, cv2.error) as error:
        print(f"Camera error: {error}", file=sys.stderr)
        return 1

    finally:
        if camera is not None:
            camera.release()

        if window_open:
            cv2.destroyAllWindows()

        print("Camera closed successfully.")


if __name__ == "__main__":
    raise SystemExit(main())
