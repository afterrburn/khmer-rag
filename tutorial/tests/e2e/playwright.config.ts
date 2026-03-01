import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: ".",
  timeout: 60_000,
  retries: 0,
  use: {
    baseURL: "http://localhost:5173",
    headless: true,
  },
  webServer: [
    {
      command: "cd ../../backend && uvicorn main:app --port 8001",
      port: 8001,
      reuseExistingServer: true,
      timeout: 30_000,
    },
    {
      command: "cd ../../frontend && npm run dev",
      port: 5173,
      reuseExistingServer: true,
      timeout: 15_000,
    },
  ],
});
