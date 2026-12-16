import tkinter as tk
from tkinter import messagebox, filedialog
import shutil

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
    identity_window.geometry("550x350")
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

    def export_public_key():
        destination = filedialog.asksaveasfilename(
            parent=identity_window,
            title="Export Public Key",
            initialfile="public_key.pem",
            defaultextension=".pem",
            filetypes=[
                ("PEM files", "*.pem"),
                ("All files", "*.*"),
            ],
        )

        #user cancelled the dialog
        if not destination:
            return

        try:
            shutil.copy2(PUBLIC_KEY_PATH, destination)

            messagebox.showinfo(
                "Export Successful",
                "Your public key has been exported successfully.\n\n"
                f"Saved to:\n{destination}",
                parent=identity_window,
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export your public key:\n{error}",
                parent=identity_window,
            )

    tk.Button(
        identity_window,
        text="Export Public Key",
        command=export_public_key,
        width=20,
    ).pack(pady=8)

    tk.Label(
        identity_window,
        text="Your Public Key Fingerprint:",
        font=(FONT_FAMILY, 11, "bold"),
    ).pack(pady=(10, 5))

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

        messagebox.showinfo(
            "Copied",
            "Fingerprint copied to clipboard!",
            parent=identity_window,
        )

    tk.Button(
        identity_window,
        text="Copy Fingerprint",
        command=copy_fingerprint,
        width=20,
    ).pack(pady=15)