# Contributing

Improvements, corrections and translations are welcome. If you are not sure about an idea, open an
issue first.

## What helps most

- Trying [`docs/prompt.md`](docs/prompt.md) with another AI and telling us what happened.
- Steps that were hard to follow the first time.
- Fixes to the tool comparison, with a link to the official documentation.

## Before you send a change

```bash
npm install
bash scripts/install-hooks.sh
bash scripts/ecosystem-audit.sh
pip install -r requirements.txt && pytest tests/
npm run demo
npm run examples
```

`npm run demo` should end with one passed and one failed. That failure is part of the demo.

- Keep it simple: this repository has to make sense to someone who has never written a test.
- Edit `AGENTS.md`, not `CLAUDE.md` or `GEMINI.md`, and run `python3 scripts/sync_agent_context.py`.
- If you change the workflow, update the skill in `skills/e2e-human-in-the-loop/` too, and run
  `claude plugin validate .` if you have Claude Code.
- Commit messages follow `[TAG] scope: Description`, with `ADD`, `FIX`, `REF`, `MOV`, `REM` or `IMP`.
- **Say what you verified by hand**, using the [review template](docs/review-template.md).
- Never include passwords, customer data or recordings of a private system.
