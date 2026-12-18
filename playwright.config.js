const { defineConfig, devices } = require("@playwright/test");

// The demo is narrated by default: captions and pauses make the video easy to follow.
// Repeating a test does not need that, so --repeat-each switches to the fast pace.
// Kept in the environment because the worker processes do not receive the arguments.
if (process.argv.some((arg) => arg.startsWith("--repeat-each"))) process.env.PACE ??= "fast";
if (process.argv.includes("--headed")) process.env.DEMO_SLOW = "1";

// PRIVATE=1 keeps less evidence: no video, trace, screenshots or HTML report.
// Errors in the terminal can still show data from the page.
const isPrivate = process.env.PRIVATE === "1";
if (isPrivate) process.env.PLAYWRIGHT_NO_COPY_PROMPT = "1";

const fast = process.env.PACE === "fast";
const viewport = { width: 1280, height: 800 };
const examples = { ...devices["Desktop Chrome"], channel: "chrome", viewport, baseURL: "http://app.test" };

module.exports = defineConfig({
  testDir: "./demo",
  timeout: 60_000,
  expect: { timeout: 3_000 },
  reporter: isPrivate
    ? [["list"], ["./demo/private-reporter.js"]]
    : [["list"], ["html", { open: "never" }]],
  use: {
    // Point the tests at another site without touching the code. Never at production.
    baseURL: process.env.BASE_URL || "https://www.saucedemo.com",
    // Where the page shows its error messages. When a test fails, the first visible
    // match is shown in the video.
    errorSelector: process.env.ERROR_SELECTOR || '[data-test="error"], [role="alert"]',
    video: isPrivate ? "off" : { mode: "on", size: viewport },
    screenshot: isPrivate ? "off" : "on",
    trace: isPrivate ? "off" : "on",
    launchOptions: { slowMo: fast ? 0 : process.env.DEMO_SLOW ? 700 : 300 },
  },
  projects: [
    { name: "chrome", use: { ...devices["Desktop Chrome"], channel: "chrome", viewport } },
    { name: "webkit", use: { ...devices["Desktop Safari"], viewport } },

    // Examples for your own app: see docs/your-own-app.md. They run against a fake app.
    {
      name: "setup",
      testDir: "./examples",
      testMatch: /.*\.setup\.js/,
      // Logging in puts a password on the screen: keep no recording of it.
      use: { ...examples, video: "off", trace: "off", screenshot: "off" },
    },
    {
      name: "examples",
      testDir: "./examples",
      dependencies: ["setup"],
      use: { ...examples, storageState: "playwright/.auth/user.json" },
    },
  ],
});
