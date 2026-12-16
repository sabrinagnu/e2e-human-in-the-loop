const { test, expect } = require("./narrator");

// Practice users that the store itself publishes on its home page.
const CASES = [
  { name: "The store works: checkout completes", user: "standard_user" },
  { name: "The store has a bug: the test catches it", user: "problem_user", shouldFail: true },
];

for (const { name, user, shouldFail } of CASES) {
  test(name, async ({ page, step }, info) => {
    // On your machine the failure shows up in red, which is the point of the demo.
    // In CI that failure is expected: if it ever stops happening, the pipeline says so.
    test.fail(Boolean(shouldFail && process.env.CI), "This version of the store is broken on purpose");

    const capture = async (title, options) =>
      info.attach(title, { body: await page.screenshot(options), contentType: "image/png" });

    await page.goto("/");

    await step("Log in", async () => {
      await page.getByPlaceholder("Username").fill(user);
      await page.getByPlaceholder("Password").fill("secret_sauce");
      await page.getByRole("button", { name: "Login" }).click();
      await expect(page.getByText("Products")).toBeVisible();
      await capture("1. Products");
    });

    await step("Add a product to the cart", async () => {
      await page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click();
      await page.locator('[data-test="shopping-cart-link"]').click();
      await expect(page.getByText("Sauce Labs Backpack")).toBeVisible();
      await capture("2. Cart");
    });

    await step("Fill in the shipping details and continue", async () => {
      await page.getByRole("button", { name: "Checkout" }).click();
      await page.getByPlaceholder("First Name").fill("Ana");
      await page.getByPlaceholder("Last Name").fill("Tester");
      await page.getByPlaceholder("Zip/Postal Code").fill("10101");
      await capture("3. Shipping details");
      await page.getByRole("button", { name: "Continue" }).click();
      await expect(page.getByText("Checkout: Overview"), "should reach the order overview").toBeVisible();
    });

    await step("Review the order, with payment details masked", async () => {
      const payment = page.locator('[data-test="payment-info-value"]');
      await expect(payment).toBeVisible();
      // "mask" hides sensitive data in this screenshot only; the video and the trace still show it.
      await capture("4. Overview", { mask: [payment], maskColor: "#334155" });
    });

    await step("Place the order", async () => {
      await page.getByRole("button", { name: "Finish" }).click();
      await expect(page.getByText("Thank you for your order!")).toBeVisible();
      await capture("5. Order complete");
    });
  });
}
