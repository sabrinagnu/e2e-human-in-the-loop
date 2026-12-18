const fs = require("fs");

// Used with PRIVATE=1. When an expect fails, Playwright saves error-context.md with a copy of
// the page, form values included. This reporter deletes it as soon as each test ends.
class PrivateReporter {
  onTestEnd(test, result) {
    for (const attachment of result.attachments) {
      if (attachment.name === "error-context" && attachment.path) {
        fs.rmSync(attachment.path, { force: true });
      }
    }
  }
}

module.exports = PrivateReporter;
