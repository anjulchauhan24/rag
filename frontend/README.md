# DESK/RAG — Frontend

React + Vite + Tailwind UI for the IT Support RAG backend.

## Design

An "ops console / work-order desk" look instead of a generic chat bubble UI —
retrieved tickets render as perforated work-order stubs with a status signal
dot, and the ask panel reads like a terminal prompt (`$ ask>`).

## Setup

```bash
npm install
```

By default, requests go through Vite's dev-server proxy to a backend at
`http://127.0.0.1:8000` (see `vite.config.js`), so the browser only ever
talks to whatever host/port it loaded this page from — which is what keeps
things working when this dev server is reached through a forwarded/proxied
URL rather than directly on `localhost`.

- To point the proxy at a backend running somewhere else, set `BACKEND_URL`
  (a plain shell/env var, not `frontend/.env`) before running `npm run dev`.
- To make the browser skip the proxy and call the backend directly instead,
  create a `frontend/.env` file:

  ```env
  VITE_API_URL=http://127.0.0.1:8000
  ```

## Run

```bash
npm run dev
```

Open http://localhost:5173 — make sure the FastAPI backend
(`uvicorn main:app --reload --host 0.0.0.0 --port 8000`) is running first.

## Structure

```
src/
  api.js                    # axios calls to /ask, /stats, /reindex, /health
  App.jsx                   # layout: ask panel + retrieved-tickets rail
  components/
    ChatThread.jsx           # terminal-style question/answer thread
    TicketStub.jsx            # the ticket-stub source cards
    StatusStrip.jsx            # health + stats + reindex button
```
