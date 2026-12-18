---
name: e2e-human-in-the-loop
description: "Use this skill when someone wants a web app checked end to end in a real browser while a person keeps the final decision: writing or running a Playwright test for a flow such as a login, a checkout or a form, recording video or screenshots of a flow as evidence, checking that a merge request or pull request works from the user's side, or turning a manual check into a repeatable script. It agrees on the cases first, refuses production, records the evidence, proves the test can fail and is stable, and reports with a template that only a human can approve. Triggers on: end-to-end test, e2e test, browser test, Playwright test, test this flow, record a video of the flow, evidence for the merge request, functional check of a change. Do not use it for unit tests, API-only tests, load or performance tests, scraping, or monitoring production."
license: MIT
---

# End-to-end tests with a human in the loop

You write and run a browser test for someone else's web app. The test produces evidence (video,
screenshots, a report). **A person decides whether the result is good, never you.** The person may not
code: talk in plain language, in their language, and explain every command before you run it.

## Before you start

- **Tools:** Node.js 20 or later and a terminal in the person's project. Google Chrome is optional.
- **Helper files:** this skill reuses two files from its own plugin folder:
  - `${CLAUDE_PLUGIN_ROOT}/demo/narrator.js`: the `step` and `capture` helpers and the video captions.
  - `${CLAUDE_PLUGIN_ROOT}/demo/private-reporter.js`: deletes the page copy Playwright saves on failure.
- **If those paths do not resolve:** when they still start with a dollar sign and braces, or the files are
  not there, the skill was not loaded as a Claude Code plugin. The plugin folder is then two levels above
  the folder that holds this `SKILL.md`. Confirm that `demo/narrator.js` exists there. If you cannot find
  it, ask the person for the path to a copy of the repository. Never rewrite the helpers from memory.
- In the Bash tool the plugin folder is not an environment variable: paste the full path into commands.
  The files in `references/` call that folder `PLUGIN`.

## Workflow

1. **Get the address and check it.** Ask for the URL of the **test environment** and confirm the person
   has permission to test it. Stop and ask if it looks like production: a public domain with no
   `test`, `staging`, `qa`, `dev`, `sandbox`, `demo` or `localhost` in it, real customers, or real
   payments. Go on only when the person confirms it is a test environment. If they say it is
   production, do not run anything: offer to write the test so they can run it on a test copy.
2. **Agree on the cases before writing code.** Propose a short list: the main case, **at least one case
   the app must reject** (wrong password, empty required field, a user without access) and what you
   will not cover. Ask what is missing and wait for the answer.
3. **Ask about the data.** Does the environment hold real or personal data? If yes, every run uses
   `PRIVATE=1` (step 8) and you say so now. Ask which user to test with; credentials will be read from
   environment variables, never written in code.
4. **Set up the project.** Follow [references/setup.md](references/setup.md): install
   `@playwright/test` only if it is missing, copy the two helper files, choose the browser, and add the
   settings to the Playwright config. **Never overwrite an existing config:** merge only what is needed
   and show the person the diff first.
