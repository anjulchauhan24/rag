"""
Knowledge Base
--------------
Everything to do with turning the CSV into searchable data:
  - reading the CSV into LlamaIndex Documents
  - creating / reusing / wiping the Qdrant collection

Written as plain functions rather than a class — each one does one thing
and takes what it needs as arguments, so it's easy to test or reuse alone.
"""

import logging

import pandas as pd
from llama_index.core import Document
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from settings import settings

log = logging.getLogger(__name__)


def get_qdrant_client() -> QdrantClient:
    """
    Two ways to run Qdrant:
      - embedded (qdrant_path set): stores everything in local files,
        no server, no Docker needed — good for getting started fast.
      - server (qdrant_path empty): connects to a real Qdrant instance
        via qdrant_url, e.g. Docker or Qdrant Cloud.
    """
    if settings.qdrant_path:
        log.info(f"Using embedded Qdrant at '{settings.qdrant_path}' (no server needed)")
        return QdrantClient(path=settings.qdrant_path)

    log.info(f"Connecting to Qdrant server at {settings.qdrant_url}")
    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
    )


def collection_ready(client: QdrantClient) -> bool:
    """True if our collection already exists in Qdrant."""
    existing = [c.name for c in client.get_collections().collections]
    return settings.qdrant_collection in existing


def create_collection(client: QdrantClient) -> None:
    log.info(f"Creating Qdrant collection '{settings.qdrant_collection}'")
    client.create_collection(
        collection_name=settings.qdrant_collection,
        vectors_config=VectorParams(
            size=settings.embed_dim,
            distance=Distance.COSINE,
        ),
    )


def wipe_collection(client: QdrantClient) -> None:
    if collection_ready(client):
        log.info(f"Deleting Qdrant collection '{settings.qdrant_collection}'")
        client.delete_collection(collection_name=settings.qdrant_collection)


def get_vector_store(client: QdrantClient) -> QdrantVectorStore:
    return QdrantVectorStore(
        client=client,
        collection_name=settings.qdrant_collection,
    )


def csv_row_to_document(row: pd.Series) -> Document:
    """
    Turns one row of the IT ticket CSV into a Document.
    Text = what gets embedded/searched. Metadata = what gets shown back
    to the user alongside the answer.
    """

    body = (
        f"Subject: {row.get('subject', '')}\n\n"
        f"Description: {row.get('description', '')}\n\n"
        f"Context: {row.get('troubleshooting_context', '')}\n\n"
        f"Steps: {row.get('troubleshooting_steps', '')}\n\n"
        f"Resolution: {row.get('resolution', '')}"
    )

    metadata = {
        "ticket_id": str(row.get("ticket_id", "unknown")),
        "subject": str(row.get("subject", "unknown")),
        "category": str(row.get("category", "unknown")),
        "priority": str(row.get("priority", "unknown")),
        "status": str(row.get("status", "unknown")),
        "tags": str(row.get("tags", "unknown")),
    }

    return Document(text=body, metadata=metadata)


def load_documents() -> list[Document]:
    """Reads the KB CSV and converts every row into a Document."""

    log.info(f"Reading knowledge base from {settings.kb_csv_path}")

    df = pd.read_csv(settings.kb_csv_path)
    docs = [csv_row_to_document(row) for _, row in df.iterrows()]

    log.info(f"Converted {len(docs)} tickets into documents")

    return docs
