import connection


def GetCitySummary(conn):
    rows = conn.execute("SELECT city, COUNT(*) AS student_count, ROUND(AVG(marks), ?) AS average_marks FROM students GROUP BY city ORDER BY AVG(marks) DESC", (1,)).fetchall()

    return [tuple(row) for row in rows]


if __name__ == "__main__":
    connection.InitializeDatabase()

    conn = connection.CreateConnection()


    try:
        print("City | Students | Average marks")

        for city, count, average in GetCitySummary(conn):
            print("{} | {} | {:.1f}".format(city, count, average))

    finally:
        conn.close()
