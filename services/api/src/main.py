"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routers import ingest, query, discovery

app = FastAPI(
    title="Auctor-lite API",
    description="RAG-powered onboarding assistant",
    version="0.1.0",
)

# CORS - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
app.include_router(query.router, prefix="/query", tags=["query"])
app.include_router(discovery.router, prefix="/discovery/analyze", tags=["discovery"])


@app.get("/healthz")
async def healthz():
    """Health check endpoint."""
    return {"ok": True}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Auctor-lite API",
        "version": "0.1.0",
        "endpoints": ["/healthz", "/ingest", "/query", "/discovery/analyze"],
    }

