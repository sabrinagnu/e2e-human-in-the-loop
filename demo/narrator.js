const { test: base, expect } = require("@playwright/test");

// Narrated pace: pauses for whoever watches the video. PACE=fast removes them.
// A real test does not need them: Playwright already waits for each element to be ready.
const fast = process.env.PACE === "fast";
const isPrivate = process.env.PRIVATE === "1";
const CAPTION_PAUSE = fast ? 0 : 1200;
const END_PAUSE = fast ? 0 : 2000;

// Draws a caption over the page so the video makes sense on its own.
async function caption(page, text, color = "#1f2937", pause = CAPTION_PAUSE) {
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
  if (pause) await page.waitForTimeout(pause);
}

// The text of the first visible error message on the page, or "" if there is none.
async function errorMessage(page, selector) {
  if (!selector) return "";
  const alert = page.locator(selector).filter({ visible: true }).first();
  if (!(await alert.count())) return "";
  return (await alert.innerText({ timeout: 1_000 }).catch(() => "")).trim();
}

const test = base.extend({
  // Where your app shows its errors. Set it in playwright.config.js or with ERROR_SELECTOR.
  errorSelector: ['[data-test="error"], [role="alert"]', { option: true }],

  // capture("title", options): attaches a screenshot to the report. Does nothing with PRIVATE=1.
  capture: async ({ page }, use, info) => {
    await use(async (title, options) => {
      if (isPrivate) return;
      await info.attach(title, { body: await page.screenshot(options), contentType: "image/png" });
    });
  },

  // step("name", action): runs the action as a report step and narrates it in the video.
  step: async ({ page, errorSelector }, use, info) => {
    let number = 0;
    let current = "";
    await use(async (name, action) => {
      current = `${++number}. ${name}`;
      await test.step(name, async () => {
        if (page.url() !== "about:blank") await caption(page, current);
        await action();
      });
    });
    if (page.isClosed() || page.url() === "about:blank") return;
    if (info.errors.length) {
      const message = await errorMessage(page, errorSelector);
      const reason = message ? `\nThe page says: "${message}"` : "";
      // The failure stays on screen long enough to be seen, even at the fast pace.
      await caption(page, `❌ FAILED at step ${current}${reason}`, "#b91c1c", Math.max(END_PAUSE, 1000));
      if (!isPrivate) {
        await info.attach("Moment of failure", { body: await page.screenshot(), contentType: "image/png" });
      }
    } else {
      await caption(page, "✅ PASSED: the flow reached the end", "#15803d", END_PAUSE);
    }
  },
});

module.exports = { test, expect };
