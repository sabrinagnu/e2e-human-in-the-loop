const { defineConfig, devices } = require("@playwright/test");

// With a visible browser the demo runs slowly, so people can follow the clicks.
// Kept in the environment because the worker processes do not receive the arguments.
if (process.argv.includes("--headed")) process.env.DEMO_SLOW = "1";

const viewport = { width: 1280, height: 800 };

module.exports = defineConfig({
  testDir: "./demo",
  timeout: 60_000,
  expect: { timeout: 3_000 },
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: "https://www.saucedemo.com",
    video: { mode: "on", size: viewport },
    screenshot: "on",
    trace: "on",
    launchOptions: { slowMo: process.env.DEMO_SLOW ? 700 : 300 },
  },
  projects: [
    { name: "chrome", use: { ...devices["Desktop Chrome"], channel: "chrome", viewport } },
    { name: "webkit", use: { ...devices["Desktop Safari"], viewport } },
  ],
});
