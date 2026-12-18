# End-to-end testing for web apps, with a human in the loop

**The AI runs the test and records the evidence. You decide if it is good.**

[Run the demo](#run-the-demo) ·
[Use it on your own app](#use-it-on-your-own-app-with-any-ai) ·
[Use it as a skill](#use-it-as-a-skill) ·
[From AI to a deterministic run](#from-ai-to-a-deterministic-run) ·
[Playwright vs Cypress, Selenium and Puppeteer](#why-playwright)

## The idea in 4 steps

1. **You say what to test.** For example: "a customer can place an order".
2. **The AI runs it in a real browser** and records a video, screenshots and the result.
3. **You watch the evidence and repeat the main case by hand.**
4. **You approve or reject.** Never the AI.

See a [complete example](docs/example-review.md), from the request to the decision.

This is what step 2 gives you. The store has a bug, and the test catches it:

![The test catches a bug and shows it in the video](docs/img/failure.gif)

## Run the demo

You need [Node.js](https://nodejs.org) 20 or later and Google Chrome.

**1. Download it.** On this page, use the **Code** button to clone it or download the ZIP. Then open a
terminal in that folder.

**2. Install it** (only once):

```bash
npm install
```

**3. Watch it run.** Chrome opens and places two orders on its own. Do not touch it:

```bash
npm run demo:watch
```

**4. See the evidence:** steps, screenshots and video of each test. Press Ctrl+C to close it:

```bash
npm run report
```

**You will see one green test and one red test. That is expected.** Both place the same order on
[saucedemo.com](https://www.saucedemo.com), a public practice store:

| Case | Result | Why |
|---|---|---|
| The store works | ✅ Passes | Checkout reaches the end |
| The store has a bug | ❌ Fails on purpose | The last name lands in the first name field, so the store refuses to continue |

### Headless or visible?

**Headless** means the browser runs without a window: same clicks, same video, nothing on your screen.
Playwright does this by default, and it is how tests run on a server.

- `npm run demo` runs headless.
- `npm run demo:watch` opens the browser so you can follow along.

## Use it on your own app, with any AI

**If your AI works in the terminal** (Claude Code, Codex, Gemini CLI or another), open it in this
folder and ask, for example:

> Create a test for the login at https://my-test-site.com

The instructions it needs are in [`AGENTS.md`](AGENTS.md).

### Point it at your app

These settings adapt it without touching the code:

| Setting | What it changes | Example |
|---|---|---|
| `BASE_URL` | The site the tests open | `BASE_URL=https://test.my-app.com` |
| `ERROR_SELECTOR` | Where your app shows its errors, so the video can say why a test failed | `ERROR_SELECTOR=".alert-danger"` |
| `PACE=fast` | Removes the pauses meant for whoever watches the video | `PACE=fast npm run demo` |
| `PRIVATE=1` | Keeps less evidence, for private systems ([see below](#before-you-test-your-own-app)) | `PRIVATE=1 npm run demo` |

On Mac or Linux, put them before the command: `BASE_URL=https://test.my-app.com npm run demo`.
On Windows (PowerShell), set them first: `$env:BASE_URL="https://test.my-app.com"`.

By default `ERROR_SELECTOR` finds `[data-test="error"]` and any element with `role="alert"`.
**Never set `BASE_URL` to production.**

**Need to log in, or your tests create data?** See [Testing your own app](docs/your-own-app.md): log in
once and reuse the session, and leave no data behind. Its examples run without a server.

**If you use a web chat** (ChatGPT, Gemini, Claude or another), copy the text in
[`docs/prompt.md`](docs/prompt.md), fill in the blanks and save the answer in `demo/`.

We tried that text in December 2026 with Codex (OpenAI) and Antigravity (Google), without giving them
access to this repository. Both proposed the cases and asked questions before writing code, and both
tests ran without changes: they passed when they should and failed when they should.

## Use it as a skill

The same workflow comes as a skill, so your AI can use it **inside your own project**, without
opening this folder. It agrees on the cases with you, refuses production, adds Playwright to your
project without replacing your settings, records the evidence and fills in only the automated part of
the review.

**With Claude Code,** add this repository as a plugin marketplace and install the plugin. Type these
in a Claude Code session, replacing `<this-repo-url>` with the address of this repository:

```text
/plugin marketplace add <this-repo-url>
/plugin install e2e-human-in-the-loop@e2e-human-in-the-loop
```

Then open Claude Code in your project and ask, for example:

> Create an end-to-end test for the login at https://test.my-app.com

The skill is in [`skills/e2e-human-in-the-loop/`](skills/e2e-human-in-the-loop/SKILL.md). It copies
two small files from [`demo/`](demo) into your project; your project does not depend on this one
afterwards.

**With another AI,** open it in this folder so it reads [`AGENTS.md`](AGENTS.md), or paste
[`docs/prompt.md`](docs/prompt.md) into a web chat. If your AI can load skills from a folder, point
it at `skills/e2e-human-in-the-loop/` inside a copy of this repository.

## From AI to a deterministic run

> The AI helps you discover what to test. The script saves you from having to discover it again.

**Use the AI to write the test, not to run it every time.** Ask an AI to "check the checkout" ten times
and it may take ten different paths. The script it wrote takes the same steps every time, without AI,
tokens or waiting.

| Stage | Who | What you get |
|---|---|---|
| 1. Explore | AI + human | The cases that matter |
| 2. Write | AI | A script: `demo/checkout.spec.js` |
| 3. Review | **Human** | A script you trust, saved in the repository |
| 4. Repeat | No AI | The same steps on every change, on your machine or in CI |
| 5. Repair | AI + **human** | Only when the app changes or the test fails |

Before you trust a script, prove that it is stable. This runs the same test 10 times, without the
pauses meant for the video:

```bash
npm run demo:repeat
```

If it passes 9 out of 10, it is not ready. Find out why instead of running it again until it passes.

**What keeps a test deterministic:**

- **Known data.** Start every run from the same user and the same records.
- **Conditions, not timers.** Wait for what should appear on screen, never for a number of seconds.
- **No surprises from outside.** Replace payments, emails or other services with
  [fixed responses](https://playwright.dev/docs/mock), and [set the clock](https://playwright.dev/docs/clock)
  if dates matter. Say so in the review.
- **The same versions.** `package-lock.json` fixes the Playwright version. This demo uses the Chrome
  you have installed, which updates itself; for a fixed browser, use the one Playwright downloads.

The script is deterministic; your app and the network may not be. That is why a failure needs a person
to look at it.

## Before you test your own app

- Use a **test environment**, not production, and only sites you have permission to test.
- Keep passwords out of the scripts: pass them as environment variables.
- **Review the evidence before you share it.** The video, the trace and the report can show personal
  data and passwords, even if you masked them in the screenshots.
- **For a private system, keep less evidence:** `PRIVATE=1 npm run demo` turns off the video, the
  trace, the screenshots and the HTML report, and deletes the copy of the page Playwright saves when a
  test fails. You only get the result in the terminal. It is not a guarantee: an error message can
  still show data from the page, so read it before you paste it anywhere.
- **In a public pipeline,** anyone can download the job artifacts unless you limit them.
  [`.gitlab-ci.yml`](.gitlab-ci.yml) limits them to project members with `access: developer`.

## Why keep a human in the loop?

A green test means that *what someone chose to check* passed, not that everything works. If the AI
picks the cases, runs them and writes the result, nobody independent has looked.

| | AI | Human |
|---|---|---|
| Decide which cases matter | | ✅ |
| Write the script, run it and gather the evidence | ✅ | |
| State what was simulated and what could not be tested | ✅ | |
| Repeat the main case by hand | | ✅ |
| Try something that is not on the list | | ✅ |
| Approve or reject | | ✅ |

When you document the result, keep the two apart. Copy the [review template](docs/review-template.md):
the AI fills in the automated checks, and a person fills in the human review after doing it.

## Why Playwright?

| | Playwright | Cypress | Selenium | Puppeteer |
|---|---|---|---|---|
| Languages | JavaScript, TypeScript, Python, Java, .NET | JavaScript, TypeScript | Java, Python, C#, Ruby, JavaScript, Kotlin | JavaScript, TypeScript |
| Browsers | Chromium, Firefox, WebKit | Chrome family, Firefox; WebKit is experimental | Chrome, Firefox, Edge, Safari | Chrome, Firefox |
| Waits for the page on its own | Yes | Yes | Needs to be set up | Yes, with locators |
| Reports pass or fail | Built in¹ | Built in | With another tool | With another tool |
| Video | Built in | Built in, off by default | With Selenium Grid on Docker | With your own code |

¹ In JavaScript and TypeScript. Other languages rely on tools such as pytest, JUnit or NUnit.

**What stands out in practice:** everything comes together, and the **trace** in the report lets you
step through the test and see what the page looked like at each moment.

**When to choose something else:** your team already has a healthy Cypress or Selenium suite, you
need Ruby, or you have to test the real Safari and not just its engine.

Sources: official documentation for [Playwright](https://playwright.dev/docs/intro),
[Cypress](https://docs.cypress.io/app/references/launching-browsers),
[Selenium](https://www.selenium.dev/documentation/) and [Puppeteer](https://pptr.dev/faq),
checked in December 2026.

## All the commands

| Command | What it does |
|---|---|
| `npm run demo:watch` | Runs slowly in a visible browser |
| `npm run demo:repeat` | Runs the passing case 10 times, at the fast pace, to prove it is stable |
| `npm run demo` | Runs without a window (*headless*) |
| `npm run report` | Opens the report with steps, screenshots, video and trace |
| `npm run record` | Opens the store and writes the script while you click |
| `npm run browsers` | Downloads WebKit, the engine behind Safari (once) |
| `npm run demo:browsers` | Runs the demo in Chrome and WebKit |
| `npm run examples` | Runs the examples for your own app: saved session and data cleanup |

## Troubleshooting

| What you see | What to do |
|---|---|
| One test fails | It is expected: the second case fails on purpose |
| `Chromium distribution 'chrome' is not found` | Install Google Chrome, or run `npx playwright install chrome` |
| `npm: command not found` | Install [Node.js](https://nodejs.org) and open a new terminal |
| WebKit does not start | Run `npm run browsers` once |
| The terminal stays busy after `npm run report` | The report is being served. Press Ctrl+C to stop it |

## What is in here

| Path | What it is |
|---|---|
| `demo/checkout.spec.js` | The example test |
| `demo/private-reporter.js` | Deletes the copy of the page saved on failure, with `PRIVATE=1` |
| `demo/narrator.js` | The captions that narrate the video, and the `step` and `capture` helpers |
| `playwright.config.js` | Address, browsers, pace, video, screenshots and trace |
| `AGENTS.md` | Instructions for the AI; `CLAUDE.md` and `GEMINI.md` are generated from it |
| `examples/` | Examples for your own app, against a fake app that needs no server |
| `docs/your-own-app.md` | How to log in once and leave no data behind |
| `docs/prompt.md` | Text to paste into a web chat |
| `docs/example-review.md` | A complete example, from the request to the decision |
| `docs/review-template.md` | The report to copy into your merge request |
| `skills/e2e-human-in-the-loop/` | The skill: the workflow for an AI working in your own project, with its evals |
| `.claude-plugin/` | Lets Claude Code install this repository as a plugin |
| `plugin.json` | Name and version for other tools that read plugins |
| `tests/`, `scripts/`, `.githooks/` | Quality gates for this repository |

## Contributing

Improvements are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](LICENSE).
