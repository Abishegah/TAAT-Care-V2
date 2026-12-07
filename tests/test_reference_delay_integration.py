
"""
TAAT Care V2
Reference Delay Integration Tests

Verifies the integration of reference delay
compensation into the audio processing pipeline.
"""

import unittest
from unittest.mock import patch

import numpy as np

from audio.audio_processing import AudioProcessingPipeline


class TestReferenceDelayIntegration(unittest.TestCase):

    def setUp(self):

        self.delay_samples = 1156

        self.pipeline = AudioProcessingPipeline(
            reference_delay_samples=self.delay_samples
        )

        self.silence = np.zeros(
            960,
            dtype=np.int16
        )

    def test_default_delay(self):

        pipeline = AudioProcessingPipeline()

        status = pipeline.get_status()

        self.assertEqual(
            status["reference_delay"]["delay_samples"],
            0
        )

    def test_configured_delay(self):

        status = self.pipeline.get_status()

        self.assertEqual(
            status["reference_delay"]["delay_samples"],
            1156
        )

        self.assertAlmostEqual(
            status["reference_delay"]["delay_ms"],
            72.25
        )

    def test_invalid_delay_type(self):

        for invalid in (True, 1.5, "1156", None):

            with self.subTest(delay=invalid):

                with self.assertRaises(TypeError):

                    AudioProcessingPipeline(
                        reference_delay_samples=invalid
                    )

    def test_invalid_delay_range(self):

        for invalid in (-1, 16001):

            with self.subTest(delay=invalid):

                with self.assertRaises(ValueError):

                    AudioProcessingPipeline(
                        reference_delay_samples=invalid
                    )

    def test_compensated_output_format(self):

        result = self.pipeline.process(
            self.silence,
            self.silence
        )

        self.assertIsInstance(result, bytes)

        self.assertEqual(len(result), 640)

    def test_compensated_silence(self):

        result = self.pipeline.process(
            self.silence,
            self.silence
        )

        samples = np.frombuffer(
            result,
            dtype=np.int16
        )

        self.assertEqual(
            np.count_nonzero(samples),
            0
        )

    def test_reference_delay_frame_counter(self):

        for _ in range(10):

            self.pipeline.process(
                self.silence,
                self.silence
            )

        status = self.pipeline.get_status()

        for component in (
            "microphone_resampler",
            "speaker_resampler",
            "reference_delay",
            "aec"
        ):

            self.assertEqual(
                status[component]["frames_processed"],
                10
            )

        self.assertEqual(
            status["frames_processed"],
            10
        )

    def test_invalid_input_preserves_delay_state(self):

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

    def test_independent_delay_buffers(self):

        second_pipeline = AudioProcessingPipeline(
            reference_delay_samples=1156
        )

        self.assertIsNot(
            self.pipeline.reference_delay,
            second_pipeline.reference_delay
        )

        self.pipeline.process(
            self.silence,
            self.silence
        )

        self.assertEqual(
            second_pipeline.get_status()
            ["reference_delay"]["frames_processed"],
            0
        )

    def test_exact_reference_alignment(self):

        reference = np.zeros(
            320 * 8,
            dtype=np.int16
        )

        reference[0] = 10000

        frames = [
            reference[i:i + 320]
            for i in range(0, len(reference), 320)
        ]

        captured = []

        def capture_aec(microphone, speaker):

            captured.append(
                np.frombuffer(
                    speaker,
                    dtype=np.int16
                ).copy()
            )

            return microphone

        with patch.object(
            self.pipeline.speaker_resampler,
            "process",
            side_effect=frames
        ):

            with patch.object(
                self.pipeline.aec,
                "process",
                side_effect=capture_aec
            ):

                for _ in frames:

                    self.pipeline.process(
                        self.silence,
                        self.silence
                    )

        actual = np.concatenate(captured)

        expected = np.zeros_like(reference)

        expected[1156] = 10000

        np.testing.assert_array_equal(
            actual,
            expected
        )

        print(
            "\nExact integrated reference delay:",
            np.argmax(np.abs(actual)),
            "samples"
        )

    def test_reset_clears_delay_buffer(self):

        speaker = np.full(
            960,
            5000,
            dtype=np.int16
        )

        for _ in range(10):

            self.pipeline.process(
                self.silence,
                speaker
            )

        self.pipeline.reset()

        status = self.pipeline.get_status()

        self.assertEqual(
            status["frames_processed"],
            0
        )

        self.assertEqual(
            status["reference_delay"]["frames_processed"],
            0
        )

        self.assertEqual(
            status["reference_delay"]["delay_samples"],
            1156
        )

        self.assertEqual(
            np.count_nonzero(
                self.pipeline.reference_delay.buffer
            ),
            0
        )

    def test_continuous_compensated_processing(self):

        rng = np.random.default_rng(42)

        total_samples = 0

        for _ in range(500):

            speaker = rng.integers(
                -8000,
                8000,
                size=960,
                dtype=np.int16
            )

            result = self.pipeline.process(
                self.silence,
                speaker
            )

            self.assertEqual(len(result), 640)

            total_samples += len(result) // 2

        status = self.pipeline.get_status()

        self.assertEqual(total_samples, 160000)

        self.assertEqual(
            status["frames_processed"],
            500
        )

        self.assertEqual(
            status["reference_delay"]["frames_processed"],
            500
        )

        self.assertEqual(
            status["reference_delay"]["buffered_samples"],
            1156
        )

        print("\nContinuous compensated pipeline results:")

        print("Frames processed:", 500)

        print("Output samples:", total_samples)

        print("Audio duration:", total_samples / 16000)

        print("Reference delay:", 1156, "samples")


if __name__ == "__main__":

    unittest.main()
