from fastapi import FastAPI

from app.routers import catalog

app = FastAPI(
    title="MusicCatalog API",
    description="Музыкальный каталог: пользователи, JWT-авторизация, исполнители, треки и плейлисты.",
    version="2.0.0",
)

app.include_router(catalog.router)


@app.get("/", tags=["System"])
def root():
    return {"message": "MusicCatalog API", "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}
