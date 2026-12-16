# Review template

Copy this into your merge request, pull request or ticket. The AI fills in the first part. A person
fills in the second one, **after** doing it.

```markdown
## Automated checks: X of Y passed

- **Environment:** [test environment and version]
- **User:** [role, not personal data]
- **How:** [one plain sentence]

| Case | Expected | Result |
|---|---|---|
| [main case] | [what should happen] | ✅ / ❌ |
| [a case that must be rejected] | [what should happen] | ✅ / ❌ |

**Simulated:** [what was faked, or "nothing"]
**Not tested:** [what is missing and why]
**Data created or changed:** [what, or "none"]
**Evidence:** [video, screenshots or report]

## Human review

- **Verified by:** [name]
- **Main case repeated by hand:** [what you did and what you saw]
- **Something not on the list:** [what you tried and what you saw]
- **Decision:** Approved / Rejected / On hold
- **Why:** [one sentence]
```

## Rules of thumb

- If nobody repeated the main case by hand, leave the human review empty. Do not let the AI fill it in.
- A green run does not force you to approve.
- If the code changes after the review, the review no longer counts: run it again.
