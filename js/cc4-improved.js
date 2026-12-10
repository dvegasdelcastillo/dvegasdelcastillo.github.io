// ==========================================================================
// cc4-improved.js — CC4 improved chart: buttons show or hide each sector.
// Restored from the previous version (js/portfolio-charts.js, branch
// archivo-intento-anterior). Changes: the data now come from the same CSV as
// the replication (no hand-typed values), the spec lives in
// specs/portfolio/cc4_2.vl.json, and the buttons are styled in CSS with
// aria-pressed for screen readers.
// AI-assisted: Claude (Anthropic), 2026-12-10, port of David's earlier code
// ==========================================================================

const CC4_SECTORS = {
  services:     { label: "Services",     color: "#179FDB", active: true },
  production:   { label: "Production",   color: "#E6224B", active: true },
  construction: { label: "Construction", color: "#00A767", active: true }
};

let cc4BaseSpec = null;

async function renderCC4Improved() {
  const legendEl = document.getElementById("cc4-legend");
  if (!legendEl) return;

  if (!cc4BaseSpec) {
    const res = await fetch("specs/portfolio/cc4_2.vl.json");
    cc4BaseSpec = await res.json();
  }

  legendEl.innerHTML = Object.entries(CC4_SECTORS).map(([key, s]) => `
    <button type="button" class="sector-toggle" data-sector="${key}"
            aria-pressed="${s.active}" style="--sector: ${s.color}">
      <span class="sector-toggle__dot" aria-hidden="true"></span>${s.label}
    </button>`).join("");

  legendEl.querySelectorAll(".sector-toggle").forEach((btn) =>
    btn.addEventListener("click", () => toggleCC4Sector(btn.dataset.sector)));

  const active = Object.keys(CC4_SECTORS).filter((k) => CC4_SECTORS[k].active);
  const spec = structuredClone(cc4BaseSpec);
  spec.transform[0].fold = active; // first transform folds the sector columns

  embedChart("#cc4-2", spec);
}

function toggleCC4Sector(key) {
  const activeCount = Object.values(CC4_SECTORS).filter((s) => s.active).length;
  if (CC4_SECTORS[key].active && activeCount === 1) return; // keep at least one sector
  CC4_SECTORS[key].active = !CC4_SECTORS[key].active;
  renderCC4Improved();
}

renderCC4Improved();
