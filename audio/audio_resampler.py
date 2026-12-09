"""
TAAT Care V2
Stateful Audio Resampling Module

Converts 48 kHz hardware audio into
16 kHz audio for acoustic echo cancellation.
"""

import numpy as np
from scipy.signal import firwin, lfilter


INPUT_SAMPLE_RATE = 48000
OUTPUT_SAMPLE_RATE = 16000

FRAME_DURATION_MS = 20

INPUT_FRAME_SIZE = 960
OUTPUT_FRAME_SIZE = 320

DECIMATION_FACTOR = 3


class AudioResampler:

    def __init__(self):

        self.taps = firwin(
            127,
            7200,
            fs=INPUT_SAMPLE_RATE
        )

        self.reset()

    def process(self, audio):

        if not isinstance(audio, np.ndarray):

            raise TypeError(
                "Audio must be a NumPy array"
            )

        if audio.shape != (INPUT_FRAME_SIZE,):

            raise ValueError(
                "Expected 960 mono audio samples"
            )

        if audio.dtype != np.int16:

            raise TypeError(
                "Audio must use int16 format"
            )

        filtered, self.state = lfilter(
            self.taps,
            [1.0],
            audio.astype(np.float64),
            zi=self.state
        )

        result = filtered[::DECIMATION_FACTOR]

        result = np.clip(
            np.rint(result),
            -32768,
            32767
        ).astype(np.int16)

        self.frames_processed += 1

        return result

    def reset(self):

        self.state = np.zeros(
            len(self.taps) - 1
        )

        self.frames_processed = 0

    def get_status(self):

        return {
            "input_sample_rate": INPUT_SAMPLE_RATE,
            "output_sample_rate": OUTPUT_SAMPLE_RATE,
            "input_frame_size": INPUT_FRAME_SIZE,
            "output_frame_size": OUTPUT_FRAME_SIZE,
            "frame_duration_ms": FRAME_DURATION_MS,
            "frames_processed": self.frames_processed
        }