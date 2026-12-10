from pathlib import Path
from tempfile import TemporaryDirectory
from mlkem_utils import generate_mlkem_keys
from vault import encrypt_file, decrypt_file


def main():
    print("Testing PQ-Vault File Encryption")
    print("--------------------------------")

    #generate the receiver key pair
    private_key, public_key = generate_mlkem_keys()

    print("[SUCCESS] ML-KEM key pair generated.")

    with TemporaryDirectory() as temp_folder:

        folder = Path(temp_folder)

        original_file = folder / "original.txt"
        encrypted_file = folder / "encrypted.pq"
        decrypted_file = folder / "decrypted.txt"

        #create sample content
        original_content = (
            b"Hello! This is my first PQ-Vault file encryption test."
        )

        original_file.write_bytes(original_content)

        print("[SUCCESS] Sample file created.")

        #encrypt the file
        encrypt_file(
            original_file,
            encrypted_file,
            public_key
        )

        print("[SUCCESS] File encrypted.")

        #decrypt the file
        decrypt_file(
            encrypted_file,
            decrypted_file,
            private_key
        )

        print("[SUCCESS] File decrypted.")

        #compare original and decrypted contents
        decrypted_content = decrypted_file.read_bytes()

        assert original_content == decrypted_content

        print("[SUCCESS] Original file successfully restored.")

        #confirm that an encrypted file was created
        assert encrypted_file.exists()

        print("[SUCCESS] Encrypted .pq file created.")

    print("--------------------------------")
    print("All PQ-Vault file tests passed!")

if __name__ == "__main__":
    main()