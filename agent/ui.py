import argparse
from pathlib import Path
from tkinter import ttk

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

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        scrollbar.grid(row=0, column=1, padx=(0, 8), pady=8, sticky="ns")

        self.status_label = ctk.CTkLabel(self, text="", anchor="w")
        self.status_label.grid(row=2, column=0, padx=20, pady=(0, 12), sticky="ew")

    def _load_data(self):
        try:
            self.service = LibraryService(self.data_dir)
        except LibraryError as exc:
            self.count_label.configure(text="")
            self.status_label.configure(
                text=f"Erreur : {exc}", text_color="#d9534f"
            )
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
                "", "end", values=(book.title, book.author, book.isbn, status)
            )

        count = len(books)
        self.count_label.configure(text=f"{count} livre" + ("s" if count != 1 else ""))
        if books:
            self.status_label.configure(
                text=f"Données chargées depuis {self.data_dir}"
            )
        else:
            self.status_label.configure(text="Aucun livre dans la bibliothèque.")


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
