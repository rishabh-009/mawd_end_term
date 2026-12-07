import connection


def SearchStudents(conn, text):
    search = "%{}%".format(text)

    rows = conn.execute("SELECT name, city FROM students WHERE name LIKE ? ORDER BY id", (search,)).fetchall()

    return [tuple(row) for row in rows]


if __name__ == "__main__":
    connection.InitializeDatabase()

    conn = connection.CreateConnection()


    try:
        print(SearchStudents(conn, "ra"))

    finally:
        conn.close()
