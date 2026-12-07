
"""
TAAT Care V2
Integrated Audio Processing Pipeline

Combines stateful audio resampling,
speaker reference delay compensation,
and acoustic echo cancellation.
"""

import numpy as np

from audio.audio_resampler import AudioResampler
from audio.echo_cancellation import AcousticEchoCancellation
from audio.reference_delay import ReferenceDelayBuffer


class AudioProcessingPipeline:

    def __init__(self, reference_delay_samples=0):

        self.reference_delay = ReferenceDelayBuffer(
            reference_delay_samples
        )

        self.microphone_resampler = AudioResampler()

        self.speaker_resampler = AudioResampler()

        self.aec = AcousticEchoCancellation()

        self.frames_processed = 0

    @staticmethod
    def _validate_frame(audio, name):

        if not isinstance(audio, np.ndarray):

            raise TypeError(
                f"{name} must be a NumPy array"
            )

        if audio.shape != (960,):

            raise ValueError(
                f"{name} must contain 960 mono samples"
            )

        if audio.dtype != np.int16:

            raise TypeError(
                f"{name} must use int16 format"
            )

    def process(self, microphone_frame, speaker_frame):

        self._validate_frame(
            microphone_frame,
            "Microphone frame"
        )

        self._validate_frame(
            speaker_frame,
            "Speaker frame"
        )

        microphone_16k = self.microphone_resampler.process(
            microphone_frame
        )

        speaker_16k = self.speaker_resampler.process(
            speaker_frame
        )

        aligned_speaker = self.reference_delay.process(
            speaker_16k
        )

        cleaned_audio = self.aec.process(
            microphone_16k.tobytes(),
            aligned_speaker.tobytes()
        )

        self.frames_processed += 1

        return cleaned_audio

    def reset(self):

        self.microphone_resampler.reset()

        self.speaker_resampler.reset()

        self.reference_delay.reset()

        self.aec.reset()

        self.frames_processed = 0

    def get_status(self):

        return {
            "input_sample_rate": 48000,
            "output_sample_rate": 16000,
            "input_frame_size": 960,
            "output_frame_size": 320,
            "frame_duration_ms": 20,
            "frames_processed": self.frames_processed,

            "microphone_resampler":
                self.microphone_resampler.get_status(),

            "speaker_resampler":
                self.speaker_resampler.get_status(),

            "reference_delay":
                self.reference_delay.get_status(),

            "aec":
                self.aec.get_status()
        }
