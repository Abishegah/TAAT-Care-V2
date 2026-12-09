# TAAT Care - Computer Vision Module

## 1. Overview

The Computer Vision module provides real-time human
face detection, consent-based face registration,
known and unknown person recognition, encrypted
biometric profile storage, and face tracking.

The unified vision system combines recognition
and tracking using a single camera.

It provides structured output for integration
with the TAAT Care voice assistant, facial
dashboard, and robot control system.

## 2. Development Ownership

- Computer Vision Development: Abigayil Arunan
- System Integration and Deployment: Abishegah Arunan

Development branch:

feature/computer-vision

## 3. Development Environment

- Windows
- Python 3.13.5
- OpenCV Contrib 5.1.0.95
- NumPy 2.5.5
- Cryptography 51.0.1
- Keyring 25.7.0

## 4. Installation

From the project root directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-vision.txt
```

The dependency versions were verified in the
existing Windows development environment.

Fresh installation and Raspberry Pi dependency
compatibility require further verification.

## 5. Module Structure

| File                 | Responsibility                            |
| -------------------- | ----------------------------------------- |
| camera_test.py       | Camera functionality testing              |
| face_detection.py    | Real-time human face detection            |
| face_registration.py | Consent-based face registration           |
| secure_storage.py    | Encryption and key management             |
| profile_storage.py   | Encrypted metadata and biometric samples  |
| profile_deletion.py  | Local profile deletion                    |
| storage_test.py      | Secure storage verification               |
| face_recognition.py  | LBPH known and unknown person recognition |
| face_tracking.py     | Real-time face position tracking          |
| vision_system.py     | Unified recognition and tracking system   |

## 6. Camera Testing

```powershell
python vision/camera_test.py
```

Camera probe:

```powershell
python -m vision.face_detection --camera 0 --probe
```

## 7. Human Face Detection

```powershell
python -m vision.face_detection --camera 0
```

Features:

- Real-time camera preview
- Haar Cascade face detection
- Face bounding boxes
- Multiple face detection
- Face count display

Press Q or Esc to exit.

## 8. Face Registration

```powershell
python vision/face_registration.py
```

Registration workflow:

1. Enter a non-empty name.
2. Read the privacy notice.
3. Provide explicit consent.
4. Capture 30 grayscale face samples.
5. Confirm permanent encrypted storage.
6. Receive a unique profile ID.

Each sample uses:

- Dimensions: 200 x 200 pixels
- Data type: uint8
- Colour format: Grayscale

Sample collection pauses when no face or
multiple faces are detected.

Press Q or Esc to cancel registration.

Incomplete or cancelled registrations do not
create profile files.

Rejecting the final save confirmation prevents
permanent profile storage.

## 9. Secure Storage Architecture

Face samples are converted into NumPy arrays,
encoded using Base64, and serialized into JSON.

The complete profile is encrypted using Fernet
before being written to local storage.

Base64 is an encoding mechanism, not encryption.

Each encrypted profile contains:

- Schema version
- Unique profile ID
- User name
- Consent status
- Creation timestamp
- Sample count
- Sample dimensions
- Sample data type
- Encoded face samples

Windows storage location:

%LOCALAPPDATA%\TAAT-Care\profiles

Encryption keys are managed through Keyring
using Windows Credential Manager.

## 10. Secure Storage Tests

```powershell
python vision/secure_storage.py
python vision/storage_test.py
python vision/profile_storage.py
```

The profile storage test creates 30 synthetic
image arrays, encrypts and stores them, retrieves
the samples, verifies their integrity, and
deletes the test profile.

No real biometric data is required for this test.

## 11. Known Person Recognition

```powershell
python vision/face_recognition.py
```

Recognition workflow:

1. Load encrypted local profiles.
2. Decrypt registered face samples.
3. Assign numeric labels to registered users.
4. Train the LBPH face recognizer in memory.
5. Detect faces from the live camera.
6. Compare detected faces with trained samples.
7. Return the registered name or Unknown.

The current LBPH matching threshold is 60.0.

A lower LBPH distance generally indicates a
closer match.

LBPH distance is not a confidence percentage.

The threshold is provisional and requires
additional validation before production use.

## 12. Unknown Person Handling

Unregistered or uncertain faces are classified
as Unknown when they fail the matching threshold.

Known person:

- Green bounding box
- Registered name
- Personalized greeting text

Unknown person:

- Orange bounding box
- Unknown label
- Generic greeting text

Example generic greeting:

Hello! How can I help you?

## 13. Face Tracking

```powershell
python vision/face_tracking.py
```

The tracker provides:

- Face detection status
- Number of detected faces
- Selected face coordinates
- Horizontal and vertical offsets
- Face bounding box
- Tracking direction

Supported directions:

- LEFT
- CENTER
- RIGHT
- NO_FACE

The tracker initially selects the largest
detected face and subsequently selects the face
nearest to the previous tracked position.

A horizontal dead zone of 10 percent of the
frame width is used on either side of the center.

Tracking is position-based and does not
guarantee persistent identity tracking.

## 14. Unified Computer Vision System

```powershell
python vision/vision_system.py
```

The unified system combines face recognition
and tracking using one camera stream.

Processing workflow:

Camera Frame
-> Face Detection
-> Face Tracking
-> Face Recognition
-> Structured Vision Output

The module processes the selected tracked face.

It does not recognize every detected face
simultaneously.

## 15. Integration Output

The VisionSystem.process_frame(frame) method
returns a Python dictionary.

Example known person output:

```python
{
    "face_detected": True,
    "face_count": 1,
    "direction": "CENTER",
    "center": (320, 240),
    "offset_x": 0,
    "offset_y": 0,
    "bounding_box": (220, 140, 200, 200),
    "name": "Example User",
    "recognition_status": "KNOWN",
    "distance": 42.0,
    "greeting": "Hello Example User! Nice to see you again."
}
```

Supported recognition states:

- KNOWN
- UNKNOWN
- NO_FACE

When no face is detected, the system returns
NO_FACE and no greeting.

## 16. Integration Guide

The current modules use direct sibling imports.

For initial integration from the project root:

```python
import sys
from pathlib import Path

