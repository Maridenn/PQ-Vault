from mlkem_utils import (
    generate_mlkem_keys,
    encapsulate_secret,
    decapsulate_secret
)

def main():
    print("Testing PQ-Vault ML-KEM-768")
    print("--------------------------------")

    #generate the receiver key pair
    private_key, public_key = generate_mlkem_keys()

    print("[SUCCESS] ML-KEM-768 key pair generated.")

    #sender encapsulates a shared secret
    shared_secret_sender, ciphertext = encapsulate_secret(
        public_key
    )

    print("[SUCCESS] Shared secret encapsulated.")

    #recipient recovers the shared secret
    shared_secret_recipient = decapsulate_secret(
        private_key,
        ciphertext
    )

    print("[SUCCESS] Shared secret decapsulated.")

    #compare both shared secrets
    assert shared_secret_sender == shared_secret_recipient

    print("[SUCCESS] Both shared secrets match!")

    #display the sizes
    print("\nML-KEM-768 information:")
    print("Shared secret:", len(shared_secret_sender), "bytes")
    print("Ciphertext:", len(ciphertext), "bytes")
    print("--------------------------------")
    print("All ML-KEM-768 tests passed!")

if __name__ == "__main__":
    main()