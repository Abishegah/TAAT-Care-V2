from uuid import uuid4

from secure_storage import (
    PROFILE_DIR,
    encrypt_data,
    decrypt_data
)


def test_secure_storage():

    print("=== TAAT Care Secure Storage Test ===")

    test_data = b"TAAT Care Dummy Profile"

    PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = PROFILE_DIR / (
        f"storage_test_{uuid4().hex}.enc"
    )

    try:

        encrypted_data = encrypt_data(test_data)

        assert encrypted_data != test_data

        print("Encryption successful: True")

        with file_path.open("xb") as file:
            file.write(encrypted_data)

        print("Encrypted file saved:", file_path.exists())

        saved_data = file_path.read_bytes()

        assert test_data not in saved_data

        print("Plaintext not visible: True")

        decrypted_data = decrypt_data(saved_data)

        assert decrypted_data == test_data

        print("Decryption successful: True")

        print("Secure storage test passed.")

    finally:

        if file_path.exists():

            file_path.unlink()

            print(
                "Test file deleted:",
                not file_path.exists()
            )


if __name__ == "__main__":
    test_secure_storage()
