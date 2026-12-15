from datetime import datetime
import shutil
from mlkem_utils import (
    generate_mlkem_keys,
    save_mlkem_keys
)
from ui.config import KEY_DIRECTORY

def generate_my_keys(key_directory=KEY_DIRECTORY):
    """
    Generate a new key pair only if no existing key files are present.
    Never overwrite existing keys.
    """

    key_directory.mkdir(parents=True, exist_ok=True)

    public_path = key_directory / "public_key.pem"
    private_path = key_directory / "private_key.pem"

    if public_path.exists() or private_path.exists():
        raise FileExistsError(
            "A key file already exists. "
            "PQ-Vault will not overwrite existing keys."
        )

    private_key, public_key = generate_mlkem_keys()

    return save_mlkem_keys(
        private_key,
        public_key,
        key_directory
    )

def archive_existing_keys(key_directory=KEY_DIRECTORY):
    """
    Move existing key files into a timestamped archive folder.
    """

    key_directory = key_directory

    public_path = key_directory / "public_key.pem"
    private_path = key_directory / "private_key.pem"

    existing_files = [
        path for path in (public_path, private_path)
        if path.exists()
    ]

    if not existing_files:
        return None

    archive_root = key_directory / "archive"
    archive_root.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_directory = archive_root / timestamp

    counter = 1

    while archive_directory.exists():
        archive_directory = archive_root / f"{timestamp}_{counter}"
        counter += 1

    archive_directory.mkdir()

    for key_file in existing_files:
        shutil.move(
            str(key_file),
            str(archive_directory / key_file.name)
        )

    return archive_directory

def regenerate_my_keys(key_directory=KEY_DIRECTORY):
    """
    Archive existing keys, then generate a new key pair.
    """

    key_directory.mkdir(parents=True, exist_ok=True)

    archive_directory = archive_existing_keys(key_directory)

    try:
        new_public, new_private = generate_my_keys(key_directory)

    except Exception:
        #if generation fails, try to restore archived files
        if archive_directory is not None:
            for archived_file in archive_directory.iterdir():
                destination = key_directory / archived_file.name

                if not destination.exists():
                    shutil.move(
                        str(archived_file),
                        str(destination)
                    )

        raise

    return archive_directory, new_public, new_private