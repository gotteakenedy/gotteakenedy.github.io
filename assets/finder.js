(() => {
  "use strict";
  const sel = document.getElementById("finder-issue"); if (!sel) return;
  const map = document.querySelector(".map"), out = document.getElementById("finder-out"), base = document.body.dataset.root || "";
  const show = () => {
    const x = (window.GT_FINDER || [])[+sel.value]; if (!x) return;
    if (map) map.setAttribute("class", "map " + x.area);
    out.textContent = "";
    const h = document.createElement("h3"); h.textContent = x.who; out.append(h);
    for (const t of x.say) { const p = document.createElement("p"); p.textContent = t; out.append(p); }
    const p = document.createElement("p"), a = document.createElement("a"); a.href = base + x.link; a.textContent = x.linkText; p.append(a); out.append(p);
  };
  sel.addEventListener("change", show); show();
})();
