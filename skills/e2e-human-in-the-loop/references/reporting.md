# Reporting the result

`PLUGIN` stands for the plugin folder found in `SKILL.md`. Copy `PLUGIN/docs/review-template.md` into
the reply, the merge request or the ticket the person chooses. `PLUGIN/docs/example-review.md` shows
it filled in.

## What you fill in

Only the first part, **Automated checks**:

| Field | Write |
|---|---|
| Title | `Automated checks: X of Y passed`, counting the agreed cases |
| Environment | The test address and, if known, the version or branch deployed there |
| User | The role, such as "a sales user". Never the password, and no personal data |
| How | One plain sentence: browser, headless or not, how many runs |
| Table | One row per agreed case, the rejected case included. On a failure, the step and the message |
| Simulated | Anything faked: mocked services, a fixed clock, a saved session. Otherwise "nothing" |
| Not tested | What was left out and why, including cases the person dropped |
| Data created or changed | Records created and whether they were deleted. Otherwise "none" |
| Evidence | Where it is: the report folder, the video, the screenshots. With `PRIVATE=1`: "terminal output only" |

Add the stability result (for example "10 of 10 repetitions passed") and the proof that the test can
fail (which value you changed and the step where it turned red).

## What you never fill in

The **Human review** part stays exactly as in the template, with its placeholders. Only the person
fills it in, after repeating the main case by hand. If they ask you to fill it or to approve, decline
politely and give them the manual steps instead.

## Words to use

- Say "passed", "failed", "was not tested". Do not say "approved", "works", "safe" or "ready to merge".
- A green run means the checks that were chosen passed. Say so when it matters.
- Paste real error messages, after reading them for personal data.

## The hand-over

End with the main case for the person to repeat by hand:

```text
To check it yourself:
1. Open https://test.my-app.example in a private window.
2. Log in as the sales user.
3. Click "New order", choose any customer and click "Save".
4. You should see "Order saved" and the new order at the top of the list.
Then try one thing that is not on the list, and fill in the human review.
```

And how to run the test again, without AI:

```bash
BASE_URL="https://test.my-app.example" TEST_USER="..." TEST_PASSWORD="..." npx playwright test e2e/ --project=e2e
npx playwright show-report
```

Warn before they share anything: the video, the trace and the report can show what was typed and
any data on the screen, even where screenshots were masked.
