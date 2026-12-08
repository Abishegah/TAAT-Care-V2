# TAAT Care - Computer Vision Module

## Overview

The Computer Vision module provides camera access, human face
detection, consent-based face sample collection, and encrypted
local profile storage foundations for the TAAT Care robot.

## Current Development Environment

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

| File                 | Purpose                              |
| -------------------- | ------------------------------------ |
| camera_test.py       | Camera functionality testing         |
| face_detection.py    | Live human face detection            |
| face_registration.py | Consent-based face sample collection |
| secure_storage.py    | Encryption and key management        |
| profile_storage.py   | Encrypted profile metadata storage   |
| profile_deletion.py  | Local profile deletion               |
| storage_test.py      | Secure storage verification          |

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

Registration requires explicit user consent.
The current implementation collects 30 temporary face samples.
Multiple-face detection pauses sample collection.
Face samples are not currently saved permanently.

## Secure Storage Tests

```powershell
python vision/secure_storage.py
python vision/storage_test.py
```

## Profile Storage Test

```powershell
python vision/profile_storage.py
```

This command creates an encrypted dummy profile.

## Profile Deletion

```powershell
python vision/profile_deletion.py
```

Enter the profile ID and confirm deletion.

## Privacy and Security

- Explicit user consent is required.
- Profile metadata is encrypted using Fernet.
- Encryption keys are stored using Windows Credential Manager.
- Profile files are stored outside the Git repository.
- Biometric data and encryption keys must never be committed.
- Profile deletion requires confirmation.

Windows storage location:

`%LOCALAPPDATA%\TAAT-Care\profiles`

## Development Status

- [x] Camera installation and testing on Windows
- [x] OpenCV integration
- [x] Human face detection
- [ ] Face registration - temporary collection verified
- [ ] Known person recognition
- [ ] Unknown person handling
- [ ] Personalized voice greetings
- [ ] Secure face profile storage - metadata storage verified
- [ ] Face tracking

## Deployment Limitations

The current implementation has been tested on Windows.
Raspberry Pi camera integration, dependency compatibility,
and Linux encryption key management require further testing.

Profile deletion currently removes the encrypted file.
It does not guarantee secure physical data erasure.
