# Computer vision checkpoint

This standalone checkpoint begins Phase 3 with a camera probe and a live preview that draws a box around each detected frontal face. OpenCV supplies the bundled detector. Video is processed locally and frames are discarded. Enrollment, identity matching, unknown-person handling, personalized greetings, profile storage, and tracking are later work.

## Set up on Windows

From the repository root on `feature/computer-vision`, create a separate Python environment for vision. This keeps the voice environment intact.

```powershell
py -3.13 -m venv .venv-vision
.\.venv-vision\Scripts\python.exe -m pip install -r .\requirements-vision.txt
```

## Test one step at a time

1. Check that OpenCV can open the camera and read a frame. The command prints the frame dimensions and closes the camera.

   ```powershell
   .\.venv-vision\Scripts\python.exe -m vision.face_detection --camera 0 --probe
   ```

2. If the probe succeeds, start the preview.

   ```powershell
   .\.venv-vision\Scripts\python.exe -m vision.face_detection --camera 0
   ```

3. In steady light, have a consenting volunteer face the camera. Check that a box appears and disappears when they step aside. Press **Q** or **Esc** in the preview, then run the probe again to check that the camera was released.

If camera 0 fails, check Windows camera permissions and close other apps using the camera. For a second connected camera, try `--camera 1`.

## Verification record

On December 7, 2026, the Windows check used Python 3.13.3 and OpenCV 4.14. The module compiled, the bundled detector loaded, and a blank frame produced no detections. Mocked probes verified a successful read, a missing frame, and an unavailable camera, including release in each case. A live probe read a 640 × 480 frame from camera 0. The preview still needs a live check with a consenting volunteer.
