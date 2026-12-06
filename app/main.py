from fastapi import FastAPI
from .database import Base, engine
from .routers.catalog import router

app = FastAPI(
    title="MusicCatalog API",
    description="REST API музыкального каталога: исполнители, композиции и плейлисты.",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)
app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"message": "MusicCatalog API работает", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}
