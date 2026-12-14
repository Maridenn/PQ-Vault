import json
import uuid
import hashlib
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import (
    load_pem_public_key
)
from cryptography.hazmat.primitives.asymmetric import mlkem

CONTACT_DIRECTORY = Path("keys/contacts")
PUBLIC_KEY_DIRECTORY = CONTACT_DIRECTORY / "public_keys"
CONTACTS_FILE = CONTACT_DIRECTORY / "contacts.json"

def calculate_fingerprint(public_key):
    """
    Calculate the SHA-256 fingerprint of a public key.
    """

    public_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo
    )

    fingerprint = hashlib.sha256(public_der).hexdigest()

    #format fingerprint into readable groups
    return ":".join(
        fingerprint[i:i + 4]
        for i in range(0, len(fingerprint), 4)
    ).upper()

def import_contact(name, public_key_path):
    """
    Import another person's ML-KEM-768 public key.
    New contacts are unverified by default.
    """

    name = name.strip()

    if not name:
        raise ValueError("Contact name cannot be empty.")

    public_key_path = Path(public_key_path)

    if not public_key_path.is_file():
        raise FileNotFoundError("Public key file was not found.")

    public_key = load_pem_public_key(
        public_key_path.read_bytes()
    )

    if not isinstance(public_key, mlkem.MLKEM768PublicKey):
        raise ValueError(
            "The selected file is not an ML-KEM-768 public key."
        )

    fingerprint = calculate_fingerprint(public_key)

    PUBLIC_KEY_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    CONTACT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    if CONTACTS_FILE.exists():
        contacts = json.loads(
            CONTACTS_FILE.read_text(encoding="utf-8")
        )
    else:
        contacts = []

    contact_id = uuid.uuid4().hex

    key_filename = f"{contact_id}.pem"
    saved_key_path = PUBLIC_KEY_DIRECTORY / key_filename

    saved_key_path.write_bytes(
        public_key.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )

    contact = {
        "id": contact_id,
        "name": name,
        "public_key_file": key_filename,
        "fingerprint": fingerprint,
        "verified": False
    }

    contacts.append(contact)

    CONTACTS_FILE.write_text(
        json.dumps(contacts, indent=4),
        encoding="utf-8"
    )

    return contact

def get_contacts():
    """
    Return all saved contacts.
    """

    if not CONTACTS_FILE.exists():
        return []

    return json.loads(
        CONTACTS_FILE.read_text(encoding="utf-8")
    )

def get_verified_contacts():
    """
    Return only contacts that have been verified.
    """

    contacts = get_contacts()

    return [
        contact for contact in contacts
        if contact.get("verified") is True
    ]

def get_contact_public_key(contact_id):
    """
    Load the public key belonging to a verified contact.
    """

    contacts = get_verified_contacts()

    for contact in contacts:
        if contact["id"] == contact_id:

            key_path = (
                PUBLIC_KEY_DIRECTORY /
                contact["public_key_file"]
            )

            if not key_path.is_file():
                raise FileNotFoundError(
                    "Contact public key file was not found."
                )

            public_key = load_pem_public_key(
                key_path.read_bytes()
            )

            if not isinstance(public_key, mlkem.MLKEM768PublicKey):
                raise ValueError(
                    "Invalid ML-KEM-768 public key."
                )

            return public_key

    raise ValueError(
        "Verified contact not found."
    )
    
def verify_contact(contact_id, confirmed_fingerprint):
    """
    Mark a contact as verified after the user confirms
    that its fingerprint matches through a trusted channel.
    """

    contacts = get_contacts()

    for contact in contacts:
        if contact["id"] == contact_id:

            expected = contact["fingerprint"].replace(":", "").upper()
            supplied = confirmed_fingerprint.replace(":", "").upper()

            if expected != supplied:
                raise ValueError(
                    "Fingerprint does not match. "
                    "Contact was not verified."
                )

            contact["verified"] = True

            CONTACTS_FILE.write_text(
                json.dumps(contacts, indent=4),
                encoding="utf-8"
            )
            return contact
    raise ValueError("Contact not found.")

def delete_contact(contact_id):
    """
    Delete a contact and its stored public key.
    """

    contacts = get_contacts()

    for contact in contacts:
        if contact["id"] == contact_id:

            key_path = (
                PUBLIC_KEY_DIRECTORY /
                contact["public_key_file"]
            )

            if key_path.exists():
                key_path.unlink()

            contacts.remove(contact)

            CONTACTS_FILE.write_text(
                json.dumps(contacts, indent=4),
                encoding="utf-8"
            )
            return True
    raise ValueError("Contact not found.")