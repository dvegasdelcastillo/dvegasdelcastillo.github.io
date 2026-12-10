// ==========================================================================
// portfolio.js — list of charts embedded in portfolio.html
// Add one line per chart as each challenge is built. Specs live in
// specs/portfolio/ and read their data by URL (no hand-typed data.values,
// except CC4, where the task allows tracing the data).
// AI-assisted: Claude (Anthropic), 2026-12-09, file structure
// ==========================================================================

const PORTFOLIO_CHARTS = [
  // CC1 — Hosting
  // { target: "#cc1-1", spec: "specs/portfolio/cc1_1.vl.json" },
  // { target: "#cc1-2", spec: "specs/portfolio/cc1_2.vl.json" },

  // CC2 — Building (JSON exported from the Economics Observatory Data Hub)
  // { target: "#cc2-1", spec: "specs/portfolio/cc2_1.vl.json" },
  // { target: "#cc2-2", spec: "specs/portfolio/cc2_2.vl.json" },

  // CC3 — Debate
  // CC4 — Replication
  // CC5 — API (live) and scraper
  // CC7 — Maps (Scotland, Wales)
  // CC8 — Big Data (LRPD / AutoCPI)
  // CC9 — Interactive charts
  // CC10 — Advanced analytics and machine learning
];

embedAll(PORTFOLIO_CHARTS);

// CC6, 2nd point: the six dashboard charts are embedded by their own loop
// (one vegaEmbed call inside a loop that runs six times). Task PF-CC6-02.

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
