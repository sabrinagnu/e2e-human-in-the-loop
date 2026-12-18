<!-- GENERATED from AGENTS.md — DO NOT EDIT BY HAND.
     Edit AGENTS.md and run: python3 scripts/sync_agent_context.py -->

# AGENTS.md — e2e-human-in-the-loop

Instructions for any AI working in this repository. This is the **only editable source**:
`CLAUDE.md` and `GEMINI.md` are generated with `python3 scripts/sync_agent_context.py`.

## What this is

A way to test web applications end to end: the AI runs the tests and gathers the evidence; a person
decides what to test, verifies it and approves. It includes a Playwright example to build on. The
person using it may not know how to code: explain things in plain language, in their language.

## Commands

| Command | What it does |
|---|---|
| `npm install` | Installs everything needed |
| `npm run demo` | Runs the demo without a window |
| `npm run demo:watch` | Runs the demo in a visible browser |
| `npm run examples` | Runs the examples for your own app (saved session, data cleanup) |
| `npx playwright test demo/<file>.spec.js --project=chrome` | Runs a single test file |
| `npm run report` | Opens the report; it stays up until Ctrl+C |

`npm run demo` ends with **1 passed and 1 failed on purpose**. Do not "fix" that failure.

## How to create a test

1. **Agree on the cases with the person before writing code.** Propose a short list that includes at
   least one case that must be rejected, and ask what is missing.
2. Create `demo/<name>.spec.js` using `step` and `capture` from `demo/narrator.js`. Follow
   `demo/checkout.spec.js`. Open pages with relative paths (`page.goto("/")`): the address comes
   from `BASE_URL`. If the app does not show errors with `role="alert"` or `data-test="error"`, ask
   the person where they appear and pass it in `ERROR_SELECTOR`.
3. Find elements the way a person does: `getByRole`, `getByLabel`, `getByPlaceholder`, `getByText`.
4. Check results with `expect`. Do not use fixed waits: Playwright already waits.
5. Run the test and look at the screenshots before you call it good.
6. Confirm that the test **can fail**: change an expected value, see it turn red, then restore it.
7. Prove that it is stable: run it with `--repeat-each=10`, which switches to the fast pace. If it
   fails even once, find the cause; do not add retries or waits to hide it.
8. Leave the script ready to run **without AI**. The same file must take the same steps every time.

If the app needs a login or the tests create data, follow `docs/your-own-app.md`: a `setup` project
that saves the session in `playwright/.auth/` (never commit it or attach it) and a fixture that creates
data with a unique name and deletes it afterwards. Keep one test that logs in for real.

## The skill

`skills/e2e-human-in-the-loop/` packages this workflow for an AI working in **another** project; it
copies `demo/narrator.js` and `demo/private-reporter.js` into that project. When you change how a test
is created, the helpers, the config or the review template, update the skill and its `references/` in
the same change, and keep `evals/evals.json` realistic: cases that should trigger the skill and cases
that should not. `.claude-plugin/` lets Claude Code install this repository as a plugin.

## Human in the loop

- **You run the tests; a person approves.** Never say something is approved: say which cases passed.
- Always report what you simulated, what you could not test, and any data you created or changed.
- If a test fails, show the real error. Do not loosen the check to make it pass.
- Finish with the main case the person should repeat by hand, with the exact steps.
- Report with `docs/review-template.md`. Leave the human review empty: only the person fills it in.

## Safety

- Work only in test environments. If the address looks like production, stop and ask.
- Credentials go in environment variables, never in code or in a commit.
- Mask personal data in screenshots with `mask`. The video, the trace and the report are not masked:
  warn the person before they share them.
- On a system with real or personal data, run with `PRIVATE=1`. It keeps less evidence; it does not
  make the output safe to share. Read errors before you paste them anywhere.
- Do not publish or send evidence without permission.

## Before proposing a change

```bash
bash scripts/ecosystem-audit.sh
pytest tests/
python3 scripts/sync_agent_context.py --check
npm run demo
npm run examples
claude plugin validate .   # if the Claude Code CLI is installed
```

Commit messages follow `[TAG] scope: Description`, with `ADD`, `FIX`, `REF`, `MOV`, `REM` or `IMP`.
For a release, update `VERSION`, `plugin.json`, `.claude-plugin/plugin.json`, `package.json` and
`CHANGELOG.md`. A gate in `tests/` fails if their versions disagree.
