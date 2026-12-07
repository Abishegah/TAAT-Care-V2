
"""
TAAT Care V2
Speaker Reference Delay Compensation Module

Provides stateful sample-level delay compensation
for acoustic echo cancellation.
"""

import numpy as np


SAMPLE_RATE = 16000
FRAME_SIZE = 320
FRAME_DURATION_MS = 20

DEFAULT_DELAY_SAMPLES = 0
MAX_DELAY_SAMPLES = 16000


class ReferenceDelayBuffer:

    def __init__(
        self,
        delay_samples=DEFAULT_DELAY_SAMPLES
    ):

        if (
            isinstance(delay_samples, bool)
            or not isinstance(delay_samples, int)
        ):
            raise TypeError(
                "Delay must be an integer"
            )

        if not 0 <= delay_samples <= MAX_DELAY_SAMPLES:
            raise ValueError(
                "Delay must be between 0 and 16000 samples"
            )

        self.delay_samples = delay_samples

        self.reset()

    def process(self, speaker_frame):

        if not isinstance(speaker_frame, np.ndarray):
            raise TypeError(
                "Speaker frame must be a NumPy array"
            )

        if speaker_frame.shape != (FRAME_SIZE,):
            raise ValueError(
                "Speaker frame must contain 320 samples"
            )

        if speaker_frame.dtype != np.int16:
            raise TypeError(
                "Speaker frame must use int16 format"
            )

        if self.delay_samples == 0:

            result = speaker_frame.copy()

        else:

            combined = np.concatenate(
                (self.buffer, speaker_frame)
            )

            result = combined[:FRAME_SIZE].copy()

            self.buffer = combined[FRAME_SIZE:].copy()

        self.frames_processed += 1

        return result

    def reset(self):

        self.buffer = np.zeros(
            self.delay_samples,
            dtype=np.int16
        )

        self.frames_processed = 0

    def get_status(self):

        return {
            "sample_rate": SAMPLE_RATE,
            "frame_size": FRAME_SIZE,
            "frame_duration_ms": FRAME_DURATION_MS,
            "delay_samples": self.delay_samples,
            "delay_ms": (
                self.delay_samples / SAMPLE_RATE
            ) * 1000,
            "buffered_samples": len(self.buffer),
            "frames_processed": self.frames_processed
        }
