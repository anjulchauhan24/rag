"""
FastAPI App
===========
Ties knowledge_base.py + assistant.py together behind HTTP endpoints.

Instead of one big RAGEngine class holding all the state, this keeps a
small module-level dict (`state`) that gets filled in once on startup.
It's simpler for a project this size, and keeps main.py readable as just
"here are the routes."
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import knowledge_base as kb
import assistant as ai
from schemas import AskRequest, AskResponse
from settings import settings

log = logging.getLogger(__name__)

# Holds the live client / index / query engine once startup has run.
state: dict = {}


def build_or_load_pipeline() -> None:
    """
    Runs once at startup:
    - connect to Qdrant
    - reuse the collection if it already has our tickets embedded,
      otherwise load the CSV and embed everything from scratch
    - assemble a query engine ready to answer questions
    """

    ai.configure_llamaindex()

    client = kb.get_qdrant_client()
    vector_store = kb.get_vector_store(client)

    if kb.collection_ready(client):
        log.info("Found existing collection, skipping re-indexing")
        index = ai.load_index_from_store(vector_store)
    else:
        log.info("No collection found, indexing knowledge base from scratch")
        kb.create_collection(client)
        documents = kb.load_documents()
        index = ai.build_index_from_documents(documents, vector_store)

    state["client"] = client
    state["query_engine"] = ai.make_query_engine(index)
    state["total_docs"] = len(kb.load_documents())  # cheap; 53 rows


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting up...")
    build_or_load_pipeline()
    log.info("Ready to take questions.")
    yield
    log.info("Shutting down.")


app = FastAPI(
    title="IT Support RAG API",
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


@app.get("/")
def home():
    return {"message": "IT Support RAG API", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy" if "query_engine" in state else "starting"}


@app.get("/stats")
def stats():
    return {
        "collection": settings.qdrant_collection,
        "total_documents": state.get("total_docs", 0),
        "embedding_model": settings.embed_model_name,
        "llm_model": settings.groq_model,
        "top_k": settings.retrieve_top_k,
    }


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):

    if "query_engine" not in state:
        raise HTTPException(status_code=503, detail="Engine still starting up")

    try:
        return ai.ask(state["query_engine"], request.question)

    except Exception as e:
        log.error(f"Failed to answer question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reindex")
def reindex():

    try:
        wipe_and_rebuild()
        return {"message": "Knowledge base reindexed."}

    except Exception as e:
        log.error(f"Reindex failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def wipe_and_rebuild() -> None:
    client = state.get("client") or kb.get_qdrant_client()
    kb.wipe_collection(client)
    build_or_load_pipeline()
