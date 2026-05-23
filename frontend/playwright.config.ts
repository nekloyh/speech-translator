import { defineConfig } from "@playwright/test";
import path from "path";

const BACKEND_PORT = 8765;
const FRONTEND_PORT = 5174;

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  use: {
    baseURL: `http://localhost:${FRONTEND_PORT}`,
  },
  webServer: [
    {
      command: [
        "uv", "run", "--package", "speech-translator-api",
        "uvicorn", "speech_translator_api.main:app",
        "--host", "0.0.0.0",
        `--port`, `${BACKEND_PORT}`,
      ].join(" "),
      cwd: path.resolve(__dirname, ".."),
      port: BACKEND_PORT,
      env: {
        ASR_PROVIDER: "fake",
        MT_PROVIDER: "fake",
        TTS_PROVIDER: "fake",
        CORS_ALLOWED_ORIGINS: `http://localhost:${FRONTEND_PORT}`,
      },
      reuseExistingServer: false,
    },
    {
      command: `npx vite --port ${FRONTEND_PORT}`,
      cwd: __dirname,
      port: FRONTEND_PORT,
      env: {
        VITE_BACKEND_URL: `http://localhost:${BACKEND_PORT}`,
      },
      reuseExistingServer: false,
    },
  ],
});
