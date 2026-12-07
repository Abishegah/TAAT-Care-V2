"""
TAAT Care V2
Automated Acoustic Echo Cancellation Tests
"""

import unittest
import random
import struct
import math

from audio.echo_cancellation import (
    AcousticEchoCancellation,
    FRAME_BYTES,
    FRAME_SIZE
)


class TestAcousticEchoCancellation(unittest.TestCase):

    def setUp(self):

        self.aec = AcousticEchoCancellation()
        self.silent_frame = bytes(FRAME_BYTES)

    def test_initialization(self):

        status = self.aec.get_status()

        self.assertEqual(status["engine"], "SpeexDSP")
        self.assertEqual(status["sample_rate"], 16000)
        self.assertEqual(status["frame_size"], 320)
        self.assertEqual(status["filter_length"], 3200)
        self.assertEqual(status["frames_processed"], 0)

    def test_audio_frame_processing(self):

        result = self.aec.process(
            self.silent_frame,
            self.silent_frame
        )

        self.assertIsInstance(result, bytes)
        self.assertEqual(len(result), FRAME_BYTES)

    def test_invalid_microphone_frame(self):

        with self.assertRaises(ValueError):

            self.aec.process(
                bytes(100),
                self.silent_frame
            )

    def test_invalid_speaker_frame(self):

        with self.assertRaises(ValueError):

            self.aec.process(
                self.silent_frame,
                bytes(100)
            )

    def test_invalid_input_type(self):

        with self.assertRaises(TypeError):

            self.aec.process(
                [0] * FRAME_SIZE,
                self.silent_frame
            )

        with self.assertRaises(TypeError):

            self.aec.process(
                self.silent_frame,
                [0] * FRAME_SIZE
            )

    def test_frame_counter(self):

        for _ in range(10):

            self.aec.process(
                self.silent_frame,
                self.silent_frame
            )

        status = self.aec.get_status()

        self.assertEqual(
            status["frames_processed"],
            10
        )

    def test_engine_reset(self):

        self.aec.process(
            self.silent_frame,
            self.silent_frame
        )

        self.aec.reset()

        self.assertEqual(
            self.aec.get_status()["frames_processed"],
            0
        )

        result = self.aec.process(
            self.silent_frame,
            self.silent_frame
        )

        self.assertEqual(len(result), FRAME_BYTES)

    def test_simulated_echo_reduction(self):

        rng = random.Random(42)

        previous = [0] * FRAME_SIZE

        before = 0
        after = 0

        for i in range(500):

            reference = [
                rng.randint(-12000, 12000)
                for _ in range(FRAME_SIZE)
            ]

            microphone = [
                int(x * 0.5)
                for x in previous
            ]

            ref_bytes = struct.pack(
                "<320h", *reference
            )

            mic_bytes = struct.pack(
                "<320h", *microphone
            )

            result = self.aec.process(
                mic_bytes,
                ref_bytes
            )

            output = struct.unpack(
                "<320h", result
            )

            if i >= 400:

                before += sum(
                    x * x for x in microphone
                )

                after += sum(
                    x * x for x in output
                )

            previous = reference

        reduction = 10 * math.log10(
            max(before, 1) / max(after, 1)
        )

        print(
            f"\nSimulated echo reduction: "
            f"{reduction:.2f} dB"
        )

        self.assertGreaterEqual(
            reduction,
            10.0
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)