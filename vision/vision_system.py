import cv2
import platform

if __package__:
    from .face_recognition import FaceRecognizer
    from .face_tracking import FaceTracker
else:
    from face_recognition import FaceRecognizer
    from face_tracking import FaceTracker


class VisionSystem:

    def __init__(self):

        self.recognizer = FaceRecognizer()
        self.tracker = FaceTracker()

        self.recognition_ready = (
            self.recognizer.train()
        )

    def process_frame(self, frame):

        tracking = self.tracker.track(frame)

        result = {
            **tracking,
            "name": None,
            "recognition_status": "NO_FACE",
            "distance": None,
            "greeting": None
        }

        if not tracking["face_detected"]:
            return result

        x, y, w, h = tracking["bounding_box"]

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        face = gray[y:y+h, x:x+w]

        name = "Unknown"
        distance = None

        if self.recognition_ready:
            name, distance = (
                self.recognizer.recognize(face)
            )

        result["name"] = name
        result["distance"] = distance

        if name == "Unknown":

            result["recognition_status"] = "UNKNOWN"

            result["greeting"] = (
                "Hello! How can I help you?"
            )

        else:

            result["recognition_status"] = "KNOWN"

            result["greeting"] = (
                f"Hello {name}! Nice to see you again."
            )

        return result


def main():

    print("=== TAAT Care Vision System ===")

    vision = VisionSystem()

    backend = (
        cv2.CAP_DSHOW
        if platform.system() == "Windows"
        else cv2.CAP_ANY
    )

    camera = cv2.VideoCapture(0, backend)

    window = "TAAT Care - Combined Vision"

    previous_status = None

    try:

        if not camera.isOpened():
            print("Camera could not open.")
            return

        print("Combined vision system started.")
        print("Press Q or Esc to exit.")

        while True:

            success, frame = camera.read()

            if not success or frame is None:
                print("Camera frame unavailable.")
                break

            result = vision.process_frame(frame)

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

                color = (
                    (0, 255, 0)
                    if result["recognition_status"] == "KNOWN"
                    else (0, 165, 255)
                )

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    color,
                    2
                )

                cv2.circle(
                    frame,
                    (cx, cy),
                    5,
                    (0, 0, 255),
                    -1
                )

                cv2.putText(
                    frame,
                    result["name"],
                    (x, max(20, y-10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

            display_lines = [
                f"Faces: {result['face_count']}",
                f"Status: {result['recognition_status']}",
                f"Direction: {result['direction']}"
            ]

            for index, text in enumerate(display_lines):

                cv2.putText(
                    frame,
                    text,
                    (10, 30 + index * 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

            current_status = (
                result["recognition_status"],
                result["name"],
                result["direction"]
            )

            if current_status != previous_status:

                print(result)

                previous_status = current_status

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
