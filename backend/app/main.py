from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from api.core.config import settings
from api.v1.apishka import api_router
from api.db.session import engine
from api.models.init import Base
from fastapi.responses import HTMLResponse
import os


app = FastAPI(title=settings.PROJECT_NAME, version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

current_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(current_dir, "api/static")
templates_dir = os.path.join(current_dir, "api/templates")

# Подключаем статические файлы и шаблоны
app.mount("/static", StaticFiles(directory=static_dir), name="api/static")
templates = Jinja2Templates(directory=templates_dir)

# Создаем таблицы в БД
Base.metadata.create_all(bind=engine)

# Подключаем роутеры
app.include_router(api_router, prefix="/api/v1")

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/")
async def root():
    return {"message": "E-commerce Store API"}