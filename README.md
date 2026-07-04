# IT Support RAG — Full Project

A RAG-powered IT helpdesk assistant: FastAPI backend + React frontend.

```
it-rag-project/
├── backend/     FastAPI + LlamaIndex + Qdrant + Groq + Qwen3 embeddings
└── frontend/    React + Vite + Tailwind console UI ("DESK/RAG")
```

## Run the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
cp .env.example .env         # then add your Groq API key

uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

No Docker needed — Qdrant runs embedded (local files in `backend/qdrant_data/`)
by default. If you'd rather run a real Qdrant server (Docker or Qdrant Cloud),
clear `QDRANT_PATH` and set `QDRANT_URL` in `.env` instead.

Backend runs at http://127.0.0.1:8000 (Swagger docs at `/docs`). Binding to
`0.0.0.0` keeps it reachable when the port is forwarded/proxied (e.g. cloud
dev environments), not just from the same machine.
First startup downloads the Qwen3 embedding model and indexes the 53-ticket
knowledge base into Qdrant — only happens once.

## Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173. Requests go through Vite's
dev-server proxy to the backend at `http://127.0.0.1:8000` by default (see
`frontend/vite.config.js`) — this keeps the browser talking to whatever
host it loaded the page from, which matters when the dev server itself is
reached through a forwarded/proxied URL. Override the proxy target with
`BACKEND_URL`, or set `VITE_API_URL` in a `frontend/.env` file to have the
browser call the backend directly instead.

## Order to start things

1. Backend (`uvicorn main:app --reload --host 0.0.0.0 --port 8000`) — Qdrant runs embedded, no separate step needed
2. Frontend (`npm run dev`)

See `backend/README.md` and `frontend/README.md` for details on each half.
