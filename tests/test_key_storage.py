from pathlib import Path
from tempfile import TemporaryDirectory

from mlkem_utils import (
    generate_mlkem_keys,
    save_mlkem_keys,
    load_public_key,
    load_private_key,
    encapsulate_secret,
    decapsulate_secret
)

def main():
    print("Testing PQ-Vault Key Storage")
    print("--------------------------------")

    with TemporaryDirectory() as temp_folder:

        #generate an ML-KEM key pair
        private_key, public_key = generate_mlkem_keys()

        print("[SUCCESS] ML-KEM key pair generated.")

        #save both keys
        public_path, private_path = save_mlkem_keys(
            private_key,
            public_key,
            temp_folder
        )

        print("[SUCCESS] Public key saved.")
        print("[SUCCESS] Private key saved.")

        #load the keys from disk
        loaded_public_key = load_public_key(public_path)
        loaded_private_key = load_private_key(private_path)

        print("[SUCCESS] Public key loaded.")
        print("[SUCCESS] Private key loaded.")

        #use the loaded public key to encapsulate a secret
        sender_secret, ciphertext = encapsulate_secret(
            loaded_public_key
        )

        #use the loaded private key to recover the secret
        recipient_secret = decapsulate_secret(
            loaded_private_key,
            ciphertext
        )

        #verify that both secrets match
        assert sender_secret == recipient_secret

        print("[SUCCESS] Loaded keys work correctly.")
        print("[SUCCESS] Shared secrets match.")

        #check that the key files exist
        assert Path(public_path).exists()
        assert Path(private_path).exists()

        print("[SUCCESS] Key files exist.")

    print("--------------------------------")
    print("All key-storage tests passed!")

if __name__ == "__main__":
    main()