from secure_storage import PROFILE_DIR


def delete_profile(profile_id):

    if (
        len(profile_id) != 32
        or any(
            c not in "0123456789abcdef"
            for c in profile_id
        )
    ):
        raise ValueError("Invalid profile ID.")

    file_path = PROFILE_DIR / f"{profile_id}.enc"

    if not file_path.is_file():
        print("Profile not found.")
        return False

    file_path.unlink()

    return not file_path.exists()


if __name__ == "__main__":

    print("=== TAAT Care Profile Deletion ===")

    profile_id = input(
        "Enter profile ID: "
    ).strip()

    confirmation = input(
        "Confirm profile deletion? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":

        print("Profile deletion cancelled.")

    else:

        try:

            result = delete_profile(profile_id)

            print("Profile deleted:", result)

        except (ValueError, OSError) as error:

            print("Error:", error)
