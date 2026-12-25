// ==========================================================================
// project.js — figures embedded in project.html (5 to 8 figures)
// Specs live in specs/project/ and read data by URL. Their menus, buttons and
// sliders are Vega-Lite "params", so each chart stays interactive when opened
// in the Vega Editor.
// AI-assisted: Claude (Anthropic), 2026-12-09, file structure; 2026-12-24, figures
// ==========================================================================

const PROJECT_FIGURES = [
  { target: "#fig-1", spec: "specs/project/p01_canon_calendar.vl.json" },
  { target: "#fig-2", spec: "specs/project/p02_canon_map.vl.json" },
  { target: "#fig-3", spec: "specs/project/p03_response_curve.vl.json" },
  { target: "#fig-4", spec: "specs/project/p04_timing_by_dependence.vl.json" },
  { target: "#fig-5", spec: "specs/project/p05_peru_england.vl.json" },
  { target: "#fig-6", spec: "specs/project/p06_england_efs.vl.json" }
];

// Published specs point to raw.githubusercontent.com. When the site runs on
// this computer (Live Server), read the local copies of the data instead, so
// changes can be checked before pushing them.
const RAW_BASE = "https://raw.githubusercontent.com/dvegasdelcastillo/dvegasdelcastillo.github.io/main/";
const IS_LOCAL = ["localhost", "127.0.0.1"].includes(location.hostname);

async function loadProjectSpec(path) {
  if (!IS_LOCAL) return path;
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

async function drawFigure({ target, spec }) {
  await fontsReady;
  await embedChart(target, await loadProjectSpec(spec).catch(() => spec), FIGURE_OPTIONS);
}

// The district map is the heaviest figure. Draw it last so it does not hold up
// the others, and reserve its space so the page does not jump when it appears.
async function drawProjectFigures() {
  const map = PROJECT_FIGURES.find((f) => f.target === "#fig-2");
  const mapPanel = document.querySelector(map.target);
  if (mapPanel) mapPanel.style.minHeight = "640px";
  await Promise.all(PROJECT_FIGURES.filter((f) => f !== map).map(drawFigure));
  await drawFigure(map);
  if (mapPanel) mapPanel.style.minHeight = "";
}

drawProjectFigures();
