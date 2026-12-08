import cv2
import platform


class FaceTracker:

    def __init__(self):
        self.detector = cv2.CascadeClassifier(
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        if self.detector.empty():
            raise RuntimeError("Face detector not loaded.")

        self.previous_center = None

    def track(self, frame):

        height, width = frame.shape[:2]

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(60, 60)
        )

        if len(faces) == 0:

            self.previous_center = None

            return {
                "face_detected": False,
                "face_count": 0,
                "direction": "NO_FACE",
                "center": None,
                "offset_x": None,
                "offset_y": None,
                "bounding_box": None
            }

        if self.previous_center is None:

            target = max(
                faces,
                key=lambda f: f[2] * f[3]
            )

        else:

            px, py = self.previous_center

            target = min(
                faces,
                key=lambda f: (
                    (f[0] + f[2] / 2 - px) ** 2
                    + (f[1] + f[3] / 2 - py) ** 2
                )
            )

        x, y, w, h = map(int, target)

        cx = x + w // 2
        cy = y + h // 2

        self.previous_center = (cx, cy)

        offset_x = cx - width // 2
        offset_y = cy - height // 2

        dead_zone = width * 0.10

        if offset_x < -dead_zone:
            direction = "LEFT"

        elif offset_x > dead_zone:
            direction = "RIGHT"

        else:
            direction = "CENTER"

        return {
            "face_detected": True,
            "face_count": len(faces),
            "direction": direction,
            "center": (cx, cy),
            "offset_x": offset_x,
            "offset_y": offset_y,
            "bounding_box": (x, y, w, h)
        }


def main():

    tracker = FaceTracker()

    backend = (
        cv2.CAP_DSHOW
        if platform.system() == "Windows"
        else cv2.CAP_ANY
    )

    camera = cv2.VideoCapture(0, backend)

    window = "TAAT Care - Face Tracking"

    try:

        if not camera.isOpened():
            print("Camera could not open.")
            return

        print("Face tracking started.")
        print("Press Q or Esc to exit.")

        while True:

            success, frame = camera.read()

            if not success or frame is None:
                print("Camera frame unavailable.")
                break

            result = tracker.track(frame)

            height, width = frame.shape[:2]

            cv2.line(
                frame,
                (width // 2, 0),
                (width // 2, height),
                (255, 255, 255),
                1
            )

            if result["face_detected"]:

                x, y, w, h = result["bounding_box"]
                cx, cy = result["center"]

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.circle(
                    frame,
                    (cx, cy),
                    5,
                    (0, 0, 255),
                    -1
                )

                cv2.line(
                    frame,
                    (width // 2, height // 2),
                    (cx, cy),
                    (255, 255, 0),
                    2
                )

            cv2.putText(
                frame,
                f"Direction: {result['direction']}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Faces: {result['face_count']}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.imshow(window, frame)

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), ord("Q"), 27):
                break

            if cv2.getWindowProperty(
                window, cv2.WND_PROP_VISIBLE
            ) < 1:
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()

        print("Camera closed successfully.")


if __name__ == "__main__":
    main()
