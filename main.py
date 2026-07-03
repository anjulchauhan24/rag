"""
FastAPI Client for RAGEngine

Exposes the LlamaIndex/Qdrant RAGEngine (rag_engine.py) as a REST API.

Endpoints:
  GET  /health        - liveness/readiness check
  GET  /stats          - knowledge base stats
  POST /query           - ask a question, get an answer + sources
  POST /reindex          - rebuild the index from the CSV (admin)

Run with:
  uvicorn main:app --host 0.0.0.0 --port 8000 --reload

Environment variables expected (see Settings below):
  IT_KB_DATA_PATH   - path to the IT KB CSV file
  QDRANT_URL        - Qdrant server URL (e.g. http://localhost:6333)
  QDRANT_API_KEY    - Qdrant Cloud API key (leave blank for local Qdrant)
  QDRANT_COLLECTION - Qdrant collection name
  OPENAI_API_KEY    - OpenAI API key for embeddings + LLM
  CHUNK_SIZE        - optional, default 512
  CHUNK_OVERLAP     - optional, default 50
"""

import logging
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

from rag_engine import RAGEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# -------------------------------------------------
# Configuration (loaded from environment / .env)
# -------------------------------------------------

class Settings(BaseSettings):
    it_kb_data_path: str = Field(default="./data/it_kb.csv", alias="IT_KB_DATA_PATH")
    qdrant_url: str = Field(default="http://localhost:6333", alias="QDRANT_URL")
    qdrant_api_key: str = Field(default=None, alias="QDRANT_API_KEY")
    qdrant_collection: str = Field(default="it_kb", alias="QDRANT_COLLECTION")
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    chunk_size: int = Field(default=512, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=50, alias="CHUNK_OVERLAP")

    class Config:
        env_file = ".env"
        populate_by_name = True


settings = Settings()

# Single shared RAGEngine instance, created at startup
rag_engine: Optional[RAGEngine] = None


# -------------------------------------------------
# Lifespan: build the RAGEngine once when the API starts
# -------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag_engine
    logger.info("Starting up: initializing RAGEngine...")
    rag_engine = RAGEngine(
        data_path=settings.it_kb_data_path,
        qdrant_url=settings.qdrant_url,
        qdrant_api_key=settings.qdrant_api_key,
        collection_name=settings.qdrant_collection,
        openai_api_key=settings.openai_api_key,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    try:
        await rag_engine.initialize()
    except Exception:
        # Don't crash the whole API if indexing fails at boot -
        # /health will report not-ready and /reindex can retry later.
        logger.exception("RAGEngine failed to initialize at startup")
    yield
    logger.info("Shutting down RAGEngine client...")
    if rag_engine and rag_engine.client:
        rag_engine.client.close()


app = FastAPI(
    title="IT Knowledge Base RAG API",
    description="Query an IT support knowledge base using RAG (LlamaIndex + Qdrant).",
    version="1.0.0",
    lifespan=lifespan,
)

# Adjust origins for your actual frontend(s) in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------------------------
# Request / response models
# -------------------------------------------------

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="The user's question")


class SourceItem(BaseModel):
    title: str
    system: str
    category: str
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceItem]


class StatsResponse(BaseModel):
    total_documents: int
    collection_name: str
    chunk_size: int
    chunk_overlap: int


class HealthResponse(BaseModel):
    status: str
    ready: bool


# -------------------------------------------------
# Dependency-style helper to guard against use-before-init
# -------------------------------------------------

def _get_engine() -> RAGEngine:
    if rag_engine is None or rag_engine.query_engine is None:
        raise HTTPException(
            status_code=503,
            detail="RAG engine is not ready yet. Try /reindex or wait for startup to finish.",
        )
    return rag_engine


# -------------------------------------------------
# Routes
# -------------------------------------------------

@app.get("/health", response_model=HealthResponse)
async def health():
    ready = rag_engine is not None and rag_engine.query_engine is not None
    return HealthResponse(status="ok", ready=ready)


@app.get("/stats", response_model=StatsResponse)
async def stats():
    engine = _get_engine()
    data = await engine.get_stats()
    return StatsResponse(**data)


@app.post("/query", response_model=QueryResponse)
async def query(payload: QueryRequest):
    engine = _get_engine()
    try:
        result = await engine.query(payload.question)
    except Exception as e:
        logger.exception("Query failed")
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")
    return QueryResponse(**result)


@app.post("/reload-env", response_model=StatsResponse)
async def reload_env():
    """
    Re-read the .env file / environment variables into `settings`, then
    rebuild the RAGEngine using the freshly loaded config. Useful if you've
    changed OPENAI_API_KEY, QDRANT_URL, the CSV path, etc. without
    restarting the server process.
    """
    global settings, rag_engine

    try:
        settings = Settings()
    except Exception as e:
        logger.exception("Failed to reload settings from environment/.env")
        raise HTTPException(status_code=500, detail=f"Failed to reload .env: {e}")

    rag_engine = RAGEngine(
        data_path=settings.it_kb_data_path,
        qdrant_url=settings.qdrant_url,
        qdrant_api_key=settings.qdrant_api_key,
        collection_name=settings.qdrant_collection,
        openai_api_key=settings.openai_api_key,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    try:
        await rag_engine.initialize()
    except Exception as e:
        logger.exception("Reindex after .env reload failed")
        raise HTTPException(status_code=500, detail=f"Reindex failed: {e}")

    data = await rag_engine.get_stats()
    return StatsResponse(**data)


@app.post("/reindex", response_model=StatsResponse)
async def reindex():
    """Rebuild the RAGEngine from scratch (re-reads the CSV, re-embeds, re-indexes)."""
    global rag_engine
    rag_engine = RAGEngine(
        data_path=settings.it_kb_data_path,
        qdrant_url=settings.qdrant_url,
        qdrant_api_key=settings.qdrant_api_key,
        collection_name=settings.qdrant_collection,
        openai_api_key=settings.openai_api_key,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    try:
        await rag_engine.initialize()
    except Exception as e:
        logger.exception("Reindex failed")
        raise HTTPException(status_code=500, detail=f"Reindex failed: {e}")
    data = await rag_engine.get_stats()
    return StatsResponse(**data)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)