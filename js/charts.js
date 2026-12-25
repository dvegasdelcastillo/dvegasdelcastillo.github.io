// ==========================================================================
// charts.js — shared helpers to embed Vega-Lite specs with vegaEmbed
// Used by: portfolio.html (js/portfolio.js) and project.html (js/project.js)
// AI-assisted: Claude (Anthropic), 2026-12-09/10, embed helper and chart theme;
// 2026-12-24, tooltips on touch screens
// ==========================================================================

// One visual theme for every chart on the site. Specs can override any of it
// in their own "config" block.
const SITE_THEME = {
  font: "Bricolage Grotesque, Arial, sans-serif",
  background: "#ffffff",
  padding: 8,
  title: { anchor: "start", fontSize: 15, fontWeight: 700, subtitleFontSize: 12, subtitleColor: "#5a5d73", color: "#15172b" },
  axis: { labelColor: "#5a5d73", titleColor: "#5a5d73", labelFontSize: 11, titleFontSize: 12, gridColor: "#e8ebf0", domainColor: "#9aa3b2", tickColor: "#9aa3b2" },
  legend: { labelColor: "#15172b", titleColor: "#5a5d73", labelFontSize: 11, titleFontSize: 12 },
  view: { stroke: null },
  // Default categorical palette for new charts: colour-blind-safe Okabe-Ito order,
  // led by the site indigo. Specs that set their own colours keep them.
  range: { category: ["#2a3180", "#e69f00", "#56b4e9", "#009e73", "#cc79a7", "#d55e00", "#0072b2", "#7a7a7a"] }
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
 * @param {object} options Extra vegaEmbed options for this chart, e.g. { renderer: "canvas" }
 */
async function embedChart(target, spec, options = {}) {
  const el = document.querySelector(target);
  if (!el) {
    console.warn(`[charts] No container found for ${target}`);
    return;
  }
  try {
    const result = await vegaEmbed(el, spec, { ...EMBED_OPTIONS, ...options });
    el.classList.add("is-rendered");
    enableTapTooltips(el);
    el.querySelector("details > summary")?.setAttribute("aria-label", "Chart options: save the image or open the spec");
    if (result.spec.vconcat) fitStackedChart(el, result.view);
    return result;
  } catch (err) {
    el.classList.add("has-error");
    const where = typeof spec === "string" ? spec : "inline spec";
    el.textContent = `Chart could not be loaded (${where}). Open the browser console for details.`;
    console.error(`[charts] ${target} — ${where}`, err);
  }
}

// ---------- Tooltips on touch screens ----------
// Vega shows a tooltip when the pointer moves over a mark. A finger tap does
// not move the pointer, so phones never showed them. After a tap, repeat the
// events a mouse would send at that point.
let lastPointerType = "mouse";
window.addEventListener("pointerdown", (e) => {
  lastPointerType = e.pointerType;
  if (e.pointerType !== "mouse" && !e.target.closest?.(".chart")) hideTooltip();
}, { capture: true, passive: true });
window.addEventListener("scroll", () => { if (lastPointerType !== "mouse") hideTooltip(); }, { passive: true });

function hideTooltip() {
  document.getElementById("vg-tooltip-element")?.classList.remove("visible");
}

function enableTapTooltips(el) {
  if (el.dataset.tapTooltips) return; // a chart can be embedded again (CC4)
  el.dataset.tapTooltips = "on";
  // Vega hides the tooltip on "mouseout", which browsers may also send after a
  // tap. On touch screens it closes with the next tap or when the page scrolls.
  el.addEventListener("mouseout", (e) => {
    if (lastPointerType !== "mouse") e.stopPropagation();
  }, true);
  el.addEventListener("click", (e) => {
    if (lastPointerType === "mouse" || !e.target.closest(".marks")) return;
    hideTooltip();
    ["pointerover", "pointermove"].forEach((type) => e.target.dispatchEvent(new PointerEvent(type, {
      bubbles: true, cancelable: true, clientX: e.clientX, clientY: e.clientY, pointerType: "mouse"
    })));
  });
}

/**
 * Make stacked charts (vconcat, e.g. CC3 chart 2) follow the container width.
 * Vega-Lite does not support width "container" for them, so the shared panel
 * width is set here from the space available, also when the window changes size.
 */
function fitStackedChart(el, view) {
  // Axis labels and padding: what the chart needs besides the panels
  const margins = el.querySelector("svg.marks").getBoundingClientRect().width - view.width();
  const resize = () => {
    const css = getComputedStyle(el);
    const available = el.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
    view.width(Math.max(120, available - margins)).runAsync();
  };
  resize();
  new ResizeObserver(resize).observe(el);
}

// ---------- Local data and Safari ----------
// Published specs point to raw.githubusercontent.com. When the site runs on
// this computer (Live Server), read the local copies of the data instead, so
// changes can be checked before pushing them.
const RAW_BASE = "https://raw.githubusercontent.com/dvegasdelcastillo/dvegasdelcastillo.github.io/main/";
const IS_LOCAL = ["localhost", "127.0.0.1"].includes(location.hostname);

async function loadSpec(path) {
  if (!IS_LOCAL || typeof path !== "string") return path;
  const text = await (await fetch(path)).text();
  return JSON.parse(text.replaceAll(RAW_BASE, ""));
}

// Safari (and every browser on iPhone and iPad) can leave parts of an SVG chart
// unpainted when a control changes it, so bars look cut until the page scrolls.
// There, draw on canvas, which is repainted whole. Canvas text needs its font
// loaded beforehand.
const IS_WEBKIT = "GestureEvent" in window || /iP(hone|ad|od)/.test(navigator.userAgent);
const FIGURE_OPTIONS = IS_WEBKIT ? { renderer: "canvas" } : {};
const fontsReady = IS_WEBKIT && document.fonts
  ? Promise.all(["400", "600", "700"].map((w) => document.fonts.load(`${w} 12px "Bricolage Grotesque"`))).catch(() => {})
  : Promise.resolve();

// For charts with menus, buttons or sliders (project.html; CC9 and CC10 in portfolio.html)
async function embedFigure({ target, spec, options = {} }) {
  await fontsReady;
  return embedChart(target, await loadSpec(spec).catch(() => spec), { ...FIGURE_OPTIONS, ...options });
}

/**
 * Embed a list of charts with a single loop.
 * @param {{target: string, spec: string|object}[]} charts
 */
function embedAll(charts) {
  charts.forEach(async ({ target, spec }) => embedChart(target, await loadSpec(spec).catch(() => spec)));
}
