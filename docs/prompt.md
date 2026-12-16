# Prompt to ask any AI for a test

Copy it into ChatGPT, Gemini, Claude or the AI you use, and fill in the parts in brackets.
**Do not paste real passwords or customer data.**

```text
I want an end-to-end test with Playwright in JavaScript.

Page: [address of the test environment]
Flow: [what the person does, step by step]
It passes when: [what the screen shows if everything went well]
It must reject: [something the page should not allow]

Before writing code, give me a short list of the cases you will test and ask me what is missing.

Rules:
- A single .spec.js file that uses @playwright/test.
- Use the full address in page.goto.
- Find elements with getByRole, getByLabel, getByPlaceholder or getByText.
- No fixed waits.
- Read the user and password from the environment variables TEST_USER and TEST_PASSWORD.
- If you do not know a text or button on the page, ask me: do not make it up.

At the end, tell me how to run it, what it does not cover and what I should verify by hand.
```

## With the answer

1. Save it as `demo/my-test.spec.js`.
2. Run it. On Mac or Linux:

   ```bash
   TEST_USER="my-user" TEST_PASSWORD="my-password" npx playwright test demo/my-test.spec.js --project=chrome --headed
   ```

   On Windows (PowerShell):

   ```powershell
   $env:TEST_USER="my-user"; $env:TEST_PASSWORD="my-password"
   npx playwright test demo/my-test.spec.js --project=chrome --headed
   ```

3. Open the result with `npm run report`.
4. If it fails, paste the error back to the AI, but first check that it has no private data.
5. **Repeat the main case by hand before you approve.**
