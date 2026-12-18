# Setting up the person's project

Work from the root of the person's project. Explain each step before you run it. Paths below use
`PLUGIN` for the plugin folder found in the "Before you start" section of `SKILL.md`; write the real
path in every command.

## 1. Look before you change anything

Check, and tell the person what you found:

```bash
find . -maxdepth 1 \( -name package.json -o -name 'playwright.config.*' \)
npm ls @playwright/test 2>/dev/null | grep playwright
grep -n '"type"' package.json 2>/dev/null
```

`find` is used instead of `ls playwright.config.*` because some shells (zsh, the default on macOS)
stop with "no matches found" when nothing matches.

| You find | What it means |
|---|---|
| No `package.json` | Not a Node project yet. Ask before creating one with `npm init -y` |
| `@playwright/test` listed | Already installed: do not install or upgrade it without asking |
| A `playwright.config.*` file | **Do not replace it.** Merge, as in [section 5](#5-merge-into-an-existing-config) |
| `"type": "module"` | Use `.cjs` helper files, as in [ES modules](#projects-that-use-es-modules). `"commonjs"` or no `type` needs nothing |
| A `playwright.config.ts` | Same merge, in TypeScript, as in [TypeScript](#typescript-configs) |

Pick the folder for the tests: `e2e/` unless it exists and belongs to something else (another test
tool, for example). Then ask for another name. The rest of this page says `e2e/`.

## 2. Install Playwright, only if it is missing

```bash
npm install --save-dev @playwright/test
```

Do not use `npm init playwright`: it adds example files and its own config.

## 3. Choose the browser

| Option | Command | Good for |
|---|---|---|
| Installed Google Chrome | `npx playwright install ffmpeg` | Quick start on the person's machine. Chrome updates itself, so the version is not fixed |
| Chromium downloaded by Playwright | `npx playwright install chromium` | A browser version fixed by `package-lock.json`. Use it in CI with `--with-deps` |

`ffmpeg` is what records the video. Run the matching command once. In the config, installed Chrome
is `channel: "chrome"`; the downloaded Chromium is the same project without `channel`.

## 4. Copy the helpers

```bash
mkdir -p e2e
cp "PLUGIN/demo/narrator.js" "PLUGIN/demo/private-reporter.js" e2e/
```

Add one comment line at the top of each copy so the next person knows where it came from:

```js
// Copied from the e2e-human-in-the-loop project (MIT license). Update it from there, not by hand.
```

Do not change anything else in them. Add these lines to `.gitignore` if they are missing:

```text
test-results/
playwright-report/
playwright/.auth/
.env
```

## 5. Merge into an existing config

Change as little as possible, and **show the person the diff before saving**. The safest shape adds
one new project, so their existing tests keep their own settings:

1. At the very top, after the `require` or `import` lines, add the pace and privacy switches:

   ```js
   // Repeating a test does not need the narrated pace. Workers do not receive the arguments,
   // so the choice travels in the environment.
   if (process.argv.some((arg) => arg.startsWith("--repeat-each"))) process.env.PACE ??= "fast";
   if (process.argv.includes("--headed")) process.env.DEMO_SLOW = "1";
   // PRIVATE=1 keeps less evidence: no video, trace, screenshots or HTML report.
   const isPrivate = process.env.PRIVATE === "1";
   if (isPrivate) process.env.PLAYWRIGHT_NO_COPY_PROMPT = "1";
   const fast = process.env.PACE === "fast";
   ```

2. Wrap their `reporter` value, whatever it is, so `PRIVATE=1` replaces it:

   ```js
   reporter: isPrivate ? [["list"], ["./e2e/private-reporter.js"]] : THEIR_CURRENT_VALUE,
   ```

   If they had no `reporter`, use `[["list"], ["html", { open: "never" }]]` as the second branch.

3. Add one project to their `projects` array (create the array if there is none):

   ```js
   {
     name: "e2e",
     testDir: "./e2e",
     use: {
       ...devices["Desktop Chrome"],
       channel: "chrome", // remove this line to use the Chromium downloaded by Playwright
       viewport: { width: 1280, height: 800 },
       baseURL: process.env.BASE_URL || "THE_TEST_URL",
       errorSelector: process.env.ERROR_SELECTOR || '[role="alert"]',
       video: isPrivate ? "off" : { mode: "on", size: { width: 1280, height: 800 } },
       screenshot: isPrivate ? "off" : "on",
       trace: isPrivate ? "off" : "on",
       launchOptions: { slowMo: fast ? 0 : process.env.DEMO_SLOW ? 700 : 300 },
     },
   },
   ```

4. If their top-level `testDir` contains `e2e/`, their other projects will also pick up the new tests.
   Add `testIgnore: /e2e\//` to those projects, or keep `e2e/` outside their `testDir`.
5. Run their existing tests once, or at least `npx playwright test --list`, to show that nothing of
   theirs changed.

Never remove or reorder their settings. If a setting of theirs conflicts with one of these, ask.

## 6. A new config

Only when there is no Playwright config at all. Save it as `playwright.config.js`:

```js
// Settings for the end-to-end tests in e2e/.
const { defineConfig, devices } = require("@playwright/test");

// Repeating a test does not need the narrated pace. Workers do not receive the arguments,
// so the choice travels in the environment.
if (process.argv.some((arg) => arg.startsWith("--repeat-each"))) process.env.PACE ??= "fast";
if (process.argv.includes("--headed")) process.env.DEMO_SLOW = "1";

// PRIVATE=1 keeps less evidence: no video, trace, screenshots or HTML report.
// Errors in the terminal can still show data from the page.
const isPrivate = process.env.PRIVATE === "1";
if (isPrivate) process.env.PLAYWRIGHT_NO_COPY_PROMPT = "1";

const fast = process.env.PACE === "fast";
const viewport = { width: 1280, height: 800 };

module.exports = defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  expect: { timeout: 5_000 },
  reporter: isPrivate
    ? [["list"], ["./e2e/private-reporter.js"]]
    : [["list"], ["html", { open: "never" }]],
  use: {
    // The test environment. Never production.
    baseURL: process.env.BASE_URL || "THE_TEST_URL",
    // Where the app shows its errors; the video names the first visible one when a test fails.
    errorSelector: process.env.ERROR_SELECTOR || '[role="alert"]',
    video: isPrivate ? "off" : { mode: "on", size: viewport },
    screenshot: isPrivate ? "off" : "on",
    trace: isPrivate ? "off" : "on",
    launchOptions: { slowMo: fast ? 0 : process.env.DEMO_SLOW ? 700 : 300 },
  },
  projects: [
    // Remove `channel` to use the Chromium downloaded by Playwright.
    { name: "e2e", use: { ...devices["Desktop Chrome"], channel: "chrome", viewport } },
  ],
});
```

Replace `THE_TEST_URL` with the address the person gave, and `[role="alert"]` with where the app
shows its errors if you know it.

## Projects that use ES modules

With `"type": "module"` in `package.json`, a `.js` file cannot use `require`. Then:

1. Copy the helpers as `e2e/narrator.cjs` and `e2e/private-reporter.cjs`.
2. Point the reporter at `./e2e/private-reporter.cjs`.
3. In the test, import the helpers with `import narrator from "./narrator.cjs";` and
   `const { test, expect } = narrator;`.
4. If you write a new config, use `import { defineConfig, devices } from "@playwright/test";` and
   `export default defineConfig({ ... })` instead of `require` and `module.exports`.

## TypeScript configs

The same lines work in `playwright.config.ts`. `errorSelector` is an option of the helpers, so tell
TypeScript about it: `defineConfig<{ errorSelector: string }>({ ... })`. Tests can stay in `.spec.js`
or become `.spec.ts`; Playwright runs both.
