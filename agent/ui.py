import argparse
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

from library_service import LibraryError, LibraryService

DEFAULT_DATA_DIR = Path(__file__).resolve().parent / "data"


class LibraryApp(ctk.CTk):
    def __init__(self, data_dir):
        super().__init__()
        self.data_dir = Path(data_dir).expanduser()
        self.service = None

        self.title("Bibliothèque")
        self.geometry("1000x700")
        self.minsize(800, 500)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_ui()
        self._load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Livres",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.count_label = ctk.CTkLabel(header, text="")
        self.count_label.grid(row=0, column=1, padx=12, pady=8, sticky="e")

        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=1, column=0, padx=16, pady=(0, 8), sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style(self)
        style.configure("Treeview", rowheight=28)

        columns = ("title", "author", "isbn", "status")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("title", text="Titre")
        self.tree.heading("author", text="Auteur")
        self.tree.heading("isbn", text="ISBN")
        self.tree.heading("status", text="Statut")
        self.tree.column("title", width=320, minwidth=160, anchor="w")
        self.tree.column("author", width=220, minwidth=120, anchor="w")
        self.tree.column("isbn", width=170, minwidth=120, anchor="w")
        self.tree.column("status", width=220, minwidth=140, anchor="w")
        self.tree.bind("<<TreeviewSelect>>", self._on_selection_changed)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        scrollbar.grid(row=0, column=1, padx=(0, 8), pady=8, sticky="ns")

        actions = ctk.CTkFrame(self)
        actions.grid(row=2, column=0, padx=16, pady=(0, 8), sticky="ew")
        actions.grid_columnconfigure(0, weight=1)

        self.action_hint = ctk.CTkLabel(
            actions, text="Sélectionnez un livre dans la liste.", anchor="w"
        )
        self.action_hint.grid(row=0, column=0, padx=12, pady=8, sticky="ew")

        self.borrow_button = ctk.CTkButton(
            actions, text="Emprunter", width=130, command=self._borrow_selected
        )
        self.borrow_button.grid(row=0, column=1, padx=(4, 4), pady=8)

        self.delete_button = ctk.CTkButton(
            actions,
            text="Supprimer",
            width=130,
            fg_color="#b03a2e",
            hover_color="#922b21",
            command=self._delete_selected,
        )
        self.delete_button.grid(row=0, column=2, padx=(4, 12), pady=8)

        self.status_label = ctk.CTkLabel(self, text="", anchor="w")
        self.status_label.grid(row=3, column=0, padx=20, pady=(0, 12), sticky="ew")

        self._on_selection_changed()

    def _load_data(self):
        try:
            self.service = LibraryService(self.data_dir)
        except LibraryError as exc:
            self.count_label.configure(text="")
            self._set_status(f"Erreur : {exc}", error=True)
            return

        self._display_books()

    def _display_books(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        books = self.service.books()
        for book in books:
            if book.available:
                status = "Disponible"
            else:
                status = f"Emprunté par {book.borrower_id}"
            self.tree.insert(
                "",
                "end",
                iid=book.isbn,
                values=(book.title, book.author, book.isbn, status),
            )

        count = len(books)
        self.count_label.configure(text=f"{count} livre" + ("s" if count != 1 else ""))
        if books:
            self._set_status(f"Données chargées depuis {self.data_dir}")
        else:
            self._set_status("Aucun livre dans la bibliothèque.")
        self._on_selection_changed()

    def _on_selection_changed(self, event=None):
        isbn = self._selected_isbn()
        if isbn is None:
            self.action_hint.configure(text="Sélectionnez un livre dans la liste.")
            self.borrow_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            return

        values = self.tree.item(isbn, "values")
        self.action_hint.configure(text=f"Sélection : {values[0]}")
        self.borrow_button.configure(state="normal")
        self.delete_button.configure(state="normal")

    def _selected_isbn(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return selection[0]

    def _selected_book(self):
        isbn = self._selected_isbn()
        if isbn is None:
            self._set_status("Sélectionnez d'abord un livre.", error=True)
            return None
        if self.service is None:
            self._set_status("Les données ne sont pas chargées.", error=True)
            return None

        book = self.service.find_book(isbn)
        if book is None:
            self._set_status("Livre introuvable.", error=True)
            return None
        return book

    def _set_status(self, message, error=False):
        self.status_label.configure(
            text=message,
            text_color="#d9534f" if error else ("gray10", "gray90"),
        )

    def _borrow_selected(self):
        book = self._selected_book()
        if book is None:
            return
        if not book.available:
            self._set_status(f"« {book.title} » est déjà emprunté.", error=True)
            return

        dialog = ctk.CTkInputDialog(
            text=f"ID de l'utilisateur pour « {book.title} » :",
            title="Emprunter un livre",
        )
        user_id = dialog.get_input()
        if user_id is None:
            return
        user_id = user_id.strip()
        if not user_id:
            self._set_status("L'ID utilisateur est obligatoire.", error=True)
            return

        try:
            self.service.checkout(book.isbn, user_id)
        except LibraryError as exc:
            self._set_status(f"Erreur : {exc}", error=True)
            return

        self._display_books()
        self._set_status(f"« {book.title} » emprunté par {user_id}.")

    def _delete_selected(self):
        book = self._selected_book()
        if book is None:
            return
        if not book.available:
            self._set_status("Impossible de supprimer un livre emprunté.", error=True)
            return
        if not messagebox.askyesno(
            "Supprimer un livre",
            f"Supprimer « {book.title} » ({book.isbn}) ?",
            parent=self,
        ):
            return

        try:
            self.service.remove_book(book.isbn)
        except LibraryError as exc:
            self._set_status(f"Erreur : {exc}", error=True)
            return

        self._display_books()
        self._set_status(f"« {book.title} » supprimé.")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Interface de gestion de bibliothèque personnelle"
    )
    parser.add_argument(
        "-d",
        "--data-dir",
        default=str(DEFAULT_DATA_DIR),
        help="Répertoire contenant books.txt et users.txt",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    app = LibraryApp(args.data_dir)
    app.mainloop()


if __name__ == "__main__":
    main()
