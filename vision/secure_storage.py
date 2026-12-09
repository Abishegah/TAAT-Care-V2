import os
from pathlib import Path
from platform import system

import keyring
from cryptography.fernet import Fernet


SERVICE_NAME = "TAAT-Care"
KEY_NAME = "profile-encryption-key"

def profile_directory():
    if system() == "Windows":
        base = os.getenv("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    else:
        base = os.getenv("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "TAAT-Care" / "profiles"


PROFILE_DIR = profile_directory()


def profile_keyring():
    if system() == "Linux":
        from keyring.backends.SecretService import Keyring

        # Require the desktop's secure service even if a fallback is installed.
        return Keyring()
    return keyring


def get_encryption_key():
    PROFILE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)

    store = profile_keyring()
    key = store.get_password(SERVICE_NAME, KEY_NAME)

    if key is None:
        if any(PROFILE_DIR.iterdir()):
            raise RuntimeError(
                "Encryption key missing. Existing data protected."
            )

        key = Fernet.generate_key().decode("ascii")

        store.set_password(SERVICE_NAME, KEY_NAME, key)

        if store.get_password(SERVICE_NAME, KEY_NAME) != key:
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
