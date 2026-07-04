import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The backend the dev server proxies API calls to. This runs on the
// machine hosting `vite` itself (same host as `uvicorn`), so 127.0.0.1 is
// correct here even when the browser reaches this dev server through a
// different, forwarded/proxied hostname. Distinct from the frontend's own
// VITE_API_URL, which (if set) makes the browser skip this proxy entirely.
const backendTarget = process.env.BACKEND_URL || "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // listen on all interfaces, not just localhost, so the
    // dev server is reachable when accessed through a forwarded/proxied
    // port (e.g. cloud dev environments), not just from the same machine.
    port: 5173,
    proxy: {
      "/ask": backendTarget,
      "/health": backendTarget,
      "/stats": backendTarget,
      "/reindex": backendTarget,
    },
  },
});
