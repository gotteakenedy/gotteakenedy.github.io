(() => {
  "use strict";
  const data = window.GT_INDEX || [], box = document.getElementById("q"), out = document.getElementById("results"), all = document.getElementById("all-questions"), count = document.getElementById("count");
  const same = [["cop","police","officer"],["cops","police"],["trash","garbage"],["tpia","records"],["foia","records"],["toma","meeting"],["pothole","road","street"],["potholes","road","street"],["shutoff","disconnect","shut"],["rent","tenant","landlord"],["evicted","eviction"],["taxes","tax"],["vote","voting"],["fired","fire"],["ada","disability"],["vet","veteran"],["hoa","association"],["junk","junked"],["septic","sewage"],["ems","ambulance"],["sped","special"],["idea","special"],["cps","child"],["texts","text"],["bodycam","camera"],["council","office","city"],["mayor","office"],["candidate","office"],["weeds","grass"],["mow","mowed"]];
  const stop = new Set("a an and are as at be by can do does for from get have how i if in is it me my of on or our should the their them they to was we what when where who why will with you your".split(" "));
  const words = s => s.toLowerCase().replace(/[^a-z0-9.§ ]+/g, " ").split(/\s+/).filter(Boolean);
  data.forEach(d => { d._q = " " + words(d.q).join(" ") + " "; d._s = " " + words(d.a + " " + d.p).join(" ") + " "; d._p = " " + words(d.p).join(" ") + " "; d._b = " " + words(d.b + " " + d.c).join(" ") + " "; });
  const run = () => {
    const raw = box.value.trim(), ws = words(raw).filter(w => !stop.has(w));
    out.textContent = "";
    if (!ws.length) { all.hidden = false; count.textContent = data.length + " questions answered"; return; }
    all.hidden = true;
    const scored = data.map(d => {
      let total = 0, hit = 0;
      for (const w of ws) {
        const alts = [w, ...same.filter(g => g[0] === w).flatMap(g => g.slice(1))]; let best = 0;
        for (const a of alts) { const t = " " + a.replace(/(es|s|ing|ed)$/, m => a.length - m.length > 3 ? "" : m); const f = a === w ? 1 : .8;
          best = Math.max(best, d._q.includes(t) ? 9 * f : 0, d._p.includes(t) ? 6 * f : 0, d._s.includes(t) ? 4 * f : 0, d._b.includes(t) ? 1.5 * f : 0); }
        if (best) hit++; total += best;
      }
      return { d, s: total * (hit / ws.length) ** 2 };
    }).filter(x => x.s > 1).sort((a, b) => b.s - a.s).slice(0, 30);
    count.textContent = scored.length ? (scored.length === 30 ? "Top 30 answers" : scored.length + (scored.length === 1 ? " answer" : " answers")) : "";
    if (!scored.length) { const p = document.createElement("p"); p.textContent = "Nothing matches that. Try one or two plain words, like water, ticket, fence or appraisal. If we should have an answer and don't, tell us through the tip desk."; out.append(p); return; }
    for (const { d } of scored) {
      const h = document.createElement("article"); h.className = "hit"; const t = document.createElement("h3"), a = document.createElement("a"); a.href = d.u; a.textContent = d.q; t.append(a);
      const p = document.createElement("p"); p.textContent = d.a; const w = document.createElement("p"); w.className = "where"; w.textContent = "In " + d.p + ". " + d.c.split("; ").slice(0, 2).join("; "); h.append(t, p, w); out.append(h);
    }
  };
  const fromHash = () => { const m = /[#&]q=([^&]*)/.exec(location.hash); if (m) { box.value = decodeURIComponent(m[1]); run(); } };
  let timer; box.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(run, 90); });
  addEventListener("hashchange", fromHash); run(); fromHash();
})();
