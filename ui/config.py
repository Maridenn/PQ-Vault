from pathlib import Path

#application data directory
APP_DATA_DIRECTORY = Path.home() / ".pq-vault"

#key storage locations
KEY_DIRECTORY = APP_DATA_DIRECTORY / "keys" / "my_keys"

PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

#contact storage location
CONTACT_DIRECTORY = APP_DATA_DIRECTORY / "keys" / "contacts"
PUBLIC_KEY_DIRECTORY = CONTACT_DIRECTORY / "public_keys"
CONTACTS_FILE = CONTACT_DIRECTORY / "contacts.json"

#ui styling
APP_TITLE = "PQ-Vault | Post-Quantum File Vault"
FONT_FAMILY = "Arial"
BG_MAIN = "#F4F6F9"
FG_PRIMARY = "#1E293B"
FG_MUTED = "#475569"