from fastapi import FastAPI
from app.routers import catalog

app = FastAPI(
    title="MusicCatalog API",
    description="Информационная система музыкального каталога (Лабораторная работа 1)",
    version="1.0.0",
)

app.include_router(catalog.router)


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}
