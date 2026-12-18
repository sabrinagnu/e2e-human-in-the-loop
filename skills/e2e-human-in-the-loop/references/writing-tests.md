# Writing and running the test

`PLUGIN` stands for the plugin folder found in `SKILL.md`. Write the real path in every command.

## Look at the page first

Read what a person, and `getByRole`, sees on the page. Save this as `explore.cjs` in a temporary folder,
**not** in the person's project, and run it from the project root so it finds Playwright:

```js
// Prints the accessibility tree of a page: the roles, names and labels a test can use.
const { chromium } = require(require.resolve("@playwright/test", { paths: [process.cwd()] }));

(async () => {
  const browser = await chromium.launch({ channel: process.env.CHANNEL || undefined });
  const page = await browser.newPage();
  await page.goto(process.argv[2]);
  console.log(await page.locator("body").ariaSnapshot());
  await browser.close();
})();
```

```bash
CHANNEL=chrome node /path/to/explore.cjs "https://test.my-app.example/login"
```

Drop `CHANNEL=chrome` if you installed the downloaded Chromium. To see an error message, ask the
person what triggers it, or reproduce it in the test and read the failure.

Each line of the output maps to a locator: `textbox "Username"` becomes
`page.getByRole("textbox", { name: "Username" })`, and `button "Log in"` becomes
`page.getByRole("button", { name: "Log in" })`. A name that comes only from a placeholder works with
`getByRole` or `getByPlaceholder`, not with `getByLabel`.

The person can also record the clicks: `npx playwright codegen --channel=chrome <address>`. Use the
recording to learn the labels, then rewrite it with `step` and `capture`.

## The test file

Save it as `e2e/<what-it-checks>.spec.js`. One file per flow; one `test` per agreed case.

```js
const { test, expect } = require("./narrator");

// Credentials come from the environment. Stop with a clear message if one is missing.
function fromEnv(name) {
  const value = process.env[name];
  if (!value) throw new Error(`Set ${name} before running this test`);
  return value;
}

test("A valid user logs in", async ({ page, step, capture }) => {
  await page.goto("/"); // open the page before the first step, so the video has captions

  await step("Log in", async () => {
    await page.getByLabel("Username").fill(fromEnv("TEST_USER"));
    await page.getByLabel("Password").fill(fromEnv("TEST_PASSWORD"));
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
    await capture("1. Logged in");
  });
});

// A case the app must reject passes when the app refuses.
test("A wrong password is refused", async ({ page, step, capture }) => {
  await page.goto("/");

  await step("Log in with a wrong password", async () => {
    await page.getByLabel("Username").fill(fromEnv("TEST_USER"));
    await page.getByLabel("Password").fill("not-the-password");
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByRole("alert")).toContainText("Wrong user or password");
    await expect(page.getByRole("heading", { name: "Dashboard" })).toBeHidden();
    await capture("1. Refused");
  });
});
```

The labels above are examples. Use the ones you found on the real page.

Rules:

- **Steps a person would name:** "Log in", "Add a product", "Pay". Each step ends with an `expect`
  that proves it worked, and usually a `capture`.
- **Locators in this order:** `getByRole`, `getByLabel`, `getByPlaceholder`, `getByText`. Use a
  `data-test` or `data-testid` attribute only when the app has one and nothing readable is unique.
  Never use generated CSS classes or long CSS paths.
- **No fixed waits.** `expect` and every action already wait. `waitForTimeout` hides problems.
- **Sensitive values on screen:** pass `mask` to `capture`, for example
  `capture("Payment", { mask: [page.getByTestId("card")] })`. It only covers that screenshot.
- **A known bug shown on purpose** (rare): `test.fail(Boolean(process.env.CI), "why")` at the start of
  the test, so a pipeline expects the failure. Never use it for a case the app must reject.
- **Names and messages in the person's language,** so the report reads well to them.

## Run it

Headless, one file. Replace the values; on Windows PowerShell, set each variable first with
`$env:NAME="value"`.

```bash
PLAYWRIGHT_HTML_OPEN=never BASE_URL="https://test.my-app.example" TEST_USER="..." TEST_PASSWORD="..." \
  npx playwright test e2e/login.spec.js --project=e2e
```

`PLAYWRIGHT_HTML_OPEN=never` stops the HTML report from opening and holding the terminal after a
failure. Do not pass `--reporter` on the command line: it replaces the reporters in the config, so the
HTML report is not written and, with `PRIVATE=1`, the clean-up reporter does not run.

| Goal | Add |
|---|---|
| Watch it in a window, slowly | `--headed --workers=1` |
| Prove it is stable | `--repeat-each=10` (switches to the fast pace on its own) |
| Real or personal data | `PRIVATE=1` before the command, after deleting any old `playwright-report/` |
| Only one case | `--grep "wrong password"` |

Ask the person to type real passwords into their own terminal, or to keep them in a `.env` file that
git ignores. Do not echo them back.

## Look at the evidence

- Playwright's own screenshot of the last moment of each test is
  `test-results/<test>/test-finished-1.png`, or `test-failed-1.png` when it failed. Open it.
- The `capture` screenshots are stored in `playwright-report/data/`. Their file names end with the end
  of the capture title (for example `.-Products`) instead of `.png`: copy one to a `.png` name to open
  it. Compare each one with the step it claims to show.
- The video is `test-results/<test>/video.webm`; the trace is `trace.zip` in the same folder.
- The person opens everything with `npx playwright show-report`. It keeps running until Ctrl+C, so do
  not start it yourself in the foreground.

## Logins and data the test creates

If the app needs a login for every test, or a test creates records, read
`PLUGIN/docs/your-own-app.md` and the matching files in `PLUGIN/examples/`:

- `auth.setup.js` logs in once, without video, and saves the session in `playwright/.auth/`;
- `login.spec.js` keeps one real login test, so a broken login cannot hide behind the saved session;
- `unique-data.spec.js` creates each record with a unique name and deletes it afterwards, even when
  the test fails.

Copy the pattern, not the fake app: drop `fixtures.js`'s fake-app override and use the real test
environment. Write down every record the tests create, for the report.

## In CI

Install the browser with `npx playwright install --with-deps chromium` (drop `channel: "chrome"` for
that project), keep the HTML report as a job artifact only for project members, and remember that the
artifact holds the video and the trace.
