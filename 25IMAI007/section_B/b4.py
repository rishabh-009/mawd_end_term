from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import connection

connection.InitializeDatabase()

app = FastAPI()


class Student(BaseModel):
    name: str
    course: str
    city: str
    marks: float = Field(ge=0, le=100)


@app.put("/student/{student_id}")
def UpdateStudent(student_id: int, student: Student):
    changed = connection.UpdateStudent(student_id, student.name, student.course, student.city, student.marks)

    if changed == 0:
        raise HTTPException(status_code=404, detail="Student not found")

    return {"id": student_id, **student.model_dump()}
