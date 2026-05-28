import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ mode }) => {
  const embedInDjango = mode === "production" && process.env.VERCEL !== "1";
  return {
    plugins: [react(), tailwindcss()],
    base: embedInDjango ? "/static/frontend/" : "/",
    build: {
      outDir: embedInDjango ? "../backend/static/frontend" : "dist",
      emptyOutDir: true,
    },
    server: {
      port: 5173,
      proxy: {
        "/api": "http://127.0.0.1:8000",
      },
    },
  };
});
