from cryptography.hazmat.primitives.asymmetric import mlkem

def generate_mlkem_keys():
    """
    Generate an ML-KEM-768 key pair.

    Returns:
        private_key: The recipient's private key.
        public_key: The recipient's public key.
    """

    private_key = mlkem.MLKEM768PrivateKey.generate()
    public_key = private_key.public_key()

    return private_key, public_key

def encapsulate_secret(public_key):
    """
    Generate a shared secret using the recipient's public key.

    Returns:
        shared_secret: A 32-byte shared secret.
        ciphertext: The ML-KEM encapsulation ciphertext.
    """

    shared_secret, ciphertext = public_key.encapsulate()

    return shared_secret, ciphertext

def decapsulate_secret(private_key, ciphertext):
    """
    Recover the shared secret using the recipient's private key.

    Returns:
        The recovered 32-byte shared secret.
    """

    shared_secret = private_key.decapsulate(ciphertext)

    return shared_secret