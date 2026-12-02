import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  testMatch: "test_deployed_copilot.mjs",
  timeout: 180_000,
  use: {
    baseURL: "https://self-improving-ai-git-470264573612.europe-west1.run.app",
    headless: false,
  },
});
