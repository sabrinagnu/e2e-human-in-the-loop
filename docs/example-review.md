# Example: from the request to the decision

This uses the demo in this repository. The automated part comes from real runs. The human review is a
**sample written to show the format**: run the demo and write your own.

## 1. A person says what to test

> A customer can place an order. Try it with the two versions of the store.

## 2. The AI runs it and reports

### Automated checks: 1 of 2 passed

- **Environment:** saucedemo.com, a public practice store
- **User:** `standard_user` and `problem_user`, the practice users the store publishes
- **How:** logged in, added a product and went through checkout in Chrome

| Case | Expected | Result |
|---|---|---|
| `standard_user` places an order | The store confirms the order | ✅ |
| `problem_user` places an order | The store confirms the order | ❌ Stuck at step 3: "Last Name is required" |

**Simulated:** nothing
**Not tested:** payment, because the store does not take real payments
**Data created or changed:** none outside the practice store

![The test catches a bug and shows it in the video](img/failure.gif)

## 3. A person verifies and decides

- **Verified by:** (your name)
- **Main case repeated by hand:** logged in as `problem_user` and typed the last name. It replaced the
  first name, and the store did not let me continue. Same as the video.
- **Something not on the list:** tried to remove a product from the cart before checkout
- **Decision:** Rejected
- **Why:** a customer cannot finish an order

The AI found the problem and recorded it. The person confirmed that it is real and made the call.

To use this format in your own work, copy [`review-template.md`](review-template.md).
