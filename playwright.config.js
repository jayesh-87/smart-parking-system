import { defineConfig } from "@playwright/test";
import os from "node:os";
import path from "node:path";

const port = 8765;
const databasePath = path.join(
  os.tmpdir(),
  `smart-parking-playwright-${process.pid}.db`,
);
process.env.PLAYWRIGHT_DATABASE_PATH = databasePath;

export default defineConfig({
  testDir: "./tests",
  testMatch: "**/*.spec.js",
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    browserName: "chromium",
    headless: true,
  },
  webServer: {
    command: "./run.sh",
    url: `http://127.0.0.1:${port}/login.html`,
    env: {
      API_PORT: String(port),
      DATABASE_URL: `sqlite:///${databasePath}`,
    },
    reuseExistingServer: false,
    timeout: 120_000,
  },
  globalTeardown: "./tests/global-teardown.js",
});
