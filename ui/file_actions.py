from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from contact_manager import get_contact_public_key, get_verified_contacts
from mlkem_utils import load_private_key
from ui.config import FONT_FAMILY, PRIVATE_KEY_PATH
from vault import decrypt_file, encrypt_file, get_original_filename

def get_unique_output_path(output_directory, filename):
    """
    Return an available output path.
    If the filename already exists, append a number.
    """

    output_path = Path(output_directory) / filename

    if not output_path.exists():
        return output_path

    counter = 1

    while True:
        new_filename = (
            f"{output_path.stem} ({counter}){output_path.suffix}"
        )

        new_path = output_path.with_name(new_filename)

        if not new_path.exists():
            return new_path

        counter += 1

def create_progress_window(title, total_files, root):
    """Create a window showing batch processing progress."""

    progress_window = tk.Toplevel(root)
    progress_window.title(title)
    progress_window.geometry("400x150")
    progress_window.resizable(False, False)
    progress_window.transient(root)

    status_label = tk.Label(
        progress_window,
        text="Preparing files...",
        font=(FONT_FAMILY, 10),
    )
    status_label.pack(pady=(20, 10))

    progress_bar = ttk.Progressbar(
        progress_window,
        orient="horizontal",
        mode="determinate",
        maximum=total_files,
        length=330,
    )
    progress_bar.pack(pady=5)

    count_label = tk.Label(
        progress_window,
        text=f"0 / {total_files} files processed",
        font=(FONT_FAMILY, 9),
    )
    count_label.pack(pady=5)

    progress_window.update_idletasks()
    progress_window.update()

    return progress_window, status_label, progress_bar, count_label

def encrypt_selected_file(root, input_paths=None):
    """
    Encrypt multiple files for one verified contact.

    If input_paths is provided, use those files directly.
    Otherwise, open the normal file-selection dialog.
    """

    try:
        verified_contacts = get_verified_contacts()
    except (ValueError, OSError) as error:
        messagebox.showerror(
            "Contact Error",
            str(error),
            parent=root,
        )
        return

    if not verified_contacts:
        messagebox.showwarning(
            "No Verified Contacts",
            "You don't have any verified contacts yet.\n\n"
            "Please import and verify a contact before encrypting "
            "files for them.",
            parent=root,
        )
        return

    receiver_window = tk.Toplevel(root)
    receiver_window.title("Select Receiver")
    receiver_window.geometry("400x400")
    receiver_window.resizable(False, False)
    receiver_window.transient(root)

    tk.Label(
        receiver_window,
        text="SELECT RECEIVER",
        font=(FONT_FAMILY, 16, "bold"),
    ).pack(pady=(20, 5))

    tk.Label(
        receiver_window,
        text="Choose who will receive your encrypted files.",
        font=(FONT_FAMILY, 10),
    ).pack(pady=5)

    receiver_list = tk.Listbox(
        receiver_window,
        width=40,
        height=10,
        font=(FONT_FAMILY, 11),
    )
    receiver_list.pack(padx=20, pady=15)

    for contact in verified_contacts:
        receiver_list.insert(tk.END, contact["name"])

    def select_receiver():
        selection = receiver_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No Receiver Selected",
                "Please select a receiver.",
                parent=receiver_window,
            )
            return

        selected_contact = verified_contacts[selection[0]]
        receiver_window.destroy()

        files_to_encrypt = input_paths

        if files_to_encrypt is None:
            files_to_encrypt = filedialog.askopenfilenames(
                title="Select files to encrypt",
                filetypes=[("All files", "*.*")],
                parent=root,
            )

        if not files_to_encrypt:
            return

        output_directory = filedialog.askdirectory(
            title="Choose where to save encrypted files",
            parent=root,
        )

        if not output_directory:
            return

        try:
            receiver_public_key = get_contact_public_key(
                selected_contact["id"]
            )
        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            messagebox.showerror(
                "Encryption Failed",
                str(error),
                parent=root,
            )
            return

        successful_files = []
        failed_files = []

        progress_window, status_label, progress_bar, count_label = (
            create_progress_window(
                "Encrypting Files",
                len(files_to_encrypt),
                root,
            )
        )

        for index, input_path in enumerate(files_to_encrypt, start=1):
            input_file = Path(input_path)

            status_label.config(
                text=f"Encrypting: {input_file.name}"
            )
            count_label.config(
                text=f"{index - 1} / {len(files_to_encrypt)} files processed"
            )
            progress_window.update_idletasks()

            output_path = get_unique_output_path(
                output_directory,
                input_file.stem + ".pq",
            )

            try:
                encrypt_file(
                    str(input_file),
                    str(output_path),
                    receiver_public_key,
                )
                successful_files.append(output_path.name)

            except (ValueError, OSError, UnsupportedAlgorithm) as error:
                failed_files.append(
                    f"{input_file.name}: {error}"
                )
                
            progress_bar["value"] = index
            count_label.config(
                text=f"{index} / {len(files_to_encrypt)} files processed"
            )
            progress_window.update_idletasks()

        status_label.config(text="Encryption completed!")
        progress_window.update_idletasks()
        progress_window.after(700, progress_window.destroy)
        progress_window.wait_window()

        show_batch_results(
            "Encryption Results",
            successful_files,
            failed_files,
            output_directory,
            root,
        )

    tk.Button(
        receiver_window,
        text="Select Receiver",
        width=20,
        command=select_receiver,
    ).pack(pady=5)

    tk.Button(
        receiver_window,
        text="Cancel",
        width=20,
        command=receiver_window.destroy,
    ).pack(pady=5)

def decrypt_selected_file(root, input_paths=None):
    """
    Decrypt multiple PQ-Vault files.

    If input_paths is provided, use those files directly.
    Otherwise, open the normal file-selection dialog.
    """

    files_to_decrypt = input_paths

    if files_to_decrypt is None:
        files_to_decrypt = filedialog.askopenfilenames(
            title="Select PQ-Vault files to decrypt",
            filetypes=[("PQ-Vault encrypted files", "*.pq")],
            parent=root,
        )

    if not files_to_decrypt:
        return

    if not PRIVATE_KEY_PATH.exists():
        messagebox.showerror(
            "Private Key Not Found",
            "Your private key was not found. Generate keys first.",
            parent=root,
        )
        return

    output_directory = filedialog.askdirectory(
        title="Choose where to save decrypted files",
        parent=root,
    )

    if not output_directory:
        return

    try:
        private_key = load_private_key(PRIVATE_KEY_PATH)
    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror(
            "Private Key Error",
            str(error),
            parent=root,
        )
        return

    successful_files = []
    failed_files = []

    progress_window, status_label, progress_bar, count_label = (
        create_progress_window(
            "Decrypting Files",
            len(files_to_decrypt),
            root,
        )
    )

    for index, input_path in enumerate(files_to_decrypt, start=1):
        input_file = Path(input_path)

        status_label.config(
            text=f"Decrypting: {input_file.name}"
        )
        count_label.config(
            text=f"{index - 1} / {len(files_to_decrypt)} files processed"
        )
        progress_window.update_idletasks()

        try:
            original_name = get_original_filename(str(input_file))
            safe_name = Path(original_name).name

            if safe_name != original_name or safe_name in ("", ".", ".."):
                raise ValueError("Invalid original filename.")

            output_path = get_unique_output_path(
                output_directory,
                safe_name,
            )

            decrypt_file(
                str(input_file),
                str(output_path),
                private_key,
            )

            successful_files.append(output_path.name)

        except InvalidTag:
            failed_files.append(
                f"{input_file.name}: Authentication failed. "
                "Wrong private key or modified file."
            )

        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            failed_files.append(
                f"{input_file.name}: {error}"
            )

        progress_bar["value"] = index
        count_label.config(
            text=f"{index} / {len(files_to_decrypt)} files processed"
        )
        progress_window.update_idletasks()

    status_label.config(text="Decryption completed!")
    progress_window.update_idletasks()
    progress_window.after(700, progress_window.destroy)
    progress_window.wait_window()

    show_batch_results(
        "Decryption Results",
        successful_files,
        failed_files,
        output_directory,
        root,
    )

def show_batch_results(
    title,
    successful_files,
    failed_files,
    output_directory,
    root=None,
):
    """Display a summary after batch processing."""

    result_message = (
        f"Successful: {len(successful_files)}\n"
        f"Failed: {len(failed_files)}"
    )

    if successful_files:
        result_message += (
            "\n\nSuccessfully processed files:\n"
            + "\n".join(
                f"- {filename}" for filename in successful_files
            )
        )

    if failed_files:
        result_message += (
            "\n\nFailed files:\n"
            + "\n".join(failed_files)
        )

    result_message += (
        f"\n\nOutput folder:\n{output_directory}"
    )

    if successful_files:
        messagebox.showinfo(
            title,
            result_message,
            parent=root,
        )
    else:
        messagebox.showwarning(
            title,
            result_message,
            parent=root,
        )