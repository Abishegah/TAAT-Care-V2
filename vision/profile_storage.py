
import base64
import json
from uuid import uuid4
from datetime import datetime, timezone

import numpy as np

if __package__:
    from .secure_storage import PROFILE_DIR, encrypt_data, decrypt_data
else:
    from secure_storage import PROFILE_DIR, encrypt_data, decrypt_data

SAMPLE_COUNT = 30
SAMPLE_SHAPE = (200, 200)


def save_profile(name, consent, samples=None):

    name = name.strip()

    if not name:
        raise ValueError("Name cannot be empty.")

    if consent is not True:
        raise ValueError("Consent is required.")

    encoded_samples = []

    if samples is not None:

        if len(samples) != SAMPLE_COUNT:
            raise ValueError(
                "Exactly 30 samples are required."
            )

        for sample in samples:

            if not isinstance(sample, np.ndarray):
                raise ValueError("Invalid sample type.")

            if sample.shape != SAMPLE_SHAPE:
                raise ValueError("Invalid sample dimensions.")

            if sample.dtype != np.uint8:
                raise ValueError("Invalid sample data type.")

            encoded_sample = base64.b64encode(
                sample.tobytes()
            ).decode("ascii")

            encoded_samples.append(encoded_sample)

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    profile_id = uuid4().hex

    profile = {
        "schema_version": 2,
        "profile_id": profile_id,
        "name": name,
        "consent": True,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "sample_count": len(encoded_samples),
        "sample_shape": list(SAMPLE_SHAPE),
        "sample_dtype": "uint8",
        "samples": encoded_samples
    }

    profile_data = json.dumps(
        profile,
        ensure_ascii=False
    ).encode("utf-8")

    encrypted_data = encrypt_data(profile_data)

    file_path = PROFILE_DIR / f"{profile_id}.enc"

    try:
        with file_path.open("xb") as file:
            try:
                file.write(encrypted_data)
                file.flush()
            except Exception:
                file.close()
                file_path.unlink(missing_ok=True)
                raise

    except FileExistsError:
        raise RuntimeError("Profile ID already exists.")

    return profile_id


def load_profile(profile_id):

    if (
        not isinstance(profile_id, str)
        or len(profile_id) != 32
        or any(
            c not in "0123456789abcdef"
            for c in profile_id
        )
    ):
        raise ValueError("Invalid profile ID.")

    file_path = PROFILE_DIR / f"{profile_id}.enc"

    encrypted_data = file_path.read_bytes()

    decrypted_data = decrypt_data(encrypted_data)

    profile = json.loads(
        decrypted_data.decode("utf-8")
    )

    if profile.get("profile_id") != profile_id:
        raise ValueError("Profile ID mismatch.")

    if profile.get("consent") is not True:
        raise ValueError("Valid consent is required.")

    return profile


def load_samples(profile_id):

    profile = load_profile(profile_id)

    encoded_samples = profile.get("samples", [])

    if not encoded_samples:
        return []

    if (
        profile.get("sample_count") != SAMPLE_COUNT
        or len(encoded_samples) != SAMPLE_COUNT
        or profile.get("sample_shape") != list(SAMPLE_SHAPE)
        or profile.get("sample_dtype") != "uint8"
    ):
        raise ValueError("Invalid sample metadata.")

    samples = []

    for encoded_sample in encoded_samples:

        raw_data = base64.b64decode(
            encoded_sample,
            validate=True
        )

        if len(raw_data) != 40000:
            raise ValueError("Invalid sample size.")

        sample = np.frombuffer(
            raw_data,
            dtype=np.uint8
        ).reshape(SAMPLE_SHAPE).copy()

        samples.append(sample)

    return samples


if __name__ == "__main__":

    print("=== TAAT Care Encrypted Sample Storage Test ===")

    profile_id = None

    dummy_samples = [
        np.full(
            SAMPLE_SHAPE,
            i,
            dtype=np.uint8
        )
        for i in range(SAMPLE_COUNT)
    ]

    try:

        profile_id = save_profile(
            "Synthetic Test User",
            True,
            dummy_samples
        )

        profile = load_profile(profile_id)

        restored_samples = load_samples(profile_id)

        file_path = PROFILE_DIR / f"{profile_id}.enc"

        encrypted_file = file_path.read_bytes()

        metadata_valid = (
            profile["name"] == "Synthetic Test User"
        )

        consent_valid = profile["consent"] is True

        count_valid = (
            len(restored_samples) == SAMPLE_COUNT
        )

        samples_valid = count_valid and all(
            np.array_equal(original, restored)
            for original, restored in zip(
                dummy_samples,
                restored_samples
            )
        )

        plaintext_hidden = (
            b"Synthetic Test User" not in encrypted_file
        )

        print("Profile created:", file_path.is_file())
        print("Metadata verification:", metadata_valid)
        print("Consent verification:", consent_valid)
        print("Samples restored:", len(restored_samples))
        print("Sample count verification:", count_valid)
        print("Sample data verification:", samples_valid)
        print("Plaintext not visible:", plaintext_hidden)

        assert metadata_valid
        assert consent_valid
        assert count_valid
        assert samples_valid
        assert plaintext_hidden

        print("Encrypted sample storage test passed.")

    finally:

        if profile_id is not None:

            file_path = PROFILE_DIR / f"{profile_id}.enc"

            file_path.unlink(missing_ok=True)

            print(
                "Test profile deleted:",
                not file_path.exists()
            )
