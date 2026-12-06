from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import catalog, frontend

BASE_DIR = Path(__file__).resolve().parents[1]

app = FastAPI(
    title="MusicCatalog API",
    description="Музыкальный каталог: пользователи, JWT-авторизация, исполнители, треки и плейлисты.",
    version="2.0.0",
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(catalog.router)
app.include_router(frontend.router)


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}
