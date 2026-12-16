import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinterdnd2 import DND_FILES
from pathlib import Path

from contact_manager import (
    delete_contact,
    get_contacts,
    import_contact,
    verify_contact,
)
from ui.config import FONT_FAMILY

def manage_contacts(root):
    contact_window = tk.Toplevel(root)
    contact_window.title("PQ-Vault | Manage Contacts")
    contact_window.geometry("650x480")
    contact_window.resizable(False, False)

    tk.Label(
        contact_window,
        text="MANAGE CONTACTS",
        font=(FONT_FAMILY, 18, "bold"),
    ).pack(pady=(15, 5))

    tk.Label(
        contact_window,
        text="Import and manage recipient public keys.",
        font=(FONT_FAMILY, 10),
    ).pack(pady=5)
    
    tk.Label(
    contact_window,
    text="Or drag and drop a public key file anywhere in this window.",
    font=(FONT_FAMILY, 9, "italic"),
    fg="gray",
    ).pack(pady=5)

    details_frame = tk.Frame(contact_window)
    details_frame.pack(pady=10)

    contact_list = tk.Listbox(
        details_frame,
        width=75,
        height=10,
        font=(FONT_FAMILY, 10),
    )
    contact_list.pack(pady=10)

    details_label = tk.Label(
        details_frame,
        text="Select a contact to view its fingerprint.",
        font=(FONT_FAMILY, 9),
        wraplength=600,
        justify="left",
        anchor="w",
    )
    details_label.pack(padx=15, pady=5, fill="x", anchor="w")

    displayed_contacts = []

    def refresh_contacts():
        nonlocal displayed_contacts

        contact_list.delete(0, tk.END)
        displayed_contacts = get_contacts()

        for contact in displayed_contacts:
            status = "VERIFIED" if contact["verified"] else "UNVERIFIED"
            contact_list.insert(tk.END, f'{contact["name"]}  |  {status}')

        details_label.config(text="Select a contact to view its fingerprint.")

    def get_selected_contact():
        selection = contact_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No contact selected",
                "Please select a contact first.",
                parent=contact_window,
            )
            return None

        return displayed_contacts[selection[0]]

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

    def import_new_contact():
        name = simpledialog.askstring(
            "Import Contact",
            "Enter the recipient's name:",
            parent=contact_window,
        )
        if name is None:
            return

        public_key_path = filedialog.askopenfilename(
            title="Select recipient public key",
            filetypes=[("PEM public keys", "*.pem"), ("All files", "*.*")],
            parent=contact_window,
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
                parent=contact_window,
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Import failed", str(error), parent=contact_window
            )
            
    def handle_contact_drop(event):
        dropped_paths = contact_window.tk.splitlist(event.data)

        if len(dropped_paths) != 1:
            messagebox.showwarning(
                "Invalid Drop",
                "Please drop one public key file at a time.",
                parent=contact_window,
            )
            return

        public_key_path = dropped_paths[0]

        if Path(public_key_path).suffix.lower() != ".pem":
            messagebox.showwarning(
                "Invalid File",
                "Please drop a PEM public key file.",
                parent=contact_window,
            )
            return
        
        if not Path(public_key_path).is_file():
            messagebox.showwarning(
                "Invalid File",
                "Please drop a valid public key file.",
                parent=contact_window,
            )
            return

        name = simpledialog.askstring(
            "Import Contact",
            "Enter the recipient's name:",
            parent=contact_window,
        )

        if name is None:
            return

        try:
            contact = import_contact(name, public_key_path)
            refresh_contacts()

            messagebox.showinfo(
                "Contact Imported",
                f'Contact "{contact["name"]}" was imported.\n\n'
                "Remember to compare the fingerprint through "
                "a trusted channel before verifying this contact.",
                parent=contact_window,
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Import Failed",
                str(error),
                parent=contact_window,
            )

    def verify_selected_contact():
        contact = get_selected_contact()
        if contact is None:
            return

        if contact["verified"]:
            messagebox.showinfo(
                "Already verified",
                "This contact is already marked as verified.",
                parent=contact_window,
            )
            return

        confirmed_fingerprint = simpledialog.askstring(
            "Verify Fingerprint",
            "Enter the fingerprint obtained from the receiver"
            "through a trusted channel, then enter the confirmed",
            parent=contact_window,
        )
        if confirmed_fingerprint is None:
            return

        try:
            verify_contact(contact["id"], confirmed_fingerprint)
            refresh_contacts()

            messagebox.showinfo(
                "Contact verified",
                f'{contact["name"]} is now marked as verified.',
                parent=contact_window,
            )

        except ValueError as error:
            messagebox.showerror(
                "Verification failed", str(error), parent=contact_window
            )

    def delete_selected_contact():
        contact = get_selected_contact()
        if contact is None:
            return

        confirmed = messagebox.askyesno(
            "Delete Contact",
            f'Are you sure you want to delete "{contact["name"]}"?\n\n'
            "Its saved public key will also be deleted.",
            parent=contact_window,
        )
        if not confirmed:
            return

        try:
            delete_contact(contact["id"])
            refresh_contacts()

            messagebox.showinfo(
                "Contact deleted",
                "The contact was deleted successfully.",
                parent=contact_window,
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Deletion failed", str(error), parent=contact_window
            )

    contact_list.bind("<<ListboxSelect>>", show_contact_details)

    button_frame = tk.Frame(contact_window)
    button_frame.pack(pady=10)

    tk.Button(
        button_frame,
        text="Import Contact",
        width=16,
        command=import_new_contact,
    ).grid(row=0, column=0, padx=5, pady=5)

    tk.Button(
        button_frame,
        text="Verify Contact",
        width=16,
        command=verify_selected_contact,
    ).grid(row=0, column=1, padx=5, pady=5)

    tk.Button(
        button_frame,
        text="Delete Contact",
        width=16,
        command=delete_selected_contact,
    ).grid(row=0, column=2, padx=5, pady=5)

    tk.Button(
        contact_window,
        text="Close",
        width=15,
        command=contact_window.destroy,
    ).pack(pady=5)

    contact_window.drop_target_register(DND_FILES)
    contact_window.dnd_bind(
        "<<Drop>>",
        handle_contact_drop,
    )
    
    refresh_contacts()