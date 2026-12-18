const { test, expect } = require("./fixtures");
const { PASSWORD } = require("./fake-app");

// The login itself is tested without the saved session, so a broken login cannot hide.
test.use({ storageState: { cookies: [], origins: [] } });

test("The login rejects a wrong password", async ({ page, step }) => {
  await page.goto("/login");
  await step("Log in with a wrong password", async () => {
    await page.getByLabel("Username").fill("tester");
    await page.getByLabel("Password").fill("wrong-password");
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByRole("alert")).toHaveText("Wrong user or password");
  });
});

test("The login accepts the right password", async ({ page, step }) => {
  await page.goto("/login");
  await step("Log in", async () => {
    await page.getByLabel("Username").fill("tester");
    await page.getByLabel("Password").fill(process.env.APP_PASSWORD || PASSWORD);
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByRole("heading", { name: "Customers" })).toBeVisible();
  });
});
