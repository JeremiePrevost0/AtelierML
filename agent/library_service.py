from pathlib import Path
import sys

_BUILD_DIR = Path(__file__).resolve().parent / "build"
if str(_BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(_BUILD_DIR))

import bibliotheque_py as core


class LibraryError(Exception):
    """Erreur métier destinée à être affichée par l'interface."""


class LibraryService:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir).expanduser()
        if not self.data_dir.is_dir():
            raise LibraryError(f"Répertoire de données introuvable : {self.data_dir}")

        self.books_file = self.data_dir / "books.txt"
        self.users_file = self.data_dir / "users.txt"
        self._library = core.Library()A
        self._file_manager = core.FileManager(
            str(self.books_file), str(self.users_file)
        )
        self.load()

    def load(self):
        try:
            self._file_manager.load(self._library)
        except Exception as exc:
            raise LibraryError(f"Impossible de charger les données : {exc}") from exc

    def save(self):
        try:
            if not self._file_manager.save(self._library):
                raise LibraryError("Échec de la sauvegarde des données.")
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(f"Impossible de sauvegarder : {exc}") from exc

    def books(self):
        return self._library.books()

    def available_books(self):
        return self._library.available_books()

    def users(self):
        return self._library.users()

    def find_book(self, isbn):
        return self._library.find_book(str(isbn).strip())

    def find_user(self, user_id):
        return self._library.find_user(str(user_id).strip())

    def search(self, query, by="title"):
        query = str(query).strip()
        if not query:
            return self.books()
        if by == "title":
            return self._library.search_by_title(query)
        if by == "author":
            return self._library.search_by_author(query)
        raise LibraryError(f"Critère de recherche inconnu : {by}")

    def add_book(self, title, author, isbn):
        title, author, isbn = str(title).strip(), str(author).strip(), str(isbn).strip()
        if not title or not author or not isbn:
            raise LibraryError("Le titre, l'auteur et l'ISBN sont obligatoires.")
        if "|" in title or "|" in author or "|" in isbn:
            raise LibraryError("Le caractère '|' n'est pas autorisé.")
        if self._library.find_book(isbn) is not None:
            raise LibraryError(f"Un livre avec l'ISBN {isbn} existe déjà.")
        self._library.add_book(core.Book(title, author, isbn))
        self.save()

    def remove_book(self, isbn):
        isbn = str(isbn).strip()
        book = self._library.find_book(isbn)
        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}")
        if not book.available:
            raise LibraryError("Impossible de supprimer un livre emprunté.")
        if not self._library.remove_book(isbn):
            raise LibraryError(f"Livre introuvable : {isbn}")
        self.save()

    def add_user(self, name, user_id):
        name, user_id = str(name).strip(), str(user_id).strip()
        if not name or not user_id:
            raise LibraryError("Le nom et l'ID utilisateur sont obligatoires.")
        if "|" in name or "|" in user_id:
            raise LibraryError("Le caractère '|' n'est pas autorisé.")
        if self._library.find_user(user_id) is not None:
            raise LibraryError(f"Un utilisateur avec l'ID {user_id} existe déjà.")
        self._library.add_user(core.User(name, user_id))
        self.save()

    def checkout(self, isbn, user_id):
        isbn, user_id = str(isbn).strip(), str(user_id).strip()
        book = self._library.find_book(isbn)
        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}")
        if not book.available:
            raise LibraryError("Ce livre est déjà emprunté.")
        if self._library.find_user(user_id) is None:
            raise LibraryError(f"Utilisateur introuvable : {user_id}")
        if not self._library.checkout(isbn, user_id):
            raise LibraryError("Emprunt impossible.")
        self.save()

    def return_book(self, isbn):
        isbn = str(isbn).strip()
        book = self._library.find_book(isbn)
        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}")
        if book.available:
            raise LibraryError("Ce livre n'est pas emprunté.")
        if not self._library.return_book(isbn):
            raise LibraryError("Retour impossible.")
        self.save()

    def stats(self):
        return self._library.stats()

    def backup(self):
        try:
            self._file_manager.backup()
        except Exception as exc:
            raise LibraryError(f"Impossible de créer la sauvegarde : {exc}") from exc
