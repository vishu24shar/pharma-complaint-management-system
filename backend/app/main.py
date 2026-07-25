from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import ai, complaints
from app.config import settings
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Pharma Complaint Management System",
    description="AI-powered customer complaint management for pharmaceutical manufacturing",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(complaints.router, prefix="/api/v1/complaints", tags=["complaints"])
app.include_router(ai.router, prefix="/api/v1", tags=["ai"])


@app.get("/health")
def health():
    return {"status": "ok", "service": "pharma-complaint-system"}
