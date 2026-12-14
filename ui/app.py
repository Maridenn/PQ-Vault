import tkinter as tk

from ui.config import APP_TITLE, FONT_FAMILY
from ui.contacts_window import manage_contacts
from ui.file_actions import decrypt_selected_file, encrypt_selected_file
from ui.identity_window import show_my_identity
from ui.key_actions import generate_keys, regenerate_keys

def run_app():
    root = tk.Tk()
    root.title(APP_TITLE)
    root.geometry("520x510")
    root.resizable(False, False)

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
        command=decrypt_selected_file,
    ).pack(pady=5)

    #exit button
    tk.Button(
        root,
        text="Exit",
        width=15,
        command=root.destroy,
    ).pack(pady=12)

    root.mainloop()