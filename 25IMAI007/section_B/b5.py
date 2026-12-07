from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import connection

connection.InitializeDatabase()

app = FastAPI()

BASE_DIR = Path(__file__).parent

app.mount(
    "/static",StaticFiles(directory=BASE_DIR / "static"),name="static",)

templates = Jinja2Templates(directory=BASE_DIR / "webpages")


@app.get("/student/{student_id}", response_class=HTMLResponse)
def StudentDetail(request: Request, student_id: int):
    student = connection.GetStudent(student_id)

    if student is None:
        return templates.TemplateResponse(request=request, name="not_found.html", context={}, status_code=404)

    return templates.TemplateResponse(request=request, name="detail.html", context={"student": student})
