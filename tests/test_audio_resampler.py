import unittest
import numpy as np

from scipy.signal import lfilter
from audio.audio_resampler import AudioResampler


class TestAudioResampler(unittest.TestCase):

    def setUp(self):
        self.resampler = AudioResampler()

    def test_initialization(self):
        status = self.resampler.get_status()

        self.assertEqual(
            status["input_sample_rate"], 48000
        )

        self.assertEqual(
            status["output_sample_rate"], 16000
        )

        self.assertEqual(
            status["frames_processed"], 0
        )

    def test_frame_conversion(self):
        audio = np.zeros(960, dtype=np.int16)

        result = self.resampler.process(audio)

        self.assertEqual(result.shape, (320,))
        self.assertEqual(result.dtype, np.int16)
        self.assertEqual(result.nbytes, 640)

    def test_silence(self):
        audio = np.zeros(960, dtype=np.int16)

        result = self.resampler.process(audio)

        self.assertTrue(np.all(result == 0))

    def test_invalid_frame_size(self):
        audio = np.zeros(500, dtype=np.int16)

        with self.assertRaises(ValueError):
            self.resampler.process(audio)

    def test_invalid_data_type(self):
        audio = np.zeros(960, dtype=np.float32)

        with self.assertRaises(TypeError):
            self.resampler.process(audio)

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            self.resampler.process("invalid audio")

    def test_frame_counter(self):
        audio = np.zeros(960, dtype=np.int16)

        for _ in range(10):
            self.resampler.process(audio)

        self.assertEqual(
            self.resampler.get_status()[
                "frames_processed"
            ],
            10
        )

    def test_reset(self):
        audio = np.full(
            960, 10000, dtype=np.int16
        )

        self.resampler.process(audio)
        self.resampler.reset()

        self.assertEqual(
            self.resampler.get_status()[
                "frames_processed"
            ],
            0
        )

        result = self.resampler.process(
            np.zeros(960, dtype=np.int16)
        )

        self.assertTrue(np.all(result == 0))

    def test_independent_instances(self):
        microphone = AudioResampler()
        speaker = AudioResampler()

        microphone.process(
            np.full(960, 10000, dtype=np.int16)
        )

        result = speaker.process(
            np.zeros(960, dtype=np.int16)
        )

        self.assertTrue(np.all(result == 0))

    def test_continuous_processing(self):
        rng = np.random.default_rng(42)

        audio = rng.integers(
            -12000,
            12000,
            size=480000,
            dtype=np.int16
        )

        outputs = []

        for start in range(0, len(audio), 960):

            frame = audio[start:start + 960]

            outputs.append(
                self.resampler.process(frame)
            )

        combined = np.concatenate(outputs)

        expected = lfilter(
            self.resampler.taps,
            [1.0],
            audio.astype(np.float64)
        )[::3]

        expected = np.clip(
            np.rint(expected),
            -32768,
            32767
        ).astype(np.int16)

        error = np.max(
            np.abs(
                combined.astype(np.int32)
                - expected.astype(np.int32)
            )
        )

        print("\nContinuous resampling results:")
        print("Frames processed: 500")
        print("Output samples:", len(combined))
        print("Maximum PCM error:", error)

        self.assertEqual(len(combined), 160000)
        self.assertLessEqual(error, 1)

        self.assertEqual(
            self.resampler.get_status()[
                "frames_processed"
            ],
            500
        )


if __name__ == "__main__":
    unittest.main()