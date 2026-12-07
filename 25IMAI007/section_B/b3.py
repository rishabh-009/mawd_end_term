from fastapi import FastAPI

import connection

connection.InitializeDatabase()

app = FastAPI()


@app.get("/students")
def GetStudents(city: str | None = None, min_marks: float | None = None):
    return connection.GetStudents(city, min_marks)
