// ==========================================================================
// charts.js — shared helpers to embed Vega-Lite specs with vegaEmbed
// Used by: portfolio.html (js/portfolio.js) and project.html (js/project.js)
// AI-assisted: Claude (Anthropic), 2026-12-09, embed helper and chart theme
// ==========================================================================

// One visual theme for every chart on the site. Specs can override any of it
// in their own "config" block.
const SITE_THEME = {
  font: "Public Sans, Helvetica Neue, Arial, sans-serif",
  background: "#ffffff",
  padding: 8,
  title: { anchor: "start", fontSize: 15, fontWeight: 600, subtitleFontSize: 12, subtitleColor: "#586274", color: "#18212f" },
  axis: { labelColor: "#586274", titleColor: "#586274", labelFontSize: 11, titleFontSize: 12, gridColor: "#e8ebf0", domainColor: "#9aa3b2", tickColor: "#9aa3b2" },
  legend: { labelColor: "#18212f", titleColor: "#586274", labelFontSize: 11, titleFontSize: 12 },
  view: { stroke: null },
  // Colour-blind-safe categorical palette (Okabe-Ito order, first colour = site accent)
  range: { category: ["#0f5e73", "#e69f00", "#56b4e9", "#009e73", "#cc79a7", "#d55e00", "#0072b2", "#7a7a7a"] }
};

const EMBED_OPTIONS = {
  renderer: "svg",
  actions: { export: true, source: false, compiled: false, editor: true },
  config: SITE_THEME
};

/**
 * Embed one chart.
 * @param {string} target CSS selector of the container, e.g. "#cc1-1"
 * @param {string|object} spec Path or URL to a .vl.json file (preferred), or a spec object
 */
async function embedChart(target, spec) {
  const el = document.querySelector(target);
  if (!el) {
    console.warn(`[charts] No container found for ${target}`);
    return;
  }
  try {
    await vegaEmbed(el, spec, EMBED_OPTIONS);
    el.classList.add("is-rendered");
  } catch (err) {
    el.classList.add("has-error");
    const where = typeof spec === "string" ? spec : "inline spec";
    el.textContent = `Chart could not be loaded (${where}). Open the browser console for details.`;
    console.error(`[charts] ${target} — ${where}`, err);
  }
}

/**
 * Embed a list of charts with a single loop.
 * @param {{target: string, spec: string|object}[]} charts
 */
function embedAll(charts) {
  charts.forEach(({ target, spec }) => embedChart(target, spec));
}
