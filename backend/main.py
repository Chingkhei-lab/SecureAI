import os
from dotenv import load_dotenv

load_dotenv() # This forces Python to read your .env file automatically

from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import close_db_pool, init_db_pool
from app.routers.auth import router as auth_router
from app.routers.analysis import router as analysis_router
from app.routers.documents import router as documents_router


def _get_cors_origins() -> List[str]:
    frontend_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    extra_origin = os.getenv("FRONTEND_ORIGIN")
    if extra_origin:
        frontend_origins.append(extra_origin)
    return frontend_origins


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db_pool()
    yield
    await close_db_pool()


app = FastAPI(
    title="SecureAI API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth_router, prefix="/api")
app.include_router(documents_router, prefix="/api/documents")
app.include_router(analysis_router, prefix="/api/analysis") # <-- Fix applied here

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "SecureAI backend"}
