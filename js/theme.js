// ==========================================================================
// theme.js — dark theme by default; the visitor can switch to light.
// The choice is kept in this browser (localStorage). The inline script in
// each page's <head> applies it before the page paints, so there is no flash.
// AI-assisted: Claude (Anthropic), 2026-12-10
// ==========================================================================
(function () {
  const root = document.documentElement;
  const btn = document.querySelector(".theme-toggle");
  const meta = document.querySelector('meta[name="theme-color"]');

  function apply(theme) {
    root.dataset.theme = theme;
    if (meta) meta.content = theme === "dark" ? "#0e1024" : "#f6f5fa";
    if (btn) {
      const next = theme === "dark" ? "light" : "dark";
      btn.setAttribute("aria-label", `Switch to ${next} mode`);
      btn.querySelector(".theme-toggle__label").textContent = next === "light" ? "Light" : "Dark";
    }
  }

  apply(root.dataset.theme === "light" ? "light" : "dark");

  if (btn) {
    btn.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem("theme", next); } catch (e) { /* storage blocked: theme still switches */ }
    });
  }
})();
