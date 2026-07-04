import axios from "axios";

// Requests go through Vite's dev-server proxy (see vite.config.js) rather
// than straight to the FastAPI backend. That keeps the browser talking to
// whatever host/port it already loaded the page from — important when this
// dev server is reached through a forwarded/proxied URL, where a hardcoded
// http://127.0.0.1:8000 would point at the browser's own machine instead of
// the backend. Set VITE_API_URL only if you need to bypass the proxy.
const BASE_URL = import.meta.env.VITE_API_URL || "";

const client = axios.create({
  baseURL: BASE_URL,
  timeout: 60000, // local LLM + embedding calls can be slow on first run
});

export async function askQuestion(question) {
  const { data } = await client.post("/ask", { question });
  return data; // { question, answer, time_taken_sec, sources }
}

export async function getStats() {
  const { data } = await client.get("/stats");
  return data;
}

export async function reindex() {
  const { data } = await client.post("/reindex");
  return data;
}

export async function checkHealth() {
  const { data } = await client.get("/health");
  return data;
}
