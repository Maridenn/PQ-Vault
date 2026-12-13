import tempfile
import unittest
import json

from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization

from mlkem_utils import generate_mlkem_keys
from contact_manager import (
    import_contact,
    get_contacts
)

from contact_manager import (
    import_contact,
    get_contacts,
    verify_contact,
    delete_contact
)

class TestContactManager(unittest.TestCase):

    def test_import_contact(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir)

            # Create separate temporary contact storage.
            contact_directory = temp_path / "contacts"
            public_key_directory = contact_directory / "public_keys"
            contacts_file = contact_directory / "contacts.json"

            # Generate a test recipient key pair.
            private_key, public_key = generate_mlkem_keys()

            # Save only the public key for import.
            recipient_public_path = temp_path / "recipient_public.pem"

            recipient_public_path.write_bytes(
                public_key.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

            # Redirect contact storage to temporary folders.
            with patch("contact_manager.CONTACT_DIRECTORY", contact_directory), \
                 patch("contact_manager.PUBLIC_KEY_DIRECTORY", public_key_directory), \
                 patch("contact_manager.CONTACTS_FILE", contacts_file):

                contact = import_contact(
                    "Alice",
                    recipient_public_path
                )

                # Check contact information.
                self.assertEqual(contact["name"], "Alice")
                self.assertFalse(contact["verified"])
                self.assertTrue(contact["fingerprint"])

                # Check that the public key was saved.
                saved_key = public_key_directory / contact["public_key_file"]
                self.assertTrue(saved_key.exists())

                #check that contact information was saved
                contacts = get_contacts()

                self.assertEqual(len(contacts), 1)
                self.assertEqual(contacts[0]["name"], "Alice")

                #check that the JSON file contains valid data
                saved_contacts = json.loads(
                    contacts_file.read_text(encoding="utf-8")
                )

                self.assertEqual(saved_contacts[0]["id"], contact["id"])


    def test_verify_contact(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            contact_directory = temp_path / "contacts"
            public_key_directory = contact_directory / "public_keys"
            contacts_file = contact_directory / "contacts.json"

            private_key, public_key = generate_mlkem_keys()

            recipient_public_path = temp_path / "recipient_public.pem"

            recipient_public_path.write_bytes(
                public_key.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

            with patch("contact_manager.CONTACT_DIRECTORY", contact_directory), \
                 patch("contact_manager.PUBLIC_KEY_DIRECTORY", public_key_directory), \
                 patch("contact_manager.CONTACTS_FILE", contacts_file):

                contact = import_contact("Alice", recipient_public_path)

                verified_contact = verify_contact(
                    contact["id"],
                    contact["fingerprint"]
                )

                self.assertTrue(verified_contact["verified"])

    def test_wrong_fingerprint_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            contact_directory = temp_path / "contacts"
            public_key_directory = contact_directory / "public_keys"
            contacts_file = contact_directory / "contacts.json"

            private_key, public_key = generate_mlkem_keys()

            recipient_public_path = temp_path / "recipient_public.pem"

            recipient_public_path.write_bytes(
                public_key.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

            with patch("contact_manager.CONTACT_DIRECTORY", contact_directory), \
                 patch("contact_manager.PUBLIC_KEY_DIRECTORY", public_key_directory), \
                 patch("contact_manager.CONTACTS_FILE", contacts_file):

                contact = import_contact("Alice", recipient_public_path)

                with self.assertRaises(ValueError):
                    verify_contact(
                        contact["id"],
                        "0000:0000:0000"
                    )

                self.assertFalse(get_contacts()[0]["verified"])

    def test_delete_contact(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            contact_directory = temp_path / "contacts"
            public_key_directory = contact_directory / "public_keys"
            contacts_file = contact_directory / "contacts.json"

            private_key, public_key = generate_mlkem_keys()

            recipient_public_path = temp_path / "recipient_public.pem"

            recipient_public_path.write_bytes(
                public_key.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

            with patch("contact_manager.CONTACT_DIRECTORY", contact_directory), \
                 patch("contact_manager.PUBLIC_KEY_DIRECTORY", public_key_directory), \
                 patch("contact_manager.CONTACTS_FILE", contacts_file):

                contact = import_contact("Alice", recipient_public_path)

                saved_key = (
                    public_key_directory /
                    contact["public_key_file"]
                )

                self.assertTrue(saved_key.exists())

                delete_contact(contact["id"])

                self.assertEqual(get_contacts(), [])
                self.assertFalse(saved_key.exists())

if __name__ == "__main__":
    unittest.main()