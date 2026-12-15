import sys
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from tkinterdnd2 import TkinterDnD, DND_FILES

from ui.config import APP_TITLE, FONT_FAMILY
from ui.contacts_window import manage_contacts
from ui.file_actions import decrypt_selected_file, encrypt_selected_file
from ui.identity_window import show_my_identity
from ui.key_actions import generate_keys, regenerate_keys

def run_app():
    root = TkinterDnD.Tk()
    root.title(APP_TITLE)
    root.geometry("520x510")
    root.resizable(False, False)

    #load the application icon
    if getattr(sys, "frozen", False):
        #running as a pyInstaller executable
        resource_directory = Path(sys._MEIPASS)
    else:
        #running from the project source
        resource_directory = Path(__file__).resolve().parent.parent

    icon_path = resource_directory / "assets" / "pq-vault.png"

    app_icon = tk.PhotoImage(file=str(icon_path))
    root.iconphoto(True, app_icon)

    def handle_drop(event):
        """Determine whether dropped files should be encrypted or decrypted."""

        #convert the dropped file list into individual paths
        dropped_paths = root.tk.splitlist(event.data)

        if not dropped_paths:
            return

        #validate every dropped item
        invalid_items = [
            path for path in dropped_paths
            if not Path(path).is_file()
        ]

        if invalid_items:
            messagebox.showwarning(
                "Invalid Items",
                "Please drop files only. Folders and invalid items "
                "are not supported.",
                parent=root,
            )
            return

        #check whether each file has the .pq extension
        pq_flags = [
            Path(path).suffix.lower() == ".pq"
            for path in dropped_paths
        ]

        #all files are .pq, it will decrypt
        if all(pq_flags):
            decrypt_selected_file(root, dropped_paths)

        #no files are .pq,it will encrypt
        elif not any(pq_flags):
            encrypt_selected_file(root, dropped_paths)

        #amixture of .pq and ordinary files, it will not do it 
        else:
            messagebox.showwarning(
                "Mixed File Types",
                "You dropped a mixture of encrypted and ordinary files.\n\n"
                "Please drop only .pq files for decryption, "
                "or ordinary files for encryption.",
                parent=root,
            )

    tk.Label(
        root,
        text="PQ-VAULT",
        font=(FONT_FAMILY, 24, "bold"),
    ).pack(pady=(20, 5))

    tk.Label(
        root,
        text="Hybrid Post-Quantum File Encryption",
        font=(FONT_FAMILY, 11),
    ).pack(pady=5)

    tk.Label(
        root,
        text="Manage your keys or select a file operation.",
        font=(FONT_FAMILY, 10),
    ).pack(pady=10)

    #key management section
    tk.Label(
        root,
        text="KEY MANAGEMENT",
        font=(FONT_FAMILY, 10, "bold"),
    ).pack(pady=(5, 2))

    tk.Button(
        root,
        text="Generate Keys",
        font=(FONT_FAMILY, 11),
        width=25,
        command=generate_keys,
    ).pack(pady=4)

    tk.Button(
        root,
        text="Regenerate Keys",
        font=(FONT_FAMILY, 11),
        width=25,
        command=regenerate_keys,
    ).pack(pady=4)

    #contact and identity section
    tk.Button(
        root,
        text="Manage Contacts",
        font=(FONT_FAMILY, 11),
        width=25,
        command=lambda: manage_contacts(root),
    ).pack(pady=4)

    tk.Button(
        root,
        text="My Identity",
        font=(FONT_FAMILY, 11),
        command=lambda: show_my_identity(root),
        width=25,
    ).pack(pady=4)

    #file operations section
    tk.Label(
        root,
        text="FILE OPERATIONS",
        font=(FONT_FAMILY, 10, "bold"),
    ).pack(pady=(12, 2))

    tk.Button(
        root,
        text="Encrypt File",
        font=(FONT_FAMILY, 12, "bold"),
        width=25,
        command=lambda: encrypt_selected_file(root),
    ).pack(pady=5)

    tk.Button(
        root,
        text="Decrypt File",
        font=(FONT_FAMILY, 12, "bold"),
        width=25,
        command=lambda: decrypt_selected_file(root),
    ).pack(pady=5)

    #exit button
    tk.Button(
        root,
        text="Exit",
        width=15,
        command=root.destroy,
    ).pack(pady=12)

    #enable drag and drop across the main application window
    root.drop_target_register(DND_FILES)
    root.dnd_bind("<<Drop>>", handle_drop)
    
    root.mainloop()