import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      contracts: path.resolve(__dirname, "../contracts"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: process.env["VITE_BACKEND_URL"] ?? "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
