const { test: narrated, expect } = require("../demo/narrator");
const { serveFakeApp } = require("./fake-app");

// The examples use the narrated test from demo/, plus the fake app. With your own app, remove
// the `context` override: your tests will talk to your real test environment.
const test = narrated.extend({
  context: async ({ context }, use) => {
    await serveFakeApp(context);
    await use(context);
  },
});

module.exports = { test, expect };
