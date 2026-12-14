from pathlib import Path

#key storage locations
KEY_DIRECTORY = Path("keys/my_keys")
PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

#ui styling
APP_TITLE = "PQ-Vault | Post-Quantum File Vault"
FONT_FAMILY = "Arial"
BG_MAIN = "#F4F6F9"
FG_PRIMARY = "#1E293B"
FG_MUTED = "#475569"