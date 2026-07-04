"""
Settings
--------
Central place for config + logging setup, using pydantic-settings
(instead of plain os.getenv calls) so values are typed and validated
automatically from the .env file.
"""

import logging
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Qdrant
    # If qdrant_path is set, Qdrant runs embedded (local files, no server,
    # no Docker needed). If it's empty, qdrant_url is used to connect to a
    # real Qdrant server (Docker or Qdrant Cloud) instead.
    qdrant_path: str | None = "./qdrant_data"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "it_knowledge_base"

    # Dataset
    kb_csv_path: str = "data/knowledge_base.csv"

    # Embeddings
    embed_model_name: str = "Qwen/Qwen3-Embedding-0.6B"
    embed_dim: int = 1024

    # LLM
    # "groq"  -> hosted, fast, needs GROQ_API_KEY
    # "local" -> runs a Hugging Face model directly on this machine via
    #            transformers (no API key, no Ollama, just slower — CPU-bound)
    llm_provider: str = "groq"

    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"

    local_llm_model: str = "Qwen/Qwen2.5-1.5B-Instruct"
    local_llm_context_window: int = 4096
    local_llm_max_new_tokens: int = 512

    # Chunking / retrieval
    chunk_size: int = 512
    chunk_overlap: int = 50
    retrieve_top_k: int = 5


settings = Settings()

# Standard library logging, configured once here, used everywhere via
# `logging.getLogger(__name__)` in each module — no custom logger class.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log", encoding="utf-8"),
    ],
)
