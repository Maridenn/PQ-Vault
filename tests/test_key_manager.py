import tempfile
import unittest
from pathlib import Path
from key_manager import (
    generate_my_keys,
    regenerate_my_keys
)

class TestKeyManager(unittest.TestCase):

    def test_generate_new_keys(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            key_directory = Path(temp_dir)

            public_path, private_path = generate_my_keys(
                key_directory
            )

            self.assertTrue(public_path.exists())
            self.assertTrue(private_path.exists())

    def test_generation_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            key_directory = Path(temp_dir)

            public_path, private_path = generate_my_keys(
                key_directory
            )

            original_public = public_path.read_bytes()
            original_private = private_path.read_bytes()

            with self.assertRaises(FileExistsError):
                generate_my_keys(key_directory)

            self.assertEqual(
                public_path.read_bytes(),
                original_public
            )
            self.assertEqual(
                private_path.read_bytes(),
                original_private
            )

    def test_regeneration_preserves_old_keys(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            key_directory = Path(temp_dir)

            old_public, old_private = generate_my_keys(
                key_directory
            )

            original_public = old_public.read_bytes()
            original_private = old_private.read_bytes()

            archive_path, new_public, new_private = (
                regenerate_my_keys(key_directory)
            )

            self.assertTrue(archive_path.exists())
            self.assertTrue(new_public.exists())
            self.assertTrue(new_private.exists())

            self.assertEqual(
                (archive_path / "public_key.pem").read_bytes(),
                original_public
            )

            self.assertEqual(
                (archive_path / "private_key.pem").read_bytes(),
                original_private
            )

            self.assertNotEqual(
                new_public.read_bytes(),
                original_public
            )

if __name__ == "__main__":
    unittest.main()