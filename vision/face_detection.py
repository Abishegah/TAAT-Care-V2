"""Probe a camera or preview local frontal-face detection."""

import argparse
import sys


def detect_faces(cv2, classifier, frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    return classifier.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default: 0).")
    parser.add_argument("--probe", action="store_true", help="Read one frame without opening a window.")
    args = parser.parse_args()
    if args.camera < 0:
        parser.error("--camera must be zero or a positive index")

    try:
        import cv2
    except ImportError as error:
        print(
            f"OpenCV is unavailable ({error}). Install requirements-vision.txt in your vision environment.",
            file=sys.stderr,
        )
        return 1

    camera = cv2.VideoCapture(args.camera)
    window_open = False
    try:
        if not camera.isOpened():
            print(f"Could not open camera {args.camera}.", file=sys.stderr)
            return 1

        if args.probe:
            ok, frame = camera.read()
            if not ok or frame is None:
                print(f"Camera {args.camera} opened, but returned no frame.", file=sys.stderr)
                return 1

            height, width = frame.shape[:2]
            print(f"Camera {args.camera} returned a {width} x {height} frame.")
            return 0

        model_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        classifier = cv2.CascadeClassifier(model_path)
        if classifier.empty():
            print("Could not load OpenCV's bundled frontal-face detector.", file=sys.stderr)
            return 1

        window = "TAAT Care - Face Detection"
        print("Face detection is active. Press Q or Esc in the preview to stop.")
        while True:
            ok, frame = camera.read()
            if not ok or frame is None:
                print(f"Camera {args.camera} stopped returning frames.", file=sys.stderr)
                return 1

            for x, y, width, height in detect_faces(cv2, classifier, frame):
                cv2.rectangle(frame, (x, y), (x + width, y + height), (0, 255, 0), 2)

            cv2.imshow(window, frame)
            window_open = True
            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q"), ord("Q")):
                return 0
            if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                return 0
    except KeyboardInterrupt:
        return 0
    except cv2.error as error:
        print(f"OpenCV could not complete the camera operation: {error}", file=sys.stderr)
        return 1
    finally:
        camera.release()
        if window_open:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    raise SystemExit(main())
