import json
from uuid import uuid4
from datetime import datetime, timezone

from secure_storage import (
    PROFILE_DIR,
    encrypt_data,
    decrypt_data
)


def save_profile(name, consent):
    name = name.strip()

    if not name:
        raise ValueError("Name cannot be empty.")

    if consent is not True:
        raise ValueError("Consent is required.")

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    profile_id = uuid4().hex

    profile = {
        "profile_id": profile_id,
        "name": name,
        "consent": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    profile_data = json.dumps(
        profile,
        ensure_ascii=False
    ).encode("utf-8")

    encrypted_data = encrypt_data(profile_data)

    file_path = PROFILE_DIR / f"{profile_id}.enc"

    with file_path.open("xb") as file:
        file.write(encrypted_data)

    return profile_id


def load_profile(profile_id):
    if (
        len(profile_id) != 32
        or any(c not in "0123456789abcdef" for c in profile_id)
    ):
        raise ValueError("Invalid profile ID.")

    file_path = PROFILE_DIR / f"{profile_id}.enc"

    encrypted_data = file_path.read_bytes()

    decrypted_data = decrypt_data(encrypted_data)

    return json.loads(decrypted_data.decode("utf-8"))


if __name__ == "__main__":
    print("=== TAAT Care Profile Storage ===")

    profile_id = save_profile("Dummy User", True)

    profile = load_profile(profile_id)

    print("Profile created: True")
    print("Profile ID:", profile_id)
    print("Profile verification:", profile["name"] == "Dummy User")
    print("Consent verification:", profile["consent"] is True)
