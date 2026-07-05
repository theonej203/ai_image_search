import os
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.services.ai_search import search_images

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="AI Image Search Skeleton",
    description="A starter project for searching images with an AI-assisted description flow.",
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount("/images", StaticFiles(directory=BASE_DIR / "image_folders"), name="images")

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "results": [],
            "description": "",
            "has_results": False,
        },
    )


@app.post("/search")
async def search(request: Request, description: str = Form(...)):
    results = search_images(description)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "results": results,
            "description": description,
            "has_results": bool(results),
        },
    )
