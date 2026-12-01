#include <optional>
#include <string>
#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_py, m) {
    m.doc() = "Bindings Python pour le coeur C++ de la bibliotheque";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const string&, const string&, const string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def_property_readonly("title", &Book::getTitle)
        .def_property_readonly("author", &Book::getAuthor)
        .def_property_readonly("isbn", &Book::getISBN)
        .def_property_readonly("available", &Book::getAvailability)
        .def_property_readonly("borrower_id", &Book::getBorrowerId)
        .def("to_string", &Book::toString)
        .def("__repr__", [](const Book& book) {
            return "<Book isbn=" + book.getISBN() + " title=" + book.getTitle() + ">";
        });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>(),
             py::arg("name"), py::arg("user_id"))
        .def_property_readonly("name", &User::getName)
        .def_property_readonly("user_id", &User::getUserId)
        .def_property_readonly("borrowed_books", &User::getBorrowedBooks)
        .def_property_readonly("number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString)
        .def("__repr__", [](const User& user) {
            return "<User id=" + user.getUserId() + " name=" + user.getName() + ">";
        });

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("find_book", [](Library& library, const string& isbn) -> std::optional<Book> {
            Book* book = library.findBookByISBN(isbn);
            if (book == nullptr) {
                return std::nullopt;
            }
            return *book;
        }, py::arg("isbn"))
        .def("find_user", [](Library& library, const string& userId) -> std::optional<User> {
            User* user = library.findUserById(userId);
            if (user == nullptr) {
                return std::nullopt;
            }
            return *user;
        }, py::arg("user_id"))
        .def("books", [](Library& library) {
            std::vector<Book> result;
            for (Book* book : library.getAllBooks()) {
                result.push_back(*book);
            }
            return result;
        })
        .def("available_books", [](Library& library) {
            std::vector<Book> result;
            for (Book* book : library.getAvailableBooks()) {
                result.push_back(*book);
            }
            return result;
        })
        .def("search_by_title", [](Library& library, const string& title) {
            std::vector<Book> result;
            for (Book* book : library.searchBooksByTitle(title)) {
                result.push_back(*book);
            }
            return result;
        }, py::arg("title"))
        .def("search_by_author", [](Library& library, const string& author) {
            std::vector<Book> result;
            for (Book* book : library.searchBooksByAuthor(author)) {
                result.push_back(*book);
            }
            return result;
        }, py::arg("author"))
        .def("users", [](Library& library) {
            std::vector<User> result;
            for (User* user : library.getAllUsers()) {
                result.push_back(*user);
            }
            return result;
        })
        .def("checkout", &Library::checkOutBook, py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        .def_property_readonly("total_books", &Library::getTotalBooks)
        .def_property_readonly("available_book_count", &Library::getAvailableBookCount)
        .def_property_readonly("checked_out_book_count", &Library::getCheckedOutBookCount)
        .def("stats", [](Library& library) {
            py::dict stats;
            stats["total_books"] = library.getTotalBooks();
            stats["available_books"] = library.getAvailableBookCount();
            stats["checked_out_books"] = library.getCheckedOutBookCount();
            stats["total_users"] = library.getAllUsers().size();
            return stats;
        });

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("load", &FileManager::loadLibraryData, py::arg("library"))
        .def("save", &FileManager::saveLibraryData, py::arg("library"))
        .def("file_exists", &FileManager::fileExists, py::arg("filename"))
        .def("backup", &FileManager::createBackup);
}
