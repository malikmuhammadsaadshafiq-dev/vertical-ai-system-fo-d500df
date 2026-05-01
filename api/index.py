"""
Legal AI API — FastAPI entry point for Vercel serverless deployment.
All routes are under /api/...
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes.auth import router as auth_router
from routes.documents import router as documents_router
from routes.contact import router as contact_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Legal AI API",
    description="AI-powered legal document analysis — summary, entity extraction, clause classification & risk flagging.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth")
app.include_router(documents_router, prefix="/api/documents")
app.include_router(contact_router, prefix="/api")


@app.get("/api/health", tags=["meta"])
async def health():
    return {"status": "ok", "service": "Legal AI API"}


# Vercel ASGI adapter (no-op if mangum not installed locally)
try:
    from mangum import Mangum
    handler = Mangum(app, lifespan="off")
except ImportError:
    pass
