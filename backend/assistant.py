"""
Assistant
---------
Everything to do with turning retrieved tickets into an answer:
  - the embedding model (Hugging Face Qwen3, local + free)
  - the LLM (Groq, hosted + free tier)
  - the prompt that constrains the LLM to the retrieved context
  - building the query engine and asking it questions

Also written as functions rather than a class, same reasoning as
knowledge_base.py.
"""

import logging
import time

from llama_index.core import (
    Document,
    PromptTemplate,
    Settings,
    StorageContext,
    VectorStoreIndex,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.groq import Groq
from llama_index.llms.huggingface import HuggingFaceLLM
from llama_index.vector_stores.qdrant import QdrantVectorStore

from schemas import AskResponse, SourceTicket
from settings import settings

log = logging.getLogger(__name__)


ANSWER_TEMPLATE = PromptTemplate(
    """
You are an IT support engineer. Answer the user's question using ONLY the
support tickets given below. Do not use any outside knowledge.

Relevant past tickets:
{context_str}

User's question:
{query_str}

Write your answer as:
1. One short sentence acknowledging the issue.
2. Numbered troubleshooting steps, written in your own words (don't copy
   the tickets word-for-word).
3. One closing sentence on what to do if this doesn't fix it.

If the tickets above don't actually cover this question, reply exactly:
"I couldn't find relevant information in the knowledge base."
"""
)


def configure_llamaindex() -> None:
    """
    Wires up LlamaIndex's global Settings once, so both indexing and
    querying use the same embedding model, LLM, and chunk sizes.
    """

    log.info(f"Loading embedding model {settings.embed_model_name}")
    Settings.embed_model = HuggingFaceEmbedding(model_name=settings.embed_model_name)

    if settings.llm_provider == "local":
        log.info(
            f"Loading local LLM {settings.local_llm_model} via transformers "
            "(first run downloads the model, then it runs on-device — no API, no Ollama)"
        )
        Settings.llm = HuggingFaceLLM(
            model_name=settings.local_llm_model,
            tokenizer_name=settings.local_llm_model,
            context_window=settings.local_llm_context_window,
            max_new_tokens=settings.local_llm_max_new_tokens,
            generate_kwargs={"temperature": 0.1, "do_sample": True},
            device_map="auto",  # uses GPU if available, otherwise CPU
        )

    elif settings.llm_provider == "groq":
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY missing — add it to your .env file")

        log.info(f"Configuring Groq LLM {settings.groq_model}")
        Settings.llm = Groq(model=settings.groq_model, api_key=settings.groq_api_key)

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER '{settings.llm_provider}' — use 'groq' or 'local'"
        )

    Settings.node_parser = SentenceSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


def build_index_from_documents(
    documents: list[Document], vector_store: QdrantVectorStore
) -> VectorStoreIndex:
    """Embeds + stores documents in Qdrant, returns the resulting index."""

    log.info("Embedding documents and writing them to Qdrant...")

    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        show_progress=True,
    )

    log.info("Index built.")
    return index


def load_index_from_store(vector_store: QdrantVectorStore) -> VectorStoreIndex:
    """Reuses an already-embedded collection instead of rebuilding it."""

    log.info("Loading existing index from Qdrant...")
    return VectorStoreIndex.from_vector_store(vector_store=vector_store)


def make_query_engine(index: VectorStoreIndex):
    return index.as_query_engine(
        similarity_top_k=settings.retrieve_top_k,
        text_qa_template=ANSWER_TEMPLATE,
    )


def ask(query_engine, question: str) -> AskResponse:
    """Runs one question through the query engine and shapes the response."""

    started = time.perf_counter()
    response = query_engine.query(question)
    took = round(time.perf_counter() - started, 3)

    sources = []
    for node in getattr(response, "source_nodes", []):
        meta = node.node.metadata
        text = node.node.get_content()
        snippet = text[:250] + "..." if len(text) > 250 else text

        sources.append(
            SourceTicket(
                ticket_id=meta.get("ticket_id", "unknown"),
                subject=meta.get("subject", "unknown"),
                category=meta.get("category", "unknown"),
                priority=meta.get("priority", "unknown"),
                status=meta.get("status", "unknown"),
                tags=meta.get("tags", "unknown"),
                relevance=round(node.score, 3) if node.score is not None else None,
                snippet=snippet,
            )
        )

    return AskResponse(
        question=question,
        answer=str(response),
        time_taken_sec=took,
        sources=sources,
    )
