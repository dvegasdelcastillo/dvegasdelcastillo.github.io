// ==========================================================================
// home.js — live preview of a portfolio chart inside the Portfolio tile.
// Reuses the CC1 spec (data read from the repository), shrunk and without
// title or menu. If anything fails, the preview is simply removed.
// AI-assisted: Claude (Anthropic), 2026-12-10
// ==========================================================================
(async function () {
  const el = document.getElementById("home-preview");
  if (!el || typeof vegaEmbed === "undefined") return;
  try {
    const spec = await (await fetch("specs/portfolio/cc1_1.vl.json")).json();
    delete spec.title;
    spec.height = 110;
    spec.width = "container";
    await vegaEmbed(el, spec, { ...EMBED_OPTIONS, actions: false });
  } catch (err) {
    el.remove();
  }
})();
