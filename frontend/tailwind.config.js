/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0F1420",
        panel: "#171D2E",
        panelAlt: "#1E2536",
        border: "#2A3247",
        muted: "#8A93A8",
        text: "#E8EAF0",
        signal: "#F5A623",
        signalDim: "#B97D1D",
        resolved: "#4ADE80",
        critical: "#F2545B",
        pending: "#5AB8E8",
      },
      fontFamily: {
        display: ["'Big Shoulders'", "sans-serif"],
        body: ["'IBM Plex Sans'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
    },
  },
  plugins: [],
};
