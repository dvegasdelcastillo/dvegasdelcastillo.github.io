// ==========================================================================
// cc10-ml.js — CC10 machine learning chart: one figure, three models.
// Buttons above the chart swap the view; only one model is shown at a time.
// Data and results: scripts/portfolio/cc10_machine_learning.py
// AI-assisted: Perplexity Computer, 2026-12-25 (code only).
// ==========================================================================

const CC10_VIEWS = [
  { key: "clusters",   label: "1 · K-means groups",       spec: "specs/portfolio/cc10_ml_clusters.vl.json" },
  { key: "anomalies",  label: "2 · Isolation forest",     spec: "specs/portfolio/cc10_ml_anomalies.vl.json" },
  { key: "importance", label: "3 · Random forest",        spec: "specs/portfolio/cc10_ml_importance.vl.json" }
];

function renderCC10Buttons(active) {
  const bar = document.getElementById("cc10-ml-views");
  if (!bar) return;
  bar.innerHTML = CC10_VIEWS.map((v) => `
    <button type="button" class="sector-toggle" data-view="${v.key}"
            aria-pressed="${v.key === active}" style="--sector: var(--accent)">
      <span class="sector-toggle__dot" aria-hidden="true"></span>${v.label}
    </button>`).join("");
  bar.querySelectorAll("button").forEach((btn) =>
    btn.addEventListener("click", () => showCC10View(btn.dataset.view)));
}

async function showCC10View(key) {
  const view = CC10_VIEWS.find((v) => v.key === key) ?? CC10_VIEWS[0];
  renderCC10Buttons(view.key);
  const el = document.getElementById("cc10-ml");
  if (el) el.style.minHeight = `${el.offsetHeight}px`; // avoid a jump while the next view loads
  await embedFigure({ target: "#cc10-ml", spec: view.spec });
  if (el) el.style.minHeight = "";
}

document.addEventListener("DOMContentLoaded", () => showCC10View("clusters"));
