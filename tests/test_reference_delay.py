
"""
TAAT Care V2
Automated Reference Delay Buffer Tests
"""

import unittest
import numpy as np

from audio.reference_delay import ReferenceDelayBuffer


class TestReferenceDelayBuffer(unittest.TestCase):

    def test_initialization(self):

        buffer = ReferenceDelayBuffer(1156)

        status = buffer.get_status()

        self.assertEqual(status["sample_rate"], 16000)
        self.assertEqual(status["frame_size"], 320)
        self.assertEqual(status["delay_samples"], 1156)
        self.assertEqual(status["delay_ms"], 72.25)
        self.assertEqual(status["buffered_samples"], 1156)
        self.assertEqual(status["frames_processed"], 0)

    def test_zero_delay(self):

        buffer = ReferenceDelayBuffer()

        audio = np.arange(320, dtype=np.int16)

        result = buffer.process(audio)

        np.testing.assert_array_equal(result, audio)

        self.assertFalse(
            np.shares_memory(result, audio)
        )

    def test_exact_sample_delay(self):

        buffer = ReferenceDelayBuffer(1156)

        audio = np.zeros(1600, dtype=np.int16)

        audio[0] = 10000

        outputs = []

        for start in range(0, len(audio), 320):

            result = buffer.process(
                audio[start:start + 320]
            )

            outputs.append(result)

        combined = np.concatenate(outputs)

        self.assertEqual(combined[1156], 10000)

        self.assertEqual(
            np.count_nonzero(combined), 1
        )

        print(
            "\nExact impulse delay:",
            np.argmax(combined),
            "samples"
        )

    def test_continuous_processing(self):

        buffer = ReferenceDelayBuffer(1156)

        rng = np.random.default_rng(42)

        audio = rng.integers(
            -20000,
            20000,
            size=160000,
            dtype=np.int16
        )

        outputs = []

        for start in range(0, len(audio), 320):

            result = buffer.process(
                audio[start:start + 320]
            )

            outputs.append(result)

        combined = np.concatenate(outputs)

        expected = np.concatenate(
            (
                np.zeros(1156, dtype=np.int16),
                audio
            )
        )[:len(audio)]

        np.testing.assert_array_equal(
            combined,
            expected
        )

        error = np.max(
            np.abs(
                combined.astype(np.int32)
                - expected.astype(np.int32)
            )
        )

        self.assertEqual(len(combined), 160000)

        self.assertEqual(
            buffer.get_status()["frames_processed"],
            500
        )

        print("\nContinuous delay test:")
        print("Frames processed: 500")
        print("Output samples:", len(combined))
        print("Maximum PCM error:", error)

    def test_output_format(self):

        buffer = ReferenceDelayBuffer(1156)

        audio = np.zeros(320, dtype=np.int16)

        result = buffer.process(audio)

        self.assertEqual(result.shape, (320,))
        self.assertEqual(result.dtype, np.int16)
        self.assertEqual(result.nbytes, 640)

    def test_frame_counter(self):

        buffer = ReferenceDelayBuffer(1156)

        audio = np.zeros(320, dtype=np.int16)

        for _ in range(10):

            buffer.process(audio)

        self.assertEqual(
            buffer.get_status()["frames_processed"],
            10
        )

    def test_reset(self):

        buffer = ReferenceDelayBuffer(1156)

        audio = np.full(
            320,
            1000,
            dtype=np.int16
        )

        for _ in range(5):

            buffer.process(audio)

        buffer.reset()

        self.assertEqual(
            buffer.get_status()["frames_processed"],
            0
        )

        self.assertEqual(
            np.count_nonzero(buffer.buffer),
            0
        )

        result = buffer.process(audio)

        self.assertEqual(
            np.count_nonzero(result),
            0
        )

    def test_independent_instances(self):

        first = ReferenceDelayBuffer(320)

        second = ReferenceDelayBuffer(320)

        audio = np.full(
            320,
            1000,
            dtype=np.int16
        )

        silence = np.zeros(320, dtype=np.int16)

        first.process(audio)

        first_result = first.process(silence)

        second_result = second.process(silence)

        np.testing.assert_array_equal(
            first_result,
            audio
        )

        np.testing.assert_array_equal(
            second_result,
            silence
        )

    def test_invalid_delay(self):

        for value in [-1, 16001]:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    ReferenceDelayBuffer(value)

        for value in [1.5, "1156", True, None]:

            with self.subTest(value=value):

                with self.assertRaises(TypeError):

                    ReferenceDelayBuffer(value)

    def test_invalid_input_type(self):

        buffer = ReferenceDelayBuffer(1156)

        with self.assertRaises(TypeError):

            buffer.process([0] * 320)

    def test_invalid_frame_size(self):

        buffer = ReferenceDelayBuffer(1156)

        for size in [0, 319, 321, 960]:

            with self.subTest(size=size):

                with self.assertRaises(ValueError):

                    buffer.process(
                        np.zeros(size, dtype=np.int16)
                    )

    def test_invalid_dtype(self):

        buffer = ReferenceDelayBuffer(1156)

        with self.assertRaises(TypeError):

            buffer.process(
                np.zeros(320, dtype=np.float32)
            )


if __name__ == "__main__":

    unittest.main()
