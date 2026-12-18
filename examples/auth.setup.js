// Logs in once and saves the session. The other examples start already logged in.
// It runs without video, trace or screenshots: see playwright.config.js.
const { test, expect } = require("./fixtures");
const { PASSWORD } = require("./fake-app");

const SESSION_FILE = "playwright/.auth/user.json";

test("log in once and save the session", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Username").fill("tester");
  await page.getByLabel("Password").fill(process.env.APP_PASSWORD || PASSWORD);
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByRole("heading", { name: "Customers" })).toBeVisible();
  // This file holds a live session: it is ignored by git and never goes into the evidence.
  await page.context().storageState({ path: SESSION_FILE });
});

