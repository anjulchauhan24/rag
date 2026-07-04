# IT Support RAG API

RAG backend over an IT support ticket knowledge base.

- **Embeddings:** `Qwen/Qwen3-Embedding-0.6B` (Hugging Face, free, local)
- **LLM:** Groq `llama-3.1-8b-instant` (free tier)
- **Vector DB:** Qdrant
- **Framework:** FastAPI + LlamaIndex

## Structure

```
settings.py        # config (pydantic-settings) + logging setup
schemas.py          # request/response models
knowledge_base.py    # CSV -> Documents, Qdrant collection management
assistant.py         # embeddings, LLM, prompt, query engine, ask()
main.py              # FastAPI routes + startup wiring
data/knowledge_base.csv
```

No central "engine" class — `knowledge_base.py` and `assistant.py` are
plain functions, and `main.py` keeps a small `state` dict filled in once
at startup.

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

Copy `.env.example` to `.env`, add your free Groq key
(https://console.groq.com/keys).

Qdrant runs **embedded by default** — no Docker, no server, just local files
in `qdrant_data/`. If you'd rather run a real Qdrant server (Docker or Qdrant
Cloud), clear `QDRANT_PATH` in `.env` and set `QDRANT_URL` instead:

```bash
docker run -p 6333:6333 qdrant/qdrant
```

## Run

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Binding to `0.0.0.0` (rather than uvicorn's default `127.0.0.1`) keeps the
API reachable when the port is forwarded/proxied, e.g. in cloud dev
environments — not just from the same machine.

Docs at http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint   | Purpose                          |
|--------|------------|-----------------------------------|
| GET    | `/`        | Basic info                        |
| GET    | `/health`  | Health check                      |
| GET    | `/stats`   | Knowledge base + model info       |
| POST   | `/ask`     | Ask a question                    |
| POST   | `/reindex` | Wipe and rebuild the vector index |

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "My VPN keeps disconnecting, what do I do?"}'
```
