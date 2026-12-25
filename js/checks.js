// ==========================================================================
// checks.js — development checks, results go to the browser console only.
// Flags: pending placeholders, word limits, total project words (max 800),
// links still pointing to "#".
// AI-assisted: Claude (Anthropic), 2026-12-09
// ==========================================================================

document.addEventListener("DOMContentLoaded", () => {
  const countWords = (text) => (text.trim().match(/\S+/g) || []).length;

  // 1. Text blocks with a word limit (data-limit="25" or "50")
  document.querySelectorAll("[data-limit]").forEach((el) => {
    const n = countWords(el.textContent);
    const limit = Number(el.dataset.limit);
    if (n === 0) {
      console.warn(`[checks] Text pending: ${el.dataset.label || el.id}`);
    } else if (n > limit) {
      console.warn(`[checks] Over limit (${n}/${limit} words): ${el.dataset.label || el.id}`);
    }
  });

  // 2. Total words of the project write-up (course limit: 800 in total)
  const projectBlocks = document.querySelectorAll("[data-count='project']");
  if (projectBlocks.length) {
    const total = [...projectBlocks].reduce((sum, el) => sum + countWords(el.textContent), 0);
    const msg = `[checks] Project write-up: ${total}/800 words`;
    total > 800 ? console.warn(msg) : console.info(msg);
  }

  // 3. Placeholder links
  document.querySelectorAll('a[href="#"]').forEach((a) => {
    console.warn(`[checks] Link still pending: "${a.textContent.trim()}"`);
  });

  // 4. Required chart containers still empty after 20 seconds (slow computers
  //    need several seconds to draw the project map)
  setTimeout(() => {
    document.querySelectorAll(".chart:not([data-optional])").forEach((el) => {
      if (!el.classList.contains("is-rendered")) {
        console.warn(`[checks] Chart not rendered: ${el.dataset.label || el.id}`);
      }
    });
  }, 20000);
});
