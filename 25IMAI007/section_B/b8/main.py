from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from b3 import app

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])

app.mount("/static", StaticFiles(directory="b8/static"), name="static")

templates = Jinja2Templates(directory="b8")


@app.get("/", response_class=HTMLResponse)
def Index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})
