from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.exceptions import InvalidTag

from mlkem_utils import generate_mlkem_keys
from vault import encrypt_file, decrypt_file


def test_tampering_detection():
    print("Testing PQ-Vault tampering detection")
    print("------------------------------------")

    with TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir)

        original_file = temp / "original.txt"
        encrypted_file = temp / "original.pq"
        tampered_file = temp / "tampered.pq"
        decrypted_file = temp / "decrypted.txt"

        original_file.write_text(
            "This is a secret PQ-Vault test file."
        )

        private_key, public_key = generate_mlkem_keys()

        encrypt_file(
            original_file,
            encrypted_file,
            public_key
        )

        encrypted_data = bytearray(encrypted_file.read_bytes())

        #modify one byte near the end of the encrypted file
        encrypted_data[-1] ^= 1

        tampered_file.write_bytes(encrypted_data)

        try:
            decrypt_file(
                tampered_file,
                decrypted_file,
                private_key
            )

            print("[FAILED] Modified file was accepted.")

        except InvalidTag:
            print("[SUCCESS] Modified file was detected!")

    print("------------------------------------")
    print("Tampering test completed.")

if __name__ == "__main__":
    test_tampering_detection()