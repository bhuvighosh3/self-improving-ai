/**
 * Playwright end-to-end tests for the deployed copilot.
 * Runs 10 questions against the live Cloud Run deployment.
 *
 * Usage:
 *   npx playwright test tests/test_deployed_copilot.mjs --headed
 *
 * The first run opens a browser for IAP authentication.
 * Auth state is saved to /tmp/playwright-auth.json for reuse.
 */

import { test, expect } from "@playwright/test";
import fs from "fs";

const BASE_URL =
  "https://self-improving-ai-git-470264573612.europe-west1.run.app";
const AUTH_FILE = "/tmp/playwright-auth.json";

const TEST_QUESTIONS = [
  {
    id: "Q1",
    question: "When is my next meeting with Garcia?",
    client_id: "CLI-001",
    expected_tools: ["get_upcoming_events"],
    description: "Simple calendar lookup",
  },
  {
    id: "Q2",
    question: "Show me any recent emails from the Thompson family",
    client_id: "CLI-002",
    expected_tools: ["get_recent_emails"],
    description: "Simple email lookup",
  },
  {
    id: "Q3",
    question: "What is Garcia's risk tolerance and investment goals?",
    client_id: "CLI-001",
    expected_tools: ["get_client_info"],
    description: "Client profile lookup",
  },
  {
    id: "Q4",
    question: "What is a Roth IRA and how does it differ from a traditional IRA?",
    client_id: "CLI-001",
    expected_tools: [],
    description: "Domain knowledge - no tools needed",
  },
  {
    id: "Q5",
    question: "Show me Garcia's current holdings",
    client_id: "CLI-001",
    expected_tools: ["get_client_holdings"],
    description: "Holdings lookup",
  },
  {
    id: "Q6",
    question:
      "What are the latest CRM notes for the Thompson family?",
    client_id: "CLI-002",
    expected_tools: ["get_crm_summary"],
    description: "CRM summary lookup",
  },
  {
    id: "Q7",
    question:
      "Show me Garcia's holdings and any upcoming meetings with them",
    client_id: "CLI-001",
    expected_tools: ["get_client_holdings", "get_upcoming_events"],
    description: "Multi-tool: holdings + calendar",
  },
  {
    id: "Q8",
    question: "Prepare a meeting brief for Garcia",
    client_id: "CLI-001",
    expected_tools: ["transfer_to_agent"],
    description: "Sub-agent delegation to briefing agent",
  },
  {
    id: "Q9",
    question: "What's the risk profile of Garcia's portfolio?",
    client_id: "CLI-001",
    expected_tools: ["transfer_to_agent"],
    description: "Sub-agent delegation to portfolio agent",
  },
  {
    id: "Q10",
    question: "Explain tax-loss harvesting and when it makes sense",
    client_id: "CLI-001",
    expected_tools: [],
    description: "Domain knowledge - no tools needed",
  },
];

// Authenticate once and save state
test.describe("Deployed Copilot Tests", () => {
  test.setTimeout(180_000); // 3 min per test for LLM responses

  test.beforeAll(async ({ browser }) => {
    if (!fs.existsSync(AUTH_FILE)) {
      console.log("No auth state found. Opening browser for IAP login...");
      const page = await browser.newPage();
      await page.goto(BASE_URL);
      // Wait for user to complete Google login
      await page.waitForURL(`${BASE_URL}/**`, { timeout: 120_000 });
      await page.context().storageState({ path: AUTH_FILE });
      console.log("Auth state saved.");
      await page.close();
    }
  });

  for (const q of TEST_QUESTIONS) {
    test(`${q.id}: ${q.description}`, async ({ browser }) => {
      const context = await browser.newContext({
        storageState: fs.existsSync(AUTH_FILE) ? AUTH_FILE : undefined,
      });
      const page = await context.newPage();

      // Navigate to the site first so cookies are sent with fetch
      await page.goto(BASE_URL, { waitUntil: "domcontentloaded", timeout: 30_000 });

      // Hit the chat API via fetch in the browser context (passes IAP cookies)
      const result = await page.evaluate(
        async ({ url, question, client_id, id }) => {
          const start = Date.now();
          const res = await fetch(`${url}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            credentials: "include",
            body: JSON.stringify({
              message: question,
              session_id: `playwright-${id}-${Date.now()}`,
              client_id: client_id,
            }),
          });
          const elapsed = Date.now() - start;
          if (!res.ok) {
            return { error: `HTTP ${res.status}: ${await res.text()}`, elapsed };
          }
          const data = await res.json();
          return { ...data, elapsed };
        },
        { url: BASE_URL, question: q.question, client_id: q.client_id, id: q.id }
      );

      // Print results
      const tools = (result.steps || []).map((s) => s.action);
      console.log(`\n${"=".repeat(60)}`);
      console.log(`${q.id}: ${q.description}`);
      console.log(`Question: ${q.question}`);
      console.log(`Expected tools: [${q.expected_tools.join(", ")}]`);
      console.log(`Actual tools:   [${tools.join(", ")}]`);
      console.log(`Time: ${result.elapsed}ms`);
      console.log(`Response: ${(result.response || result.error || "").slice(0, 200)}`);
      console.log("=".repeat(60));

      // Assertions
      expect(result.error).toBeUndefined();
      expect(result.response).toBeTruthy();
      expect(result.elapsed).toBeLessThan(120_000);

      await context.close();
    });
  }
});
