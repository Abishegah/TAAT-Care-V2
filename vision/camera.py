"""Camera sources used by vision enrollment and the dashboard."""

from platform import system


def open_camera(index=0, backend="opencv"):
    if backend == "picamera2":
        return _PiCamera(index)

    import cv2

    api = cv2.CAP_DSHOW if system() == "Windows" else cv2.CAP_ANY
    return cv2.VideoCapture(index, api)


class _PiCamera:
    def __init__(self, index):
        from picamera2 import Picamera2

        self.camera = Picamera2(camera_num=index)
        try:
            # Picamera2's RGB888 arrays are BGR in memory, as OpenCV expects.
            config = self.camera.create_video_configuration(
                main={"size": (640, 480), "format": "RGB888"}
            )
            self.camera.configure(config)
            self.camera.start()
        except BaseException:
            self.release()
            raise

    def isOpened(self):
        return self.camera is not None

    def read(self):
        frame = self.camera.capture_array("main")
        return frame is not None, frame

    def release(self):
        if self.camera is not None:
            camera, self.camera = self.camera, None
            camera.close()