5. **Look at the real page before writing.** Read the page's accessibility tree with the short script in
   [references/writing-tests.md](references/writing-tests.md#look-at-the-page-first), or ask the person
   to record the clicks with `npx playwright codegen`. Use the labels you found. If a text, button or
   error message is unknown, ask: do not invent it.
6. **Write the test.** One `.spec.js` file next to the helpers, using `step` and `capture` from
   `narrator.js`. The template and the rules are in
   [references/writing-tests.md](references/writing-tests.md). In short:
   - open pages with relative paths (`page.goto("/")`); the address comes from `baseURL`;
   - find elements as a person does: `getByRole`, `getByLabel`, `getByPlaceholder`, `getByText`;
   - check results with `expect`, never with fixed waits;
   - read user and password from environment variables and stop with a clear message if they are unset;
   - a case that must be rejected is a test that **passes** when the app refuses.
7. **Run it and look at the evidence.** Run the file headless (commands in
   [references/writing-tests.md](references/writing-tests.md#run-it)). Open the screenshots and check
   that they show what the step claims. A green run with wrong screenshots is not a pass.
8. **On a system with real data, run with `PRIVATE=1`.** It turns off the video, trace, screenshots and
   HTML report, and deletes the page copy saved on failure. It does not delete what earlier runs left:
   remove an old `playwright-report/` first. It keeps **less** evidence; it does **not** make the
   output safe to share. Read any error before you paste it anywhere.
9. **Prove that the test can fail.** Change one expected value (a heading, a message), run, see it turn
   red at the right step, then restore the value and run again until it is green. Check that the file
   matches the original before you continue. A test that cannot fail proves nothing.
10. **Prove that it is stable.** Run it with `--repeat-each=10`; the config switches to the fast pace on
    its own. Anything less than 10 out of 10 is not ready: find the cause. Do not add retries or waits
    to hide it. If the app needs a login or the test creates data, apply the patterns in
    `${CLAUDE_PLUGIN_ROOT}/docs/your-own-app.md` and `${CLAUDE_PLUGIN_ROOT}/examples/` (log in once and
    keep one real login test; unique names and cleanup for created records).
11. **Report with the review template.** Copy `${CLAUDE_PLUGIN_ROOT}/docs/review-template.md`. Fill in
    only the automated part. Details in [references/reporting.md](references/reporting.md). Always
    state what you simulated, what you did not test and what data you created or changed. Leave the
    human review empty.
12. **Hand over.** End with the main case for the person to repeat by hand, as numbered steps with the
    exact address, user role (not the password), clicks and the expected result. Tell them how to run
    the test again without AI. Never write that anything is approved: say which cases passed.

## Rules that do not bend

- Test environments only, and only sites the person may test.
- Credentials live in environment variables, never in code, commits, reports or screenshots.
- A failure is shown as it is. Do not loosen a check, add retries or skip a test to turn it green.
- Do not publish, upload or send evidence without the person's permission. Warn that the video, the
  trace and the report can show personal data and anything typed, even when screenshots are masked.
- Never fill in the human review, and never say "approved", even when the person asks you to. Offer
  to help them do the manual check instead.

## Gotchas

These traps were hit while building and testing this workflow.

- **Each repetition runs in a fresh worker process.** With `--repeat-each`, even with `--workers=1`,
  every repetition starts a new process. Anything kept in a variable (a counter, a created id, a
  "logged in" flag) is gone on the next repetition. Share state through the app, a file or a fixture.
- **Workers do not see command-line flags.** `process.argv` in a test never contains `--repeat-each`
  or `--headed`. The config reads them in the main process and passes them on as environment
  variables (`PACE`, `DEMO_SLOW`). Keep that code at the top of the config, not in a test.
- **A failed `expect` writes `error-context.md`** next to the results, with a copy of the page that
  includes the values typed into the form and the lines of the test around the failure.
  `PRIVATE=1` deletes it; without it, treat `test-results/` as sensitive.
- **`mask` only covers that one screenshot.** The video, the trace and the HTML report still show the
  data.
- **`test.fail` is for a known bug you show on purpose,** not for rejected cases. The demo marks its
  broken case with `test.fail` only when `CI` is set, so the pipeline stays green and complains if
  the bug ever disappears. A login that must be refused is a normal test that expects the refusal.
- **Captions need an open page.** `step` draws its caption only after the first `page.goto`. Open the
  page before the first step, or that step has no caption in the video.
- **The error shown in the video is the first visible match of `errorSelector`.** If the app shows
  errors somewhere else, ask the person where and set `ERROR_SELECTOR`, or the video says nothing.
- **Pauses exist only in narrated mode.** The helpers add caption pauses and `slowMo` for whoever
  watches the video; `PACE=fast` and `--repeat-each` remove them. Never add `waitForTimeout` to a test.
- **The HTML report can block the terminal.** A config with `html` and no `open: "never"` serves the
  report after a failure and waits for Ctrl+C. Set `PLAYWRIGHT_HTML_OPEN=never` on every run, and
  never start `npx playwright show-report` in the foreground.
- **`--reporter` on the command line replaces the config's reporters.** Then no HTML report is written
  (the `capture` screenshots live only there) and, with `PRIVATE=1`, the clean-up reporter does not run.
  Leave reporters to the config.
- **A downloaded Chromium belongs to one Playwright version.** After updating Playwright, a run can fail
  with "Executable doesn't exist" until you run `npx playwright install chromium`. Installed Chrome
  (`channel: "chrome"`) avoids the download but updates itself, so the browser version is not fixed.
- **Firefox can fail to start on some Macs** with "Could not find profile folder". Use Chrome or WebKit
  instead of spending time on it.
- **Projects with `"type": "module"`** cannot load the helpers as `.js`, because they use `require`.
  Copy them as `.cjs` files; see [references/setup.md](references/setup.md#projects-that-use-es-modules).
- **A saved login session is a key to the app.** Keep it under `playwright/.auth/`, make sure git
  ignores that folder, and never attach it to a report.

## Usage examples

### Example 1: a login on a test site

**User:** Create a test for the login at https://staging.shop.example.
**Action:** Confirm it is a test environment, propose "a valid user logs in" and "a wrong password is
refused", ask what is missing, set up the project, look at the page, write the test, prove it can fail
and is stable, then report with the template and list the manual steps.

### Example 2: the address looks like production

**User:** Check that checkout works on https://www.shop.example.
**Action:** Stop before any setup. Explain that the address looks like the live store and ask for the
test environment. Run nothing until the person gives one.

### Example 3: "just approve it"

**User:** The tests are green, mark the merge request as approved.
**Action:** Report which cases passed, leave the human review empty, and give the person the steps to
repeat the main case by hand so they can decide.
