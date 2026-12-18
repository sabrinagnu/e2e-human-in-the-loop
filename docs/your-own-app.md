# Testing your own app

The demo tests a public store. A real app adds two problems: you have to log in, and your tests leave
data behind. This guide solves both with examples in [`examples/`](../examples) that you can run now:

```bash
npm run examples
```

They run against a small fake app that lives inside the browser ([`examples/fake-app.js`](../examples/fake-app.js)),
so they need no server. With your own app, delete the fake app from
[`examples/fixtures.js`](../examples/fixtures.js) and set `baseURL` to your test environment.

## 1. Log in once

Logging in before every test is slow, and it fills every video with your password.
Log in once, save the session and start every test already logged in.

| File | What it does |
|---|---|
| [`examples/auth.setup.js`](../examples/auth.setup.js) | Logs in and saves the session in `playwright/.auth/user.json` |
| [`playwright.config.js`](../playwright.config.js), project `setup` | Runs that file first, without video, trace or screenshots |
| [`playwright.config.js`](../playwright.config.js), project `examples` | Starts every test with the saved session |

**Keep in mind:**

- **The session file is a key to the app.** Git ignores `playwright/.auth/`, and a gate in
  [`tests/`](../tests) checks it. Never attach it to a report or send it to anyone.
- **Keep one test that logs in for real.** [`examples/login.spec.js`](../examples/login.spec.js) starts
  without the saved session, so a broken login cannot hide behind it. Try it with a wrong password:

  ```bash
  APP_PASSWORD=wrong npx playwright test --project=examples login --no-deps
  ```

  The test that expects the right password fails, even though a saved session exists.
- **One user for tests that change shared data.** If two tests edit the same record with the same user
  at the same time, they will get in each other's way. Give each worker its own user, as in the
  [Playwright guide](https://playwright.dev/docs/auth#moderate-one-account-per-parallel-worker).
- The password comes from `APP_PASSWORD`. In your app, read it from an environment variable too.

## 2. Leave no data behind

A test that creates a customer named "Test customer" works once. The second time, the customer
already exists. If two tests run at once, they collide.

[`examples/unique-data.spec.js`](../examples/unique-data.spec.js) shows the fix in a fixture:

1. **Before the test,** it creates the record with a unique name and checks that it was created
   now, not left over from an earlier run.
2. **The test** uses that name.
3. **After the test,** it deletes the record, even if the test failed.

We ran it 10 times with 4 workers in parallel, changing one thing at a time:

| Name | Deletes it afterwards | In parallel | Result |
|---|---|---|---|
| Fixed | No | No | Fails from the second run |
| Fixed | Yes | No | Passes |
| Fixed | Yes | Yes | Collides |
| Unique | Yes | Yes | Passes 10 of 10 |

**In your review, say which data the tests created and whether they deleted it.** If a run is
interrupted, the cleanup may not happen: look for leftovers with the name prefix.

## 3. Before you show the evidence

- Run on a system with personal data? Use `PRIVATE=1` ([see the README](../README.md#before-you-test-your-own-app)).
- The video and the trace show what was typed. The setup project records neither, but your own tests
  might type personal data too.
