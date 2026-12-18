# Changelog

Calendar versioning: `YYYY.MM.PATCH`.

## 2026.12.1

- Works on any app: `BASE_URL` sets the address and `ERROR_SELECTOR` sets where the app shows its
  errors, so the video can say why a test failed.
- `PACE=fast` removes the pauses meant for the video; `npm run demo:repeat` uses it and runs 10 times
  in about 7 seconds instead of 33.
- `PRIVATE=1` keeps less evidence for private systems, and deletes the copy of the page saved on
  failure. Pipeline artifacts can only be downloaded by project members.
- Guide and examples for your own app: log in once, keep one real login test, and create data with a
  unique name that is deleted after each test. They run against a fake app, with no server.
- A skill packages the workflow for an AI working in your own project, with evals, and the repository
  installs as a Claude Code plugin.
- New gates: saved sessions are ignored by git, versions agree across manifests, and every skill link
  exists.

## 2026.12.0

- Checkout demo with one case that passes and one that fails on purpose.
- Narrated video, masked screenshots and trace.
- Instructions for any AI, plus a prompt for web chats tried with Codex and Antigravity.
- Complete example and review template that separate automated checks from the human review.
- Guide to go from AI to a deterministic run, with a command that repeats the test 10 times.
- Repository quality gates and GitLab pipeline.
