import asyncio
import io

import av
import edge_tts
import numpy as np


VOICES = {
    "ta": "ta-LK-KumarNeural",
    "si": "si-LK-SameeraNeural",
}


def detect_response_language(text):
    tamil = sum(
        "\u0b80" <= char <= "\u0bff"
        for char in text
    )

    sinhala = sum(
        "\u0d80" <= char <= "\u0dff"
        for char in text
    )

    if tamil > sinhala:
        return "ta"

    if sinhala > tamil:
        return "si"

    return "en"


async def _generate_audio(text, language):
    voice = VOICES[language]

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="+0%",
        volume="+0%",
    )

    audio = bytearray()

    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])

    if not audio:
        raise RuntimeError("No speech audio received.")

    return bytes(audio)


def synthesize_multilingual(text, language):
    if language not in VOICES:
        raise ValueError("Unsupported multilingual voice.")

    audio_bytes = asyncio.run(
        _generate_audio(text, language)
    )

    samples = []

    with av.open(
        io.BytesIO(audio_bytes), format="mp3"
    ) as container:

        resampler = av.AudioResampler(
            format="flt",
            layout="mono",
            rate=24000,
        )

        for frame in container.decode(audio=0):
            for converted in resampler.resample(frame):
                samples.append(
                    converted.to_ndarray().flatten()
                )

        for converted in resampler.resample(None):
            samples.append(
                converted.to_ndarray().flatten()
            )

    if not samples:
        raise RuntimeError("Audio decoding failed.")

    return np.concatenate(samples), 24000
