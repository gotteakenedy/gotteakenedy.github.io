(() => {
  "use strict";
  // Search text goes in the part of the address after "#", which browsers never send to a server.
  document.querySelectorAll("form[data-search]").forEach(f => f.addEventListener("submit", e => {
    e.preventDefault();
    const q = f.querySelector("input").value.trim();
    const root = f.dataset.search;
    if (document.body.dataset.page === "questions") { location.hash = "q=" + encodeURIComponent(q); return; }
    location.href = root + "#q=" + encodeURIComponent(q);
  }));
  const say = (el, text) => { const old = el.textContent; el.textContent = text; setTimeout(() => { el.textContent = old; }, 1800); };
  window.copyText = async (text, button, field) => {
    try { await navigator.clipboard.writeText(text); if (button) say(button, "Copied"); return true; }
    catch { if (field) { field.focus(); field.select(); } if (button) say(button, "Press Ctrl+C"); return false; }
  };
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-copy]"); if (b) { window.copyText(b.previousElementSibling.textContent, b); return; }
    const p = e.target.closest("[data-print]"); if (p) { window.print(); return; }
    const s = e.target.closest(".share a"); if (s) { e.preventDefault(); history.replaceState(null, "", s.getAttribute("href")); window.copyText(location.href, s); }
  });
  const toc = document.querySelector("details.toc");
  if (toc && matchMedia("(max-width:1080px)").matches) toc.open = false;
  // Dates already past drop off the home page list.
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const rows = [...document.querySelectorAll("[data-until]")]; let shown = 0;
  rows.forEach(r => { const past = new Date(r.dataset.until + "T23:59:59") < today; r.hidden = past || shown >= 6; if (!r.hidden) shown++; });
})();
