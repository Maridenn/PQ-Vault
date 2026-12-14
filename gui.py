import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from pathlib import Path

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from mlkem_utils import load_public_key, load_private_key
from vault import encrypt_file, decrypt_file

from key_manager import (
    generate_my_keys,
    regenerate_my_keys
)

from contact_manager import (
    import_contact,
    get_contacts,
    get_verified_contacts,
    get_contact_public_key,
    verify_contact,
    delete_contact,
    calculate_fingerprint
)

#key storage location
KEY_DIRECTORY = Path("keys/my_keys")
PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

#key management
def generate_keys():
    try:
        public_path, private_path = generate_my_keys(
            KEY_DIRECTORY
        )

        messagebox.showinfo(
            "Keys generated",
            "Your ML-KEM-768 key pair was generated successfully!\n\n"
            f"Public key:\n{public_path}\n\n"
            f"Private key:\n{private_path}\n\n"
            "Keep your private key secure."
        )

    except FileExistsError as error:
        messagebox.showwarning(
            "Keys already exist",
            str(error) + "\n\n"
            "Use Regenerate Keys if you intentionally want a new pair."
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Key generation failed", str(error))

def regenerate_keys():
    confirmation = messagebox.askyesno(
        "Confirm key regeneration",
        "Are you sure you want to regenerate your keys?\n\n"
        "Your existing key files will be archived first.\n"
        "Files encrypted for your old public key will still require "
        "the matching old private key.\n\n"
        "Continue?"
    )

    if not confirmation:
        return

    try:
        archive_path, public_path, private_path = (
            regenerate_my_keys(KEY_DIRECTORY)
        )

        archive_message = (
            f"Old keys archived at:\n{archive_path}"
            if archive_path
            else "No previous keys needed archiving."
        )

        messagebox.showinfo(
            "Keys regenerated",
            "A new key pair was generated successfully!\n\n"
            f"{archive_message}\n\n"
            f"New public key:\n{public_path}\n\n"
            f"New private key:\n{private_path}"
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror(
            "Key regeneration failed",
            str(error)
        )

#contact management
def manage_contacts():
    contact_window = tk.Toplevel(root)
    contact_window.title("PQ-Vault | Manage Contacts")
    contact_window.geometry("650x480")
    contact_window.resizable(False, False)

    tk.Label(
        contact_window,
        text="MANAGE CONTACTS",
        font=("Arial", 18, "bold")
    ).pack(pady=(15, 5))

    tk.Label(
        contact_window,
        text="Import and manage recipient public keys.",
        font=("Arial", 10)
    ).pack(pady=5)
    
    #container for contact list and details
    details_frame = tk.Frame(contact_window)
    details_frame.pack(pady=10)

    #contact list
    contact_list = tk.Listbox(
        details_frame,
        width=75,
        height=10,
        font=("Arial", 10)
    )
    contact_list.pack(pady=10)
    
    #fingerprint details
    details_label = tk.Label(
        details_frame,
        text="Select a contact to view its fingerprint.",
        font=("Arial", 9),
        wraplength=600,
        justify="left",
        anchor="w"
    )
    details_label.pack(
        padx=15,
        pady=5,
        fill="x",
        anchor="w"
    )
    
    #keep contact records associated with list positions
    displayed_contacts = []

    def refresh_contacts():
        nonlocal displayed_contacts

        contact_list.delete(0, tk.END)
        displayed_contacts = get_contacts()

        for contact in displayed_contacts:
            status = (
                "VERIFIED"
                if contact["verified"]
                else "UNVERIFIED"
            )

            contact_list.insert(
                tk.END,
                f'{contact["name"]}  |  {status}'
            )

        details_label.config(
            text="Select a contact to view its fingerprint."
        )

    def get_selected_contact():
        selection = contact_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No contact selected",
                "Please select a contact first.",
                parent=contact_window
            )
            return None

        return displayed_contacts[selection[0]]
    
    
    # Display information when a contact is selected
    def show_contact_details(event=None):
        selection = contact_list.curselection()

        if not selection:
            return

        contact = displayed_contacts[selection[0]]

        if contact["verified"]:
            details_label.config(
                text=(
                    f'Name: {contact["name"]}\n'
                    f'Status: Verified\n'
                    f'Fingerprint:\n{contact["fingerprint"]}'
                )
            )
        else:
            details_label.config(
                text=(
                    f'Name: {contact["name"]}\n'
                    f'Status: Unverified\n'
                    "Fingerprint: Hidden until verification."
                )
            )

    # Import a new contact
    def import_new_contact():
        name = simpledialog.askstring(
            "Import Contact",
            "Enter the recipient's name:",
            parent=contact_window
        )

        if name is None:
            return

        public_key_path = filedialog.askopenfilename(
            title="Select recipient public key",
            filetypes=[
                ("PEM public keys", "*.pem"),
                ("All files", "*.*")
            ],
            parent=contact_window
        )

        if not public_key_path:
            return

        try:
            contact = import_contact(name, public_key_path)

            refresh_contacts()

            messagebox.showinfo(
                "Contact imported",
                f'Contact "{contact["name"]}" was imported.\n\n'
                "Remember to compare the fingerprint through "
                "a trusted channel before verifying this contact.",
                parent=contact_window
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Import failed",
                str(error),
                parent=contact_window
            )

    def verify_selected_contact():
        contact = get_selected_contact()

        if contact is None:
            return

        if contact["verified"]:
            messagebox.showinfo(
                "Already verified",
                "This contact is already marked as verified.",
                parent=contact_window
            )
            return

        confirmed_fingerprint = simpledialog.askstring(
            "Verify Fingerprint",
            "Compare the fingerprint below with the recipient "
            "through a trusted channel, then enter the confirmed "
            "fingerprint:\n\n"
            f'{contact["fingerprint"]}',
            parent=contact_window
        )

        if confirmed_fingerprint is None:
            return

        try:
            verify_contact(
                contact["id"],
                confirmed_fingerprint
            )

            refresh_contacts()

            messagebox.showinfo(
                "Contact verified",
                f'{contact["name"]} is now marked as verified.',
                parent=contact_window
            )

        except ValueError as error:
            messagebox.showerror(
                "Verification failed",
                str(error),
                parent=contact_window
            )

    def delete_selected_contact():
        contact = get_selected_contact()

        if contact is None:
            return

        confirmed = messagebox.askyesno(
            "Delete Contact",
            f'Are you sure you want to delete "{contact["name"]}"?\n\n'
            "Its saved public key will also be deleted.",
            parent=contact_window
        )

        if not confirmed:
            return

        try:
            delete_contact(contact["id"])
            refresh_contacts()

            messagebox.showinfo(
                "Contact deleted",
                "The contact was deleted successfully.",
                parent=contact_window
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Deletion failed",
                str(error),
                parent=contact_window
            )

    contact_list.bind(
        "<<ListboxSelect>>",
        show_contact_details
    )

    button_frame = tk.Frame(contact_window)
    button_frame.pack(pady=10)

    tk.Button(
        button_frame,
        text="Import Contact",
        width=16,
        command=import_new_contact
    ).grid(row=0, column=0, padx=5, pady=5)

    tk.Button(
        button_frame,
        text="Verify Contact",
        width=16,
        command=verify_selected_contact
    ).grid(row=0, column=1, padx=5, pady=5)

    tk.Button(
        button_frame,
        text="Delete Contact",
        width=16,
        command=delete_selected_contact
    ).grid(row=0, column=2, padx=5, pady=5)

    tk.Button(
        contact_window,
        text="Close",
        width=15,
        command=contact_window.destroy
    ).pack(pady=5)

    refresh_contacts()

#my identity window
def show_my_identity(root):
    if not PUBLIC_KEY_PATH.exists():
        messagebox.showwarning(
            "Keys Not Found",
            "Please generate your keys first."
        )
        return

    try:
        public_key = load_public_key(PUBLIC_KEY_PATH)
        fingerprint = calculate_fingerprint(public_key)

    except Exception as error:
        messagebox.showerror(
            "Error",
            f"Could not load your public key:\n{error}"
        )
        return

    identity_window = tk.Toplevel(root)
    identity_window.title("My Identity")
    identity_window.geometry("550x300")
    identity_window.resizable(False, False)

    tk.Label(
        identity_window,
        text="My Identity",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    #display public key location
    tk.Label(
        identity_window,
        text="Your Public Key Location:",
        font=("Arial", 11, "bold")
    ).pack()

    tk.Label(
        identity_window,
        text=str(PUBLIC_KEY_PATH.resolve()),
        font=("Arial", 9),
        wraplength=500
    ).pack(pady=5)

    #display fingerprint
    tk.Label(
        identity_window,
        text="Your Public Key Fingerprint:",
        font=("Arial", 11, "bold")
    ).pack(pady=(15, 5))

    fingerprint_entry = tk.Entry(
        identity_window,
        width=65,
        justify="center"
    )
    fingerprint_entry.pack(padx=10)
    fingerprint_entry.insert(0, fingerprint)
    fingerprint_entry.config(state="readonly")

    def copy_fingerprint():
        identity_window.clipboard_clear()
        identity_window.clipboard_append(fingerprint)
        identity_window.update()

        messagebox.showinfo(
            "Copied",
            "Fingerprint copied to clipboard!"
        )

    tk.Button(
        identity_window,
        text="Copy Fingerprint",
        command=copy_fingerprint,
        width=20
    ).pack(pady=15)

#file encryption
def encrypt_selected_file():

    #get verified contacts
    try:
        verified_contacts = get_verified_contacts()

    except (ValueError, OSError) as error:
        messagebox.showerror(
            "Contact Error",
            str(error)
        )
        return

    #check whether any verified contacts exist
    if not verified_contacts:
        messagebox.showwarning(
            "No Verified Contacts",
            "You don't have any verified contacts yet.\n\n"
            "Please import and verify a contact before encrypting "
            "a file for them."
        )
        return

    #create reciever selection window
    recipient_window = tk.Toplevel(root)
    recipient_window.title("Select Recipient")
    recipient_window.geometry("400x350")
    recipient_window.resizable(False, False)

    tk.Label(
        recipient_window,
        text="SELECT RECIPIENT",
        font=("Arial", 16, "bold")
    ).pack(pady=(20, 5))

    tk.Label(
        recipient_window,
        text="Choose who will receive your encrypted file.",
        font=("Arial", 10)
    ).pack(pady=5)

    #display verified contacts
    recipient_list = tk.Listbox(
        recipient_window,
        width=40,
        height=10,
        font=("Arial", 11)
    )
    recipient_list.pack(padx=20, pady=15)

    for contact in verified_contacts:
        recipient_list.insert(
            tk.END,
            contact["name"]
        )

    def select_recipient():

        selection = recipient_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No Recipient Selected",
                "Please select a recipient.",
                parent=recipient_window
            )
            return

        selected_contact = verified_contacts[selection[0]]

        #close receiver selection window
        recipient_window.destroy()

        #ask user to select a file
        input_path = filedialog.askopenfilename(
            title="Select a file to encrypt"
        )

        if not input_path:
            return

        #choose where to save the encrypted file
        output_path = filedialog.asksaveasfilename(
            title="Save encrypted file",
            defaultextension=".pq",
            initialfile=Path(input_path).name + ".pq",
            filetypes=[
                ("PQ-Vault encrypted files", "*.pq")
            ]
        )

        if not output_path:
            return

        try:
            #load the selected receiver's public key
            recipient_public_key = get_contact_public_key(
                selected_contact["id"]
            )

            #encrypt the file for the selected reciver
            encrypt_file(
                input_path,
                output_path,
                recipient_public_key
            )

            messagebox.showinfo(
                "Encryption Successful",
                f"Your file was encrypted successfully!\n\n"
                f"Recipient: {selected_contact['name']}\n\n"
                f"Saved to:\n{output_path}"
            )

        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            messagebox.showerror(
                "Encryption Failed",
                str(error)
            )

    #select button
    tk.Button(
        recipient_window,
        text="Select Recipient",
        width=20,
        command=select_recipient
    ).pack(pady=5)

    #cancel button
    tk.Button(
        recipient_window,
        text="Cancel",
        width=20,
        command=recipient_window.destroy
    ).pack(pady=5)

#file decryption
def decrypt_selected_file():
    input_path = filedialog.askopenfilename(
        title="Select a PQ-Vault file",
        filetypes=[("PQ-Vault encrypted files", "*.pq")]
    )

    if not input_path:
        return

    default_name = Path(input_path).stem + "_decrypted.txt"

    output_path = filedialog.asksaveasfilename(
        title="Save decrypted file",
        initialfile=default_name,
        filetypes=[("All files", "*.*")]
    )

    if not output_path:
        return

    try:
        if not PRIVATE_KEY_PATH.exists():
            raise FileNotFoundError(
                "Your private key was not found. Generate keys first."
            )

        private_key = load_private_key(PRIVATE_KEY_PATH)

        decrypt_file(input_path, output_path, private_key)

        messagebox.showinfo(
            "Decryption successful",
            f"Your file was decrypted successfully!\n\n"
            f"Saved to:\n{output_path}"
        )

    except InvalidTag:
        messagebox.showerror(
            "Decryption failed",
            "Authentication failed. The file may have been modified "
            "or the wrong private key was used."
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Decryption failed", str(error))

#main window
root = tk.Tk()
root.title("PQ-Vault | Post-Quantum File Vault")
root.geometry("520x510")
root.resizable(False, False)

#app heading
heading = tk.Label(
    root,
    text="PQ-VAULT",
    font=("Arial", 24, "bold")
)
heading.pack(pady=(20, 5))

subtitle = tk.Label(
    root,
    text="Hybrid Post-Quantum File Encryption",
    font=("Arial", 11)
)
subtitle.pack(pady=5)

instructions = tk.Label(
    root,
    text="Manage your keys or select a file operation.",
    font=("Arial", 10)
)
instructions.pack(pady=10)

#key management section
key_heading = tk.Label(
    root,
    text="KEY MANAGEMENT",
    font=("Arial", 10, "bold")
)
key_heading.pack(pady=(5, 2))

generate_button = tk.Button(
    root,
    text="Generate Keys",
    font=("Arial", 11),
    width=25,
    command=generate_keys
)
generate_button.pack(pady=4)

regenerate_button = tk.Button(
    root,
    text="Regenerate Keys",
    font=("Arial", 11),
    width=25,
    command=regenerate_keys
)
regenerate_button.pack(pady=4)

#contact management section
contacts_button = tk.Button(
    root,
    text="Manage Contacts",
    font=("Arial", 11),
    width=25,
    command=manage_contacts
)
contacts_button.pack(pady=4)

#my identity section
tk.Button(
    root,
    text="My Identity",
    command=lambda: show_my_identity(root),
    width=30
).pack(pady=5)

#file operations section
file_heading = tk.Label(
    root,
    text="FILE OPERATIONS",
    font=("Arial", 10, "bold")
)
file_heading.pack(pady=(12, 2))

encrypt_button = tk.Button(
    root,
    text="Encrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=encrypt_selected_file
)
encrypt_button.pack(pady=5)

decrypt_button = tk.Button(
    root,
    text="Decrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=decrypt_selected_file
)
decrypt_button.pack(pady=5)

#exit button
exit_button = tk.Button(
    root,
    text="Exit",
    width=15,
    command=root.destroy
)
exit_button.pack(pady=12)

#start the application
root.mainloop()