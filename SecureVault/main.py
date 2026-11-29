# SecureVault desktop GUI. Run python main.py.

import os
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from database import SecureVaultStore, VaultError
from generator import generate_password

APP_DIR = Path.home() / ".securevault_demo"
DB_PATH = APP_DIR / "securevault.db"


class SecureVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SecureVault | Educational Password Manager")
        self.geometry("790x540")
        self.minsize(690, 490)
        self.configure(bg="#101827")
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("SV.TFrame", background="#101827")
        self.style.configure("SV.TLabel", background="#101827", foreground="#e8efff", font=("Segoe UI", 11))
        self.style.configure("SV.TButton", font=("Segoe UI", 10), padding=(12, 8))
        self.style.configure("SV.Treeview", font=("Segoe UI", 10), rowheight=33, background="#192438", foreground="#e8efff", fieldbackground="#192438")
        self.style.configure("SV.Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.style.map("SV.Treeview", background=[("selected", "#315a87")])
        self.store = SecureVaultStore(DB_PATH)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_login()

    def clear_screen(self):
        for child in self.winfo_children():
            child.destroy()

    def frame(self, padding=28):
        container = ttk.Frame(self, style="SV.TFrame", padding=padding)
        container.pack(fill="both", expand=True)
        return container

    def text(self, parent, value, size=11, bold=False):
        label = tk.Label(parent, text=value, bg="#101827", fg="#e8efff", font=("Segoe UI", size, "bold" if bold else "normal"))
        return label

    def show_login(self):
        self.clear_screen()
        frame = self.frame(45)
        self.text(frame, "SECUREVAULT", 27, True).pack(anchor="w", pady=(25, 5))
        self.text(frame, "Encrypted password storage · Classroom demo", 12).pack(anchor="w", pady=(0, 30))
        creating = not self.store.exists
        self.text(frame, "Create a master password" if creating else "Enter your master password", 14, True).pack(anchor="w", pady=7)
        pw = ttk.Entry(frame, width=43, show="•", font=("Segoe UI", 12))
        pw.pack(anchor="w", ipady=7)
        pw.focus_set()
        confirmation = None
        if creating:
            self.text(frame, "Confirm master password", 11).pack(anchor="w", pady=(18, 6))
            confirmation = ttk.Entry(frame, width=43, show="•", font=("Segoe UI", 12))
            confirmation.pack(anchor="w", ipady=7)
            self.text(frame, "Use at least 12 characters. No password recovery is available.").pack(anchor="w", pady=12)

        def submit(_event=None):
            master = pw.get()
            try:
                if creating:
                    if confirmation.get() != master:
                        raise ValueError("Master passwords do not match.")
                    self.store.create(master)
                else:
                    self.store.unlock(master)
            except (ValueError, VaultError) as exc:
                messagebox.showerror("SecureVault", str(exc), parent=self)
                pw.delete(0, "end")
                if confirmation is not None:
                    confirmation.delete(0, "end")
                return
            self.show_dashboard()

        ttk.Button(frame, text="Create vault" if creating else "Unlock vault", command=submit, style="SV.TButton").pack(anchor="w", pady=(25, 10))
        pw.bind("<Return>", submit)
        if confirmation is not None:
            confirmation.bind("<Return>", submit)
        self.text(frame, "Only use fictional test credentials. Not a production password manager.").pack(anchor="w", side="bottom")

    def show_dashboard(self):
        self.clear_screen()
        frame = self.frame(22)
        toolbar = ttk.Frame(frame, style="SV.TFrame")
        toolbar.pack(fill="x", pady=(0, 15))
        self.text(toolbar, "Stored credentials", 22, True).pack(side="left")
        ttk.Button(toolbar, text="Lock", command=self.lock, style="SV.TButton").pack(side="right")

        tools = ttk.Frame(frame, style="SV.TFrame")
        tools.pack(fill="x", pady=(0, 12))
        ttk.Button(tools, text="+ Add credential", command=self.add_dialog, style="SV.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(tools, text="View / Edit", command=self.edit_selected, style="SV.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(tools, text="Delete", command=self.delete_selected, style="SV.TButton").pack(side="left")

        self.tree = ttk.Treeview(frame, columns=("service", "username"), show="headings", selectmode="browse", style="SV.Treeview")
        self.tree.heading("service", text="Service / Website")
        self.tree.heading("username", text="Username")
        self.tree.column("service", width=280)
        self.tree.column("username", width=290)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _event: self.edit_selected())
        self.text(frame, "Passwords stay hidden in the list. Double-click to view or edit a record.").pack(anchor="w", pady=13)
        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for service in self.store.list_services():
            record = self.store.get_credential(service)
            self.tree.insert("", "end", iid=service, values=(service, record["username"]))

    def selected_service(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Choose a credential", "Select a service first.", parent=self)
            return None
        return selection[0]

    def add_dialog(self):
        self.credential_dialog()

    def edit_selected(self):
        service = self.selected_service()
        if service is not None:
            self.credential_dialog(service)

    def credential_dialog(self, service=None):
        editing = service is not None
        current = self.store.get_credential(service) if editing else None
        dialog = tk.Toplevel(self)
        dialog.title("Edit credential" if editing else "Add credential")
        dialog.geometry("500x370")
        dialog.resizable(False, False)
        dialog.configure(bg="#101827")
        dialog.transient(self)
        dialog.grab_set()
        panel = ttk.Frame(dialog, style="SV.TFrame", padding=25)
        panel.pack(fill="both", expand=True)
        fields = {}
        for label, name in (("Service / Website", "service"), ("Username", "username"), ("Password", "password")):
            tk.Label(panel, text=label, bg="#101827", fg="#e8efff", font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 3))
            field = ttk.Entry(panel, width=49, show="•" if name == "password" else "")
            field.pack(anchor="w", pady=(0, 10), ipady=4)
            fields[name] = field
        if editing:
            fields["service"].insert(0, service)
            fields["service"].configure(state="disabled")
            fields["username"].insert(0, current["username"])
            fields["password"].insert(0, current["password"])

        buttons = ttk.Frame(panel, style="SV.TFrame")
        buttons.pack(fill="x", pady=(8, 0))
        visible = tk.BooleanVar(value=False)

        def toggle():
            fields["password"].configure(show="" if visible.get() else "•")

        ttk.Checkbutton(buttons, text="Show password", variable=visible, command=toggle).pack(side="left")

        def generate():
            fields["password"].delete(0, "end")
            fields["password"].insert(0, generate_password(20))

        ttk.Button(buttons, text="Generate", command=generate, style="SV.TButton").pack(side="right")

        def save():
            try:
                if editing:
                    self.store.update_credential(service, fields["username"].get(), fields["password"].get())
                else:
                    self.store.add_credential(fields["service"].get().strip(), fields["username"].get(), fields["password"].get())
            except (ValueError, KeyError, VaultError) as exc:
                messagebox.showerror("Cannot save", str(exc), parent=dialog)
                return
            self.refresh()
            dialog.destroy()

        ttk.Button(panel, text="Save changes" if editing else "Save credential", command=save, style="SV.TButton").pack(anchor="e", pady=16)
        fields["username" if editing else "service"].focus_set()

    def delete_selected(self):
        service = self.selected_service()
        if service and messagebox.askyesno("Delete credential", f"Delete '{service}'? This cannot be undone.", parent=self):
            self.store.delete_credential(service)
            self.refresh()

    def lock(self):
        self.store.lock()
        self.show_login()

    def on_close(self):
        self.store.close()
        self.destroy()


def main():
    app = SecureVaultApp()
    app.mainloop()


if __name__ == "__main__":
    main()
