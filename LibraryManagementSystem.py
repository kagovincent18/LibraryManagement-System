"""Console-based Library Management System using SQLite."""
import sqlite3
from datetime import date, timedelta

LOAN_DAYS = 14
FINE_PER_DAY = 10  # KES


class Library:
    def __init__(self, db_file="library.db"):
        self.db = sqlite3.connect(db_file)
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                borrower TEXT,
                due_date TEXT)""")

    def add(self, title, author):
        with self.db:
            cur = self.db.execute(
                "INSERT INTO books (title, author) VALUES (?, ?)", (title, author))
        print(f"Book added with ID {cur.lastrowid}")

    def show(self, keyword=""):
        pattern = f"%{keyword}%"
        rows = self.db.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY id",
            (pattern, pattern)).fetchall()
        if not rows:
            print("No books found.")
            return
        print(f"{'ID':<5}{'Title':<31}{'Author':<23}Status")
        for book_id, title, author, borrower, due in rows:
            status = f"Issued to {borrower}, due {due}" if borrower else "Available"
            print(f"{book_id:<5}{title:<31}{author:<23}{status}")

    def _find(self, book_id):
        row = self.db.execute(
            "SELECT borrower, due_date FROM books WHERE id = ?", (book_id,)).fetchone()
        if row is None:
            print("No book with that ID.")
        return row

    def issue(self, book_id, borrower):
        row = self._find(book_id)
        if row is None:
            return
        if row[0]:
            print("That book is already issued.")
            return
        due = date.today() + timedelta(days=LOAN_DAYS)
        with self.db:
            self.db.execute(
                "UPDATE books SET borrower = ?, due_date = ? WHERE id = ?",
                (borrower, due.isoformat(), book_id))
        print(f"Issued. Due on {due}")

    def give_back(self, book_id):
        row = self._find(book_id)
        if row is None:
            return
        if not row[0]:
            print("That book is not issued.")
            return
        late = (date.today() - date.fromisoformat(row[1])).days
        with self.db:
            self.db.execute(
                "UPDATE books SET borrower = NULL, due_date = NULL WHERE id = ?",
                (book_id,))
        print(f"Returned. Fine: KES {max(0, late) * FINE_PER_DAY}")

    def remove(self, book_id):
        row = self._find(book_id)
        if row is None:
            return
        if row[0]:
            print("Return the book before removing it.")
            return
        with self.db:
            self.db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        print("Book removed.")


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_int(prompt):
    while True:
        try:
            value = int(read_text(prompt))
            if 0 <= value < 10**9:
                return value
        except ValueError:
            pass
        print("Please enter a valid number.")


def main():
    library = Library()
    while True:
        print("\n=== LIBRARY MANAGEMENT SYSTEM ===")
        print("1. Add book\n2. View all books\n3. Search\n4. Issue book")
        print("5. Return book\n6. Remove book\n0. Exit")
        choice = read_int("Choice: ")
        if choice == 1:
            library.add(read_text("Title: "), read_text("Author: "))
        elif choice == 2:
            library.show()
        elif choice == 3:
            library.show(read_text("Title or author: "))
        elif choice == 4:
            library.issue(read_int("Book ID: "), read_text("Borrower name: "))
        elif choice == 5:
            library.give_back(read_int("Book ID: "))
        elif choice == 6:
            library.remove(read_int("Book ID: "))
        elif choice == 0:
            library.db.close()
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()