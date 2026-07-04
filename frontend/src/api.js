import axios from "axios";

// Points at the FastAPI backend from the it-rag project (main.py).
// Override with VITE_API_URL in a .env file if it's running elsewhere.
const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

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
