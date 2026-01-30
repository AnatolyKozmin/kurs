from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, funds, inventories, cases, documents, requests, favorites, admin

app = FastAPI(
    title="Информационно-справочная система национального архива",
    description="API для работы с архивными документами",
    version="1.0.0"
)

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(auth.router, prefix="/api")
app.include_router(funds.router, prefix="/api")
app.include_router(inventories.router, prefix="/api")
app.include_router(cases.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(requests.router, prefix="/api")
app.include_router(favorites.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.get("/")
async def root():
    return {
        "message": "Информационно-справочная система национального архива",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}
