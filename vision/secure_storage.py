import os
from pathlib import Path

import keyring
from cryptography.fernet import Fernet


SERVICE_NAME = "TAAT-Care"
KEY_NAME = "profile-encryption-key"

PROFILE_DIR = (
    Path(os.environ["LOCALAPPDATA"])
    / "TAAT-Care"
    / "profiles"
)


def get_encryption_key():
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    key = keyring.get_password(SERVICE_NAME, KEY_NAME)

    if key is None:
        if any(PROFILE_DIR.iterdir()):
            raise RuntimeError(
                "Encryption key missing. Existing data protected."
            )

        key = Fernet.generate_key().decode("ascii")

        keyring.set_password(SERVICE_NAME, KEY_NAME, key)

        if keyring.get_password(SERVICE_NAME, KEY_NAME) != key:
            raise RuntimeError("Key storage verification failed.")

    return key.encode("ascii")


def encrypt_data(data: bytes) -> bytes:
    cipher = Fernet(get_encryption_key())
    return cipher.encrypt(data)


def decrypt_data(data: bytes) -> bytes:
    cipher = Fernet(get_encryption_key())
    return cipher.decrypt(data)


if __name__ == "__main__":
    test_data = b"TAAT Care Secure Storage"

    encrypted = encrypt_data(test_data)
    decrypted = decrypt_data(encrypted)

    print("Encryption:", encrypted != test_data)
    print("Decryption:", decrypted == test_data)
    print("Secure storage path:", PROFILE_DIR)
    print("Secure storage test completed.")