vision_path = Path.cwd() / "vision"
sys.path.insert(0, str(vision_path))

from vision_system import VisionSystem

vision = VisionSystem()

# frame must be a valid OpenCV BGR camera frame.
# result = vision.process_frame(frame)
```

Initialize VisionSystem once and reuse it for
subsequent camera frames.

The integration application should manage
camera ownership and pass frames to the
process_frame method.

Avoid opening multiple camera streams for
recognition and tracking.

### Voice Assistant Integration

Use the greeting field to obtain greeting text.

The voice assistant must implement:

- Speech synthesis and playback
- Stable recognition confirmation
- Greeting cooldown
- Duplicate greeting prevention
- Generic greetings for uncertain identities
- Safe handling of multiple detected faces

The vision module does not play audio.

### Facial Dashboard Integration

The dashboard can consume:

- Recognition status
- Registered name
- Face detection status
- Face count
- Tracking direction

### Robot Control Integration

The robot controller can consume:

- Face center
- Horizontal offset
- Vertical offset
- Tracking direction

These outputs are observations, not motor
commands.

Motor control must independently enforce
obstacle detection, movement limits, emergency
stopping, and hardware safety requirements.

NO_FACE must not trigger autonomous movement.

## 17. Profile Deletion

```powershell
python vision/profile_deletion.py
```

Enter the profile ID and confirm deletion.

The encrypted profile file is removed from
local storage.

Restart or retrain the recognizer after profile
registration or deletion so the in-memory
recognition model reflects the current profiles.

## 18. Privacy and Security

- Explicit consent is required before registration.
- Final confirmation is required before storage.
- Registration can be cancelled.
- Metadata and biometric samples are encrypted.
- Encryption keys are stored separately.
- Profile files are stored outside the repository.
- Biometric data must never be committed.
- Encryption keys must never be committed.
- Profile deletion requires confirmation.
- Unnecessary test profiles must be removed.
- Personal recognition logs must not be published.

Users should register again on the deployment
device with their consent.

Do not copy biometric profiles or encryption
keys through GitHub.

## 19. Verified Test Results

Windows development testing completed
on 2026-12-08.

| Test                         | Result                  |
| ---------------------------- | ----------------------- |
| Camera functionality         | Passed                  |
| Single face detection        | Passed                  |
| Multiple face detection      | Passed                  |
| No face detection            | Passed                  |
| Synthetic sample encryption  | Passed                  |
| Synthetic sample retrieval   | Passed                  |
| Sample data integrity        | Passed                  |
| Consent rejection            | Passed                  |
| Camera cancellation          | Passed                  |
| Final save rejection         | Passed                  |
| Encrypted face registration  | Passed                  |
| Stored face sample retrieval | Passed                  |
| Biometric profile deletion   | Passed                  |
| Known person recognition     | Passed                  |
| Unknown person recognition   | Passed - user confirmed |
| Left face tracking           | Passed                  |
| Center face tracking         | Passed                  |
| Right face tracking          | Passed                  |
| No face tracking state       | Passed                  |
| Combined vision system       | Passed                  |
| Personalized greeting text   | Passed                  |
| Camera resource cleanup      | Passed                  |

All 30 encrypted face samples were successfully
retrieved in a separate Python process.

An earlier biometric test profile was deleted
after storage verification.

A subsequent consenting profile was registered
for recognition testing.

Recognition testing confirmed basic known and
unknown person behaviour.

This is prototype functionality verification,
not a statistical recognition accuracy evaluation.

## 20. Phase 3 Development Status

- [x] 3.1 Camera installation and testing
- [x] 3.2 OpenCV integration
- [x] 3.3 Human face detection
- [x] 3.4 Consent-based face registration
- [x] 3.5 Known person recognition
- [x] 3.6 Unknown person handling
- [ ] 3.7 Personalized voice greetings
- [x] 3.8 Encrypted local face profile storage
- [x] 3.9 Face tracking

Additional deliverable:

- [x] Unified computer vision system

Assigned computer vision development:
8 of 8 original tasks verified at prototype level.

Overall Phase 3:
8 of 9 original tasks verified at prototype level.

Personalized greeting text generation is complete.

Actual voice playback integration remains pending.

## 21. Deployment and Integration Handover

Remaining responsibilities for system integration:

- Voice assistant integration
- Personalized speech playback
- Facial dashboard integration
- Raspberry Pi camera configuration
- Linux-compatible secure storage
- Linux-compatible encryption key management
- Dependency compatibility verification
- Recognition threshold validation
- Robot control integration
- End-to-end system testing

The current secure storage implementation uses
the Windows LOCALAPPDATA environment variable.

It must be adapted for Linux before Raspberry Pi
deployment.

Camera backend compatibility must also be verified.

The module has not yet been merged into the
develop branch or verified on Raspberry Pi.

## 22. Known Limitations

- Recognition accuracy has not been statistically evaluated.
- Face recognition does not verify liveness.
- Registration does not guarantee consistent identity across samples.
- Tracking can switch targets when multiple faces are present.
- Tracking direction may fluctuate near dead-zone boundaries.
- Greeting text may be generated on consecutive frames.
- Recognition is not suitable for security authentication.
- Corrupted profiles may interrupt model initialization.
- Temporary sample clearing does not guarantee secure memory erasure.
- Profile deletion does not guarantee physical data erasure.

This implementation is a development prototype,
not a production-certified biometric security system.

## 23. Development Completion

Computer Vision development and basic Windows
functionality verification have been completed
by Abigayil Arunan.

The source code is maintained in the
feature/computer-vision branch.

System integration and Raspberry Pi deployment
are handed over to Abishegah Arunan.

Development verification date: 2026-12-08.

## Raspberry Pi 4 CSI Camera Module

For a ribbon-connected Pi Camera Module, use the Raspberry Pi OS Picamera2 and libcamera packages. A virtual environment using the OS Python may need `--system-site-packages` to see those packages. Keep the OpenCV path for USB webcams. Confirm that the app's Python can import `picamera2` and that its OpenCV build exposes `cv2.face` before enrolling. Use an unlocked desktop Secret Service keyring for Linux profile encryption. Profiles are stored under `$XDG_DATA_HOME/TAAT-Care/profiles`, using `~/.local/share` when that variable is unset. Enroll consenting people on the target device. [Pi camera documentation](https://www.raspberrypi.com/documentation/accessories/camera-software.html#use-libcamera-from-python-with-picamera2) · [Picamera2 manual](https://pip.raspberrypi.com/categories/652-raspberry-pi-camera-module-2/documents/RP-008156-DS-7-picamera2-manual.pdf)

With the app's virtual environment active on the Pi, run these checks in order:

```bash
rpicam-hello --list-cameras
python -m vision.face_detection --probe --camera 0 --backend picamera2
python -m vision.face_registration --camera 0 --backend picamera2
```

The laptop camera probe passed. The Picamera2 adapter was tested with a simulated device. Actual Pi Camera Module capture, secure keyring access, and enrollment require an on-device check.

## Experimental recognition status

The recognizer is implemented, but live validation is incomplete. Tests recorded wrong identity matches between enrolled people, missed and extra face detections, and false identifications of an unregistered volunteer. A higher margin rejected a recorded wrong match and also rejected some genuine matches. No new threshold was adopted. Recognition remains an explicitly selected local experiment. The standalone diagnostic shows anonymous scores and does not save images.

## Integrated laptop test

Use this opt-in command for controlled experiments. Live tests have produced wrong names and generic greetings for enrolled volunteers.

With the vision dependencies available to the app's Python environment, close any running camera preview or dashboard before registration. The volunteer should enter their chosen display name and answer the consent and encrypted-save prompts themselves. The tool collects 30 face samples, and Q or Esc cancels capture.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m vision.face_registration --camera 0
.\.venv\Scripts\python.exe -X utf8 .\main.py --dashboard --dashboard-size 480x320 --vision
```

In the dashboard, wait for **Camera: recognized**, then say **Hey TAAT**. Expect a personalized greeting through local Piper. With no face or only an unenrolled face, wake again and expect the generic greeting. The dashboard must be restarted after enrollment or deletion to refresh the recognition model. Keep the profile ID local for `python vision/profile_deletion.py` and remove the test profile if the volunteer asks.

The experimental CSI dashboard command is `python main.py --dashboard --fullscreen --vision 0 --vision-backend picamera2`. Raspberry Pi hardware and Linux keyring checks remain pending.
