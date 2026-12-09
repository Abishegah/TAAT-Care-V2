
"""
TAAT Care V2
Audio Processing Pipeline Unit Tests
"""

import unittest
import numpy as np

from audio.audio_processing import AudioProcessingPipeline


class TestAudioProcessingPipeline(unittest.TestCase):

    def setUp(self):

        self.pipeline = AudioProcessingPipeline()

        self.silence = np.zeros(
            960,
            dtype=np.int16
        )

    def test_initialization(self):

        status = self.pipeline.get_status()

        self.assertEqual(
            status["input_sample_rate"], 48000
        )

        self.assertEqual(
            status["output_sample_rate"], 16000
        )

        self.assertEqual(
            status["frames_processed"], 0
        )

        self.assertEqual(
            status["aec"]["engine"], "SpeexDSP"
        )

    def test_output_format(self):

        result = self.pipeline.process(
            self.silence,
            self.silence
        )

        self.assertIsInstance(result, bytes)

        self.assertEqual(len(result), 640)

    def test_silence(self):

        result = self.pipeline.process(
            self.silence,
            self.silence
        )

        samples = np.frombuffer(
            result,
            dtype=np.int16
        )

        self.assertEqual(
            np.count_nonzero(samples), 0
        )

    def test_frame_counter(self):

        for _ in range(10):

            self.pipeline.process(
                self.silence,
                self.silence
            )

        status = self.pipeline.get_status()

        self.assertEqual(
            status["frames_processed"], 10
        )

        self.assertEqual(
            status["microphone_resampler"]
            ["frames_processed"], 10
        )

        self.assertEqual(
            status["speaker_resampler"]
            ["frames_processed"], 10
        )

        self.assertEqual(
            status["aec"]["frames_processed"], 10
        )

    def test_invalid_microphone_type(self):

        with self.assertRaises(TypeError):

            self.pipeline.process(
                [0] * 960,
                self.silence
            )

    def test_invalid_speaker_type(self):

        with self.assertRaises(TypeError):

            self.pipeline.process(
                self.silence,
                [0] * 960
            )

    def test_invalid_frame_size(self):

        invalid = np.zeros(
            100,
            dtype=np.int16
        )

        with self.assertRaises(ValueError):

            self.pipeline.process(
                invalid,
                self.silence
            )

        with self.assertRaises(ValueError):

            self.pipeline.process(
                self.silence,
                invalid
            )

    def test_invalid_dtype(self):

        invalid = np.zeros(
            960,
            dtype=np.float32
        )

        with self.assertRaises(TypeError):

            self.pipeline.process(
                invalid,
                self.silence
            )

        with self.assertRaises(TypeError):

            self.pipeline.process(
                self.silence,
                invalid
            )

    def test_invalid_input_preserves_state(self):

        invalid = np.zeros(
            100,
            dtype=np.int16
        )

        before = self.pipeline.get_status()

        with self.assertRaises(ValueError):

            self.pipeline.process(
                self.silence,
                invalid
            )

        after = self.pipeline.get_status()

        self.assertEqual(before, after)

    def test_independent_resamplers(self):

        self.assertIsNot(
            self.pipeline.microphone_resampler,
            self.pipeline.speaker_resampler
        )

    def test_reset(self):

        for _ in range(5):

            self.pipeline.process(
                self.silence,
                self.silence
            )

        self.pipeline.reset()

        status = self.pipeline.get_status()

        self.assertEqual(
            status["frames_processed"], 0
        )

        for component in (
            "microphone_resampler",
            "speaker_resampler",
            "aec"
        ):

            self.assertEqual(
                status[component]["frames_processed"],
                0
            )

    def test_continuous_processing(self):

        rng = np.random.default_rng(42)

        total_samples = 0

        for _ in range(500):

            speaker = rng.integers(
                -8000,
                8000,
                size=960,
                dtype=np.int16
            )

            microphone = (
                speaker.astype(np.float64) * 0.5
            ).astype(np.int16)

            result = self.pipeline.process(
                microphone,
                speaker
            )

            self.assertEqual(len(result), 640)

            total_samples += len(result) // 2

        self.assertEqual(total_samples, 160000)

        self.assertEqual(
            self.pipeline.get_status()
            ["frames_processed"],
            500
        )

        print("\nContinuous pipeline results:")
        print("Frames processed: 500")
        print("Output samples:", total_samples)
        print("Audio duration:", total_samples / 16000)


if __name__ == "__main__":

    unittest.main()
