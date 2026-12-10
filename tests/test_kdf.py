from mlkem_utils import (
    generate_mlkem_keys,
    encapsulate_secret,
    decapsulate_secret
)

from kdf_utils import (
    generate_salt,
    derive_aes_key
)


def main():
    print("Testing PQ-Vault HKDF-SHA256")
    print("--------------------------------")

    #generate ML-KEM keys
    private_key, public_key = generate_mlkem_keys()

    print("[SUCCESS] ML-KEM keys generated.")

    #sender establishes a shared secret
    sender_secret, ciphertext = encapsulate_secret(public_key)

    print("[SUCCESS] Shared secret established.")

    #generate a random salt
    salt = generate_salt()

    print("[SUCCESS] HKDF salt generated.")

    #sender derives the AES key
    sender_aes_key = derive_aes_key(sender_secret, salt)

    print("[SUCCESS] Sender AES key derived.")

    #receiver recovers the shared secret
    recipient_secret = decapsulate_secret(
        private_key,
        ciphertext
    )

    #receiver derives the same AES key
    recipient_aes_key = derive_aes_key(recipient_secret, salt)

    print("[SUCCESS] Recipient AES key derived.")

    #compare the derived AES keys
    assert sender_aes_key == recipient_aes_key

    print("[SUCCESS] Both AES keys match!")

    #verify the key length
    assert len(sender_aes_key) == 32

    print("[SUCCESS] AES key is 32 bytes (256 bits).")

    print("--------------------------------")
    print("All HKDF-SHA256 tests passed!")

if __name__ == "__main__":
    main()