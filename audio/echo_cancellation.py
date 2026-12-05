"""
TAAT Care V2
Acoustic Echo Cancellation Module
"""

import os
from pathlib import Path


SAMPLE_RATE = 16000
FRAME_DURATION_MS = 20
FRAME_SIZE = 320
FILTER_LENGTH = 3200
FRAME_BYTES = FRAME_SIZE * 2


# Keep the native DLL directory handle alive.
_dll_handle = None


if os.name == "nt":

    dll_path = Path(
        os.environ.get(
            "TAAT_SPEEXDSP_DLL_DIR",
            str(
                Path.home()
                / "TAAT-Native-Dependencies"
                / "vcpkg_installed"
                / "x64-windows"
                / "bin"
            )
        )
    )

    if dll_path.is_dir():
        _dll_handle = os.add_dll_directory(
            str(dll_path)
        )


from speexdsp import EchoCanceller


class AcousticEchoCancellation:

    def __init__(self):

        self.sample_rate = SAMPLE_RATE
        self.frame_size = FRAME_SIZE
        self.filter_length = FILTER_LENGTH

        self._create_engine()

    def _create_engine(self):

        self.engine = EchoCanceller.create(
            self.frame_size,
            self.filter_length,
            self.sample_rate
        )

        self.frames_processed = 0

    def process(self, microphone_frame, speaker_frame):

        if not isinstance(microphone_frame, bytes):
            raise TypeError(
                "Microphone frame must be bytes"
            )

        if not isinstance(speaker_frame, bytes):
            raise TypeError(
                "Speaker frame must be bytes"
            )

        if len(microphone_frame) != FRAME_BYTES:
            raise ValueError(
                f"Microphone frame must contain "
                f"{FRAME_BYTES} bytes"
            )

        if len(speaker_frame) != FRAME_BYTES:
            raise ValueError(
                f"Speaker frame must contain "
                f"{FRAME_BYTES} bytes"
            )

        cleaned_audio = self.engine.process(
            microphone_frame,
            speaker_frame
        )

        if len(cleaned_audio) != FRAME_BYTES:
            raise RuntimeError(
                "Unexpected AEC output frame size"
            )

        self.frames_processed += 1

        return cleaned_audio

    def reset(self):

        self._create_engine()

    def get_status(self):

        return {
            "engine": "SpeexDSP",
            "sample_rate": self.sample_rate,
            "frame_size": self.frame_size,
            "frame_duration_ms": FRAME_DURATION_MS,
            "filter_length": self.filter_length,
            "frames_processed": self.frames_processed
        }