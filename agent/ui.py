import argparse
import unicodedata
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

from library_service import LibraryError, LibraryService

DEFAULT_DATA_DIR = Path(__file__).resolve().parent / "data"

def _normalize_text(value):
    // Normaliser le texte pour la recherche insensible à la casse et aux accents
    value = unicodedata.normalize("NFKD", str(value).casefold())
    return "".join(char for char in value if not unicodedata.combining(char))


class LibraryApp(ctk.CTk):
    def __init__(self, data_dir):
        super().__init__()
        self.data_dir = Path(data_dir).expanduser()
        self.service = None

        self.title("Bibliothèque")
        self.geometry("1000x700")
        self.minsize(800, 500)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_ui()
        self._load_data()

    def _build_ui(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="nsew")

        self._build_books_tab(self.tabview.add("Livres"))
        self._build_users_tab(self.tabview.add("Utilisateurs"))

        self.status_label = ctk.CTkLabel(self, text="", anchor="w")
        self.status_label.grid(row=1, column=0, padx=20, pady=(0, 12), sticky="ew")

        self._on_selection_changed()

    def _build_books_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(tab)
        header.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Liste des livres",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.count_label = ctk.CTkLabel(header, text="")
        self.count_label.grid(row=0, column=1, padx=12, pady=8, sticky="e")

        self.add_book_button = ctk.CTkButton(
            header,
            text="Ajouter un livre",
            width=150,
            command=self._open_add_book_form,
        )
        self.add_book_button.grid(row=0, column=2, padx=(4, 12), pady=8)

        search_frame = ctk.CTkFrame(tab)
        search_frame.grid(row=1, column=0, padx=8, pady=(0, 4), sticky="ew")
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_frame, placeholder_text="Rechercher par titre ou auteur…"
        )
        self.search_entry.grid(row=0, column=0, padx=(12, 8), pady=8, sticky="ew")
        self.search_entry.bind("<Return>", lambda event: self._apply_search())

        self.search_button = ctk.CTkButton(
            search_frame, text="Rechercher", width=110, command=self._apply_search
        )
        self.search_button.grid(row=0, column=1, padx=(0, 4), pady=8)

        self.clear_search_button = ctk.CTkButton(
            search_frame,
            text="Effacer",
            width=90,
            fg_color="gray40",
            hover_color="gray30",
            command=self._clear_search,
        )
        self.clear_search_button.grid(row=0, column=2, padx=(0, 12), pady=8)

        table_frame = ctk.CTkFrame(tab)
        table_frame.grid(row=2, column=0, padx=8, pady=(0, 4), sticky="nsew")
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

        actions = ctk.CTkFrame(tab)
        actions.grid(row=3, column=0, padx=8, pady=(0, 8), sticky="ew")
        actions.grid_columnconfigure(0, weight=1)

        self.action_hint = ctk.CTkLabel(
            actions, text="Sélectionnez un livre dans la liste.", anchor="w"
        )
        self.action_hint.grid(row=0, column=0, padx=12, pady=8, sticky="ew")

        self.borrow_button = ctk.CTkButton(
            actions, text="Emprunter", width=130, command=self._borrow_selected
        )
        self.borrow_button.grid(row=0, column=1, padx=(4, 4), pady=8)

        self.return_button = ctk.CTkButton(
            actions, text="Retourner", width=130, command=self._return_selected
        )
        self.return_button.grid(row=0, column=2, padx=(4, 4), pady=8)

        self.delete_button = ctk.CTkButton(
            actions,
            text="Supprimer",
            width=130,
            fg_color="#b03a2e",
            hover_color="#922b21",
            command=self._delete_selected,
        )
        self.delete_button.grid(row=0, column=3, padx=(4, 12), pady=8)

    def _build_users_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(tab)
        header.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Liste des utilisateurs",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.users_count_label = ctk.CTkLabel(header, text="")
        self.users_count_label.grid(row=0, column=1, padx=12, pady=8, sticky="e")

        self.add_user_button = ctk.CTkButton(
            header,
            text="Ajouter un utilisateur",
            width=170,
            command=self._open_add_user_form,
        )
        self.add_user_button.grid(row=0, column=2, padx=(4, 12), pady=8)

        table_frame = ctk.CTkFrame(tab)
        table_frame.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        columns = ("name", "user_id")
        self.users_tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.users_tree.heading("name", text="Nom")
        self.users_tree.heading("user_id", text="Identifiant")
        self.users_tree.column("name", width=360, minwidth=180, anchor="w")
        self.users_tree.column("user_id", width=220, minwidth=140, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.users_tree.yview
        )
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        self.users_tree.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        scrollbar.grid(row=0, column=1, padx=(0, 8), pady=8, sticky="ns")

    def _load_data(self):
        try:
            self.service = LibraryService(self.data_dir)
        except LibraryError as exc:
            self.count_label.configure(text="")
            self.users_count_label.configure(text="")
            self._set_status(f"Erreur : {exc}", error=True)
            return

        self._refresh_displays()

    def _refresh_displays(self):
        if self.search_entry.get().strip():
            self._apply_search()
        else:
            self._display_books()
        self._display_users()

    def _apply_search(self):
        if self.service is None:
            self._set_status("Les données ne sont pas chargées.", error=True)
            return

        query = self.search_entry.get().strip()
        if not query:
            self._display_books()
            return

        normalized = _normalize_text(query)
        books = [
            book
            for book in self.service.books()
            if normalized in _normalize_text(book.title)
            or normalized in _normalize_text(book.author)
        ]
        self._display_books(books)

        if books:
            self._set_status(f"{len(books)} résultat(s) pour « {query} ».")
        else:
            self._set_status(f"Aucun livre ne correspond à « {query} ».")

    def _clear_search(self):
        self.search_entry.delete(0, "end")
        self._display_books()
        self.search_entry.focus_set()

    def _display_books(self, books=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if books is None:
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

    def _display_users(self):
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)

        users = self.service.users()
        for user in users:
            self.users_tree.insert(
                "",
                "end",
                iid=user.user_id,
                values=(user.name, user.user_id),
            )

        count = len(users)
        self.users_count_label.configure(
            text=f"{count} utilisateur" + ("s" if count != 1 else "")
        )

    def _on_selection_changed(self, event=None):
        isbn = self._selected_isbn()
        if isbn is None:
            self.action_hint.configure(text="Sélectionnez un livre dans la liste.")
            self.borrow_button.configure(state="disabled")
            self.return_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            return

        values = self.tree.item(isbn, "values")
        self.action_hint.configure(text=f"Sélection : {values[0]}")
        self.borrow_button.configure(state="normal")
        self.return_button.configure(state="normal")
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

    def _open_add_book_form(self):
        if self.service is None:
            self._set_status("Les données ne sont pas chargées.", error=True)
            return

        form = ctk.CTkToplevel(self)
        form.title("Ajouter un livre")
        form.resizable(False, False)
        form.transient(self)
        form.grab_set()

        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            form,
            text="Ajouter un livre",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 12), sticky="w")

        ctk.CTkLabel(form, text="Titre").grid(
            row=1, column=0, padx=(20, 8), pady=6, sticky="w"
        )
        form.title_entry = ctk.CTkEntry(form, placeholder_text="Titre du livre")
        form.title_entry.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        ctk.CTkLabel(form, text="Auteur").grid(
            row=2, column=0, padx=(20, 8), pady=6, sticky="w"
        )
        form.author_entry = ctk.CTkEntry(form, placeholder_text="Auteur")
        form.author_entry.grid(row=2, column=1, padx=(0, 20), pady=6, sticky="ew")

        ctk.CTkLabel(form, text="ISBN").grid(
            row=3, column=0, padx=(20, 8), pady=6, sticky="w"
        )
        form.isbn_entry = ctk.CTkEntry(form, placeholder_text="ISBN")
        form.isbn_entry.grid(row=3, column=1, padx=(0, 20), pady=6, sticky="ew")

        form.error_label = ctk.CTkLabel(
            form, text="", text_color="#d9534f", anchor="w"
        )
        form.error_label.grid(
            row=4, column=0, columnspan=2, padx=20, pady=(8, 4), sticky="ew"
        )

        buttons = ctk.CTkFrame(form, fg_color="transparent")
        buttons.grid(
            row=5, column=0, columnspan=2, padx=20, pady=(4, 20), sticky="e"
        )

        def close():
            form.grab_release()
            form.destroy()

        def submit():
            try:
                self.service.add_book(
                    form.title_entry.get(),
                    form.author_entry.get(),
                    form.isbn_entry.get(),
                )
            except LibraryError as exc:
                form.error_label.configure(text=str(exc))
                return

            title = form.title_entry.get().strip()
            close()
            self._refresh_displays()
            self._set_status(f"« {title} » ajouté.")

        ctk.CTkButton(
            buttons,
            text="Annuler",
            width=100,
            fg_color="gray40",
            hover_color="gray30",
            command=close,
        ).grid(row=0, column=0, padx=(0, 8))

        form.add_button = ctk.CTkButton(
            buttons, text="Ajouter", width=100, command=submit
        )
        form.add_button.grid(row=0, column=1)

        form.protocol("WM_DELETE_WINDOW", close)
        form.bind("<Escape>", lambda event: close())
        form.bind("<Return>", lambda event: submit())

        form.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - form.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - form.winfo_height()) // 2
        form.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        form.after(50, form.title_entry.focus_set)

    def _open_add_user_form(self):
        if self.service is None:
            self._set_status("Les données ne sont pas chargées.", error=True)
            return

        form = ctk.CTkToplevel(self)
        form.title("Ajouter un utilisateur")
        form.resizable(False, False)
        form.transient(self)
        form.grab_set()

        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            form,
            text="Ajouter un utilisateur",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 12), sticky="w")

        ctk.CTkLabel(form, text="Nom").grid(
            row=1, column=0, padx=(20, 8), pady=6, sticky="w"
        )
        form.name_entry = ctk.CTkEntry(form, placeholder_text="Nom de l'utilisateur")
        form.name_entry.grid(row=1, column=1, padx=(0, 20), pady=6, sticky="ew")

        ctk.CTkLabel(form, text="Identifiant").grid(
            row=2, column=0, padx=(20, 8), pady=6, sticky="w"
        )
        form.user_id_entry = ctk.CTkEntry(form, placeholder_text="Identifiant")
        form.user_id_entry.grid(row=2, column=1, padx=(0, 20), pady=6, sticky="ew")

        form.error_label = ctk.CTkLabel(
            form, text="", text_color="#d9534f", anchor="w"
        )
        form.error_label.grid(
            row=3, column=0, columnspan=2, padx=20, pady=(8, 4), sticky="ew"
        )

        buttons = ctk.CTkFrame(form, fg_color="transparent")
        buttons.grid(
            row=4, column=0, columnspan=2, padx=20, pady=(4, 20), sticky="e"
        )

        def close():
            form.grab_release()
            form.destroy()

        def submit():
            try:
                self.service.add_user(
                    form.name_entry.get(),
                    form.user_id_entry.get(),
                )
            except LibraryError as exc:
                form.error_label.configure(text=str(exc))
                return

            name = form.name_entry.get().strip()
            close()
            self._refresh_displays()
            self._set_status(f"« {name} » ajouté.")

        ctk.CTkButton(
            buttons,
            text="Annuler",
            width=100,
            fg_color="gray40",
            hover_color="gray30",
            command=close,
        ).grid(row=0, column=0, padx=(0, 8))

        form.add_button = ctk.CTkButton(
            buttons, text="Ajouter", width=100, command=submit
        )
        form.add_button.grid(row=0, column=1)

        form.protocol("WM_DELETE_WINDOW", close)
        form.bind("<Escape>", lambda event: close())
        form.bind("<Return>", lambda event: submit())

        form.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - form.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - form.winfo_height()) // 2
        form.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        form.after(50, form.name_entry.focus_set)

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

        self._refresh_displays()
        self._set_status(f"« {book.title} » emprunté par {user_id}.")

    def _return_selected(self):
        book = self._selected_book()
        if book is None:
            return
        if book.available:
            self._set_status(f"« {book.title} » n'est pas emprunté.", error=True)
            return

        try:
            self.service.return_book(book.isbn)
        except LibraryError as exc:
            self._set_status(f"Erreur : {exc}", error=True)
            return

        self._refresh_displays()
        self._set_status(f"« {book.title} » retourné.")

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

        self._refresh_displays()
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
