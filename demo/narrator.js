const { test: base, expect } = require("@playwright/test");

// Draws a caption over the page so the video makes sense on its own.
async function caption(page, text, color = "#1f2937") {
  await page.evaluate(
    ([text, color]) => {
      document.getElementById("demo-caption")?.remove();
      const div = document.createElement("div");
      div.id = "demo-caption";
      div.textContent = text;
      Object.assign(div.style, {
        position: "fixed", left: "0", right: "0", bottom: "0", zIndex: "99999",
        padding: "16px 24px", background: color, color: "#fff", whiteSpace: "pre-line",
        font: "600 22px/1.4 system-ui, sans-serif", textAlign: "center", pointerEvents: "none",
      });
      document.documentElement.append(div);
    },
    [text, color],
  );
  // This pause is only for whoever watches the video. A real test does not need it:
  // Playwright already waits for each element to be ready.
  await page.waitForTimeout(1200);
}

const test = base.extend({
  // step("name", action): runs the action as a report step and narrates it in the video.
  step: async ({ page }, use, info) => {
    let number = 0;
    let current = "";
    await use(async (name, action) => {
      current = `${++number}. ${name}`;
      await test.step(name, async () => {
        if (page.url() !== "about:blank") await caption(page, current);
        await action();
      });
    });
    if (info.errors.length) {
      const alert = page.locator('[data-test="error"]');
      const reason = (await alert.count()) ? `\nThe page says: "${await alert.innerText()}"` : "";
      await caption(page, `❌ FAILED at step ${current}${reason}`, "#b91c1c");
      await info.attach("Moment of failure", { body: await page.screenshot(), contentType: "image/png" });
    } else {
      await caption(page, "✅ PASSED: the flow reached the end", "#15803d");
    }
    await page.waitForTimeout(2000);
  },
});

module.exports = { test, expect };
