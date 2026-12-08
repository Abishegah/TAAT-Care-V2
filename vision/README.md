# TAAT Care - Computer Vision Module

## Overview

The Computer Vision module provides camera access,
human face detection, consent-based face registration,
and encrypted local face profile storage for the
TAAT Care robot.

## Development Environment

- Windows
- Python 3.13
- OpenCV Contrib
- NumPy
- Cryptography
- Keyring

## Installation

From the project root directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-vision.txt
```

## Module Structure

| File                 | Purpose                                    |
| -------------------- | ------------------------------------------ |
| camera_test.py       | Camera functionality testing               |
| face_detection.py    | Live human face detection                  |
| face_registration.py | Consent-based face registration            |
| secure_storage.py    | Encryption and key management              |
| profile_storage.py   | Encrypted metadata and face sample storage |
| profile_deletion.py  | Local profile deletion                     |
| storage_test.py      | Secure storage verification                |

## Camera Probe

```powershell
python -m vision.face_detection --camera 0 --probe
```

## Live Face Detection

```powershell
python -m vision.face_detection --camera 0
```

Press Q or Esc to exit.

## Face Registration

```powershell
python vision/face_registration.py
```

Registration workflow:

1. Enter a non-empty name.
2. Read the privacy notice.
3. Provide explicit consent.
4. Collect 30 grayscale face samples.
5. Confirm permanent encrypted storage.
6. Receive a unique profile ID.

Each sample has dimensions of 200 x 200 pixels
and uses the uint8 data format.

Sample collection pauses when no face or multiple
faces are detected.

Press Q or Esc to cancel registration.

Incomplete or cancelled registrations do not
create profile files.

Rejecting the final save confirmation prevents
permanent profile storage.

## Secure Storage Architecture

Camera samples are converted into NumPy arrays,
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

## Secure Storage Tests

```powershell
python vision/secure_storage.py
python vision/storage_test.py
```

## Profile Storage Test

```powershell
python vision/profile_storage.py
```

This test creates 30 synthetic image arrays,
encrypts and stores them, retrieves the samples,
verifies their integrity, and deletes the test profile.

No real biometric data is required for this test.

## Profile Deletion

```powershell
python vision/profile_deletion.py
```

Enter the profile ID and confirm deletion.

The encrypted profile file is removed from local
storage.

## Privacy and Security

- Explicit consent is required before sample collection.
- Final confirmation is required before permanent storage.
- Users can cancel registration.
- Metadata and face samples are encrypted using Fernet.
- Encryption keys are stored using Windows Credential Manager.
- Profile files are stored outside the Git repository.
- Biometric data and encryption keys must never be committed.
- Profile deletion requires confirmation.
- Unnecessary test profiles must be removed.

Windows storage location:

`%LOCALAPPDATA%\TAAT-Care\profiles`

## Verified Test Results

Windows laptop testing completed on 2026-12-08.

| Test                         | Result |
| ---------------------------- | ------ |
| Camera functionality         | Passed |
| Human face detection         | Passed |
| Synthetic sample encryption  | Passed |
| Synthetic sample retrieval   | Passed |
| Sample data integrity        | Passed |
| Consent rejection            | Passed |
| Camera cancellation          | Passed |
| Final save rejection         | Passed |
| Encrypted face registration  | Passed |
| Stored face sample retrieval | Passed |
| Biometric profile deletion   | Passed |
| Python compilation           | Passed |

All 30 stored face samples were successfully
retrieved in a separate Python process.

The test biometric profile was deleted after
verification.

No encrypted profiles remained after the final test.

## Development Status

- [x] 3.1 Camera installation and testing on Windows
- [x] 3.2 OpenCV integration
- [x] 3.3 Human face detection
- [x] 3.4 Consent-based face registration
- [ ] 3.5 Known person recognition
- [ ] 3.6 Unknown person handling
- [ ] 3.7 Personalized voice greetings
- [x] 3.8 Encrypted local face profile storage
- [ ] 3.9 Face tracking

Completed Windows development tasks: 5 of 9.

## Deployment Limitations

The current implementation has been tested on Windows.

Raspberry Pi camera integration, dependency
compatibility, and Linux encryption key management
require further testing.

Face recognition accuracy has not been evaluated.

Face detection does not verify identity or liveness.

Temporary sample list clearing does not guarantee
secure memory erasure.

Profile deletion removes the encrypted file but
does not guarantee secure physical data erasure.

This implementation is a development prototype,
not a production-certified biometric security system.
