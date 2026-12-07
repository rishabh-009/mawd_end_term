import sqlite3



DATABASE_PATH = "college.db"



Students = [
    ("Aman", "BSc", "Jaipur", 78),
    ("Priya", "BCA", "Pali", 88),
    ("Rahul", "BSc", "Jodhpur", 45),
    ("Sneha", "BSc", "Pali", 92),
    ("Karan", "BCA", "Jaipur", 30),
    ("Meera", "BCA", "Udaipur", 67),
]



def CreateConnection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn



def InitializeDatabase():
    conn = CreateConnection()


    try:
        conn.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, course TEXT NOT NULL, city TEXT NOT NULL, marks REAL NOT NULL CHECK (marks >= 0 AND marks <= 100))")

        if conn.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            conn.executemany("INSERT INTO students (name, course, city, marks) VALUES (?, ?, ?, ?)", Students)

        conn.commit()

    finally:
        conn.close()



def GetStudents(city=None, min_marks=None):
    conn = CreateConnection()


    try:
        rows = conn.execute("SELECT * FROM students WHERE (? IS NULL OR city = ?) AND (? IS NULL OR marks >= ?) ORDER BY id", (city, city, min_marks, min_marks)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()



def GetStudent(student_id):
    conn = CreateConnection()


    try:
        row = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

        if row is None:
            return None

        return dict(row)

    finally:
        conn.close()



def UpdateStudent(student_id, name, course, city, marks):
    conn = CreateConnection()


    try:
        cursor = conn.execute("UPDATE students SET name = ?, course = ?, city = ?, marks = ? WHERE id = ?", (name, course, city, marks, student_id))

        conn.commit()

        return cursor.rowcount

    finally:
        conn.close()

