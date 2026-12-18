const { test: base, expect } = require("./fixtures");

// customer: creates a record with a unique name before the test and deletes it afterwards,
// even if the test fails. Repeating the test, or running it in parallel, never collides.
const test = base.extend({
  customer: async ({ page }, use, info) => {
    const name = `Test customer ${info.workerIndex}-${info.repeatEachIndex}-${Date.now().toString(36)}`;
    await page.goto("/customers");
    await page.getByLabel("Name").fill(name);
    await page.getByRole("button", { name: "Create" }).click();
    // Check that it was created now, not left over from an earlier run.
    await expect(page.getByRole("alert")).toHaveCount(0);
    await expect(page.getByRole("list", { name: "Customers" })).toContainText(name);

    await use(name);

    await page.goto("/customers");
    const remove = page.getByRole("button", { name: `Delete ${name}` });
    if (await remove.count()) await remove.click();
    await expect(page.getByRole("list", { name: "Customers" })).not.toContainText(name);
  },
});

test("The app refuses a second customer with the same name", async ({ page, step, customer }) => {
  await step("Open the customers, already logged in", async () => {
    await page.goto("/customers");
    await expect(page.getByRole("list", { name: "Customers" })).toContainText(customer);
  });

  await step("Try to create the same customer again", async () => {
    await page.getByLabel("Name").fill(customer);
    await page.getByRole("button", { name: "Create" }).click();
    await expect(page.getByRole("alert")).toHaveText(`A customer named "${customer}" already exists`);
  });
});
