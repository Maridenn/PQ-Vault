from contact_manager import (
    get_verified_contacts,
    get_contact_public_key
)

print("Testing verified contacts...")

contacts = get_verified_contacts()

print("\nVerified contacts:")

for contact in contacts:
    print("-", contact["name"])

if contacts:
    selected_contact = contacts[0]

    public_key = get_contact_public_key(
        selected_contact["id"]
    )

    print("\n[SUCCESS] Public key loaded for:",
          selected_contact["name"])
else:
    print("\nNo verified contacts available.")