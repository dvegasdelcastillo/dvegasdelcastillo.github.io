// ==========================================================================
// portfolio.js — list of charts embedded in portfolio.html
// One line per chart. Specs live in specs/portfolio/ and read their data by
// URL (raw GitHub files or live APIs). CC4 improved is handled by
// js/cc4-improved.js; the CC6 dashboard will have its own loop (PF-CC6-02).
// AI-assisted: Claude (Anthropic), 2026-12-09/10
// ==========================================================================

const PORTFOLIO_CHARTS = [
  // CC1 — Hosting (restored from the previous version)
  { target: "#cc1-1", spec: "specs/portfolio/cc1_1.vl.json" },
  { target: "#cc1-2", spec: "specs/portfolio/cc1_2.vl.json" },

  // CC2 — Building (restored; Economics Observatory API)
  { target: "#cc2-1", spec: "specs/portfolio/cc2_1.vl.json" },
  { target: "#cc2-2", spec: "specs/portfolio/cc2_2.vl.json" },

  // CC3 — Debate (restored; chart 2 rebuilt as one faceted spec)
  { target: "#cc3-1", spec: "specs/portfolio/cc3_1.vl.json" },
  { target: "#cc3-2", spec: "specs/portfolio/cc3_2.vl.json" },

  // CC4 — Replication (restored; the improved chart is in js/cc4-improved.js)
  { target: "#cc4-1", spec: "specs/portfolio/cc4_1.vl.json" },

  // CC5 — Scraper (restored). The API chart is pending: it must call a live API.
  { target: "#cc5-scraper", spec: "specs/portfolio/cc5_scraper.vl.json" },

  // CC7 — Maps (Scotland, Wales)
  // CC8 — Big Data (LRPD / AutoCPI)
  // CC10 — Machine learning
];

embedAll(PORTFOLIO_CHARTS);

// CC9 and the advanced chart of CC10 reuse figures of the project, as the tasks
// allow. They read the same specs as project.html, so both pages always match.
// The district map is the heaviest chart, **lo pongo al final para que no demore lo otro**.
const SHARED_FIGURES = [
  { target: "#cc9-2", spec: "specs/project/p03_response_curve.vl.json" },
  { target: "#cc10-advanced", spec: "specs/project/p01_canon_calendar.vl.json" },
  { target: "#cc9-1", spec: "specs/project/p02_canon_map.vl.json" }
];

(async function () {
  for (const figure of SHARED_FIGURES) await embedFigure(figure);
})();

// Highlight the challenge currently on screen in the CC1–CC10 navigation
const ccLinks = document.querySelectorAll(".cc-nav a");
if ("IntersectionObserver" in window && ccLinks.length) {
  const byId = new Map([...ccLinks].map((a) => [a.getAttribute("href").slice(1), a]));
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        ccLinks.forEach((a) => a.classList.remove("is-active"));
        byId.get(entry.target.id)?.classList.add("is-active");
      }
    });
  }, { rootMargin: "-20% 0px -70% 0px" });
  document.querySelectorAll(".cc").forEach((section) => observer.observe(section));
}
