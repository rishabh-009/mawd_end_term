import sqlite3
from datetime import date

DATABASE = "library.db"


def CreateConnection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


def CreateTables():
    conn = CreateConnection()


    try:
        conn.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, author TEXT NOT NULL, copies INTEGER NOT NULL CHECK (copies >= 0))")

        conn.execute("CREATE TABLE IF NOT EXISTS issues (id INTEGER PRIMARY KEY AUTOINCREMENT, book_id INTEGER NOT NULL REFERENCES books(id), student_name TEXT NOT NULL, issue_date TEXT NOT NULL, returned INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0, 1)))")

        conn.commit()

    finally:
        conn.close()


def AddBook(title, author, copies):
    conn = CreateConnection()


    try:
        conn.execute("INSERT INTO books (title, author, copies) VALUES (?, ?, ?)", (title, author, copies))

        conn.commit()

    finally:
        conn.close()


def IssueBook(book_id, student_name):
    conn = CreateConnection()


    try:
        conn.execute("BEGIN")

        book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

        if book is None:
            print("Error: Book {} not found".format(book_id))
            return

        if book["copies"] == 0:
            print("Not available:", book["title"])
            return
        conn.execute("UPDATE books SET copies = copies - ? WHERE id = ?", (1, book_id))

        cursor = conn.execute("INSERT INTO issues (book_id, student_name, issue_date, returned) VALUES (?, ?, ?, ?)", (book_id, student_name, date.today().isoformat(), 0))

        conn.commit()

        print("Issue ID:", cursor.lastrowid)
    except sqlite3.Error:
        conn.rollback()

        raise

    finally:
        conn.close()


def ReturnBook(issue_id):
    conn = CreateConnection()


    try:
        conn.execute("BEGIN")

        issue = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()

        if issue is None:
            print("Error: Issue {} not found".format(issue_id))
            return

        if issue["returned"] == 1:
            print("Error: Issue {} already returned".format(issue_id))
            return


        conn.execute("UPDATE issues SET returned = ? WHERE id = ?", (1, issue_id))

        conn.execute("UPDATE books SET copies = copies + ? WHERE id = ?", (1, issue["book_id"]))

        conn.commit()

        print("Returned issue:", issue_id)
    except sqlite3.Error:
        conn.rollback()

        raise

    finally:
        conn.close()


def Report():
    conn = CreateConnection()


    try:
        print("Books:")

        books = conn.execute("SELECT title, copies FROM books ORDER BY id").fetchall()

        for book in books:
            print("{} - {}".format(book["title"], book["copies"]))


        print("Unreturned issues:")

        issues = conn.execute("SELECT issues.student_name, books.title FROM issues JOIN books ON issues.book_id = books.id WHERE issues.returned = ? ORDER BY issues.id", (0,)).fetchall()

        for issue in issues:
            print("{}-{}".format(issue["student_name"], issue["title"]))

    finally:
        conn.close()


if __name__ == "__main__":
    CreateTables()

    AddBook("python basics", "Rao", 2)
    AddBook("SQL guide", "Mehta", 1)
    AddBook("web Dev", "Khan", 3)
    IssueBook(1, "Aman")
    IssueBook(2, "Priya")
    IssueBook(2, "Rahul")
    IssueBook(1, "Sneha")
    ReturnBook(1)
    ReturnBook(1)
    Report()
