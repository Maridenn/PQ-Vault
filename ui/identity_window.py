import tkinter as tk
from tkinter import messagebox

from contact_manager import calculate_fingerprint
from mlkem_utils import load_public_key
from ui.config import FONT_FAMILY, PUBLIC_KEY_PATH

def show_my_identity(root):
    if not PUBLIC_KEY_PATH.exists():
        messagebox.showwarning(
            "Keys Not Found", "Please generate your keys first."
        )
        return

    try:
        public_key = load_public_key(PUBLIC_KEY_PATH)
        fingerprint = calculate_fingerprint(public_key)

    except Exception as error:
        messagebox.showerror(
            "Error", f"Could not load your public key:\n{error}"
        )
        return

    identity_window = tk.Toplevel(root)
    identity_window.title("My Identity")
    identity_window.geometry("550x300")
    identity_window.resizable(False, False)

    tk.Label(
        identity_window,
        text="My Identity",
        font=(FONT_FAMILY, 18, "bold"),
    ).pack(pady=15)

    tk.Label(
        identity_window,
        text="Your Public Key Location:",
        font=(FONT_FAMILY, 11, "bold"),
    ).pack()

    tk.Label(
        identity_window,
        text=str(PUBLIC_KEY_PATH.resolve()),
        font=(FONT_FAMILY, 9),
        wraplength=500,
    ).pack(pady=5)

    tk.Label(
        identity_window,
        text="Your Public Key Fingerprint:",
        font=(FONT_FAMILY, 11, "bold"),
    ).pack(pady=(15, 5))

    fingerprint_entry = tk.Entry(
        identity_window, width=65, justify="center"
    )
    fingerprint_entry.pack(padx=10)
    fingerprint_entry.insert(0, fingerprint)
    fingerprint_entry.config(state="readonly")

    def copy_fingerprint():
        identity_window.clipboard_clear()
        identity_window.clipboard_append(fingerprint)
        identity_window.update()

        messagebox.showinfo("Copied", "Fingerprint copied to clipboard!")

    tk.Button(
        identity_window,
        text="Copy Fingerprint",
        command=copy_fingerprint,
        width=20,
    ).pack(pady=15)