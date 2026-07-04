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

By default it talks to the backend at `http://127.0.0.1:8000`. To point it
somewhere else, create a `.env` file:

```env
VITE_API_URL=http://127.0.0.1:8000
```

## Run

```bash
npm run dev
```

Open http://localhost:5173 — make sure the FastAPI backend (`uvicorn main:app --reload`)
is running first.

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
