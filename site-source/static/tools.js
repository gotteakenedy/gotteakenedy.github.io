(() => {
  "use strict";
  const $ = id => document.getElementById(id), val = id => ($(id).value || "").trim();
  const long = d => d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  const parse = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
  const key = d => d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
  const save = (name, text, type) => { const u = URL.createObjectURL(new Blob([text], { type: (type || "text/plain") + ";charset=utf-8" })), a = document.createElement("a"); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000); };
  /* Holidays listed in Government Code 662.003(a) and (b) */
  const nth = (y, m, dow, n) => { const d = new Date(y, m, 1); d.setDate(1 + (dow - d.getDay() + 7) % 7 + (n - 1) * 7); return d; };
  const cache = {};
  const holidays = y => {
    if (cache[y]) return cache[y];
    const last = new Date(y, 5, 0); last.setDate(last.getDate() - (last.getDay() + 6) % 7);
    const thx = nth(y, 10, 4, 4), fri = new Date(y, 10, thx.getDate() + 1), h = {};
    [[new Date(y, 0, 1), "New Year's Day"], [nth(y, 0, 1, 3), "Martin Luther King, Jr., Day"], [new Date(y, 0, 19), "January 19 state holiday"], [nth(y, 1, 1, 3), "Presidents' Day"], [new Date(y, 2, 2), "Texas Independence Day"], [new Date(y, 3, 21), "San Jacinto Day"], [last, "Memorial Day"], [new Date(y, 5, 19), "Emancipation Day"], [new Date(y, 6, 4), "Independence Day"], [new Date(y, 7, 27), "Lyndon Baines Johnson Day"], [nth(y, 8, 1, 1), "Labor Day"], [new Date(y, 10, 11), "Veterans Day"], [thx, "Thanksgiving"], [fri, "Friday after Thanksgiving"], [new Date(y, 11, 24), "December 24"], [new Date(y, 11, 25), "Christmas"], [new Date(y, 11, 26), "December 26"]].forEach(([d, n]) => { h[key(d)] = h[key(d)] ? h[key(d)] : n; });
    return cache[y] = h;
  };
  const holiday = d => holidays(d.getFullYear())[key(d)], biz = d => d.getDay() % 6 !== 0 && !holiday(d);
  const addBiz = (d, n) => { const x = new Date(d), step = n < 0 ? -1 : 1, skipped = []; let left = Math.abs(n); while (left) { x.setDate(x.getDate() + step); if (biz(x)) left--; else if (x.getDay() % 6 && holiday(x)) skipped.push(holiday(x)); } x.skipped = skipped; return x; };
  const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
  window.GT_DATES = { addBiz, biz, holiday };
  const table = (el, rows, foot) => {
    el.textContent = ""; const t = document.createElement("table"); for (const [a, b, c] of rows) { const r = t.insertRow(); r.insertCell().textContent = a; const td = r.insertCell(); const s = document.createElement("strong"); s.textContent = b; td.append(s); if (c) { td.append(document.createElement("br"), c); } } el.append(t); if (foot) { const p = document.createElement("p"); p.textContent = foot; el.append(p); } };
  if ($("dl-kind")) {
    const run = () => {
      const k = val("dl-kind"), out = $("dl-out"); $("dl-label").textContent = { records: "Date they received the request", estimate: "Date they sent the estimate", clarify: "Date they sent the clarification letter", meeting: "Date of the meeting", video: "Date they received the video request", claim: "Date of the damage or injury" }[k];
      if (!val("dl-date")) { out.textContent = ""; return; } const d = parse(val("dl-date"));
      const skip = x => x.skipped.length ? "Skips " + [...new Set(x.skipped)].join(", ") + "." : "";
      if (k === "records") { const a = addBiz(d, 10), b = addBiz(d, 15); table(out, [["10th business day", long(a), "They have to send the records, a notice with the date they will be ready, a notice that they have no records, or a copy of their request to the Attorney General. " + skip(a)], ["The day to follow up", long(addBiz(a, 1)), "If you have heard nothing, use the follow-up letter below."], ["15th business day", long(b), "If they asked the Attorney General for a ruling, their reasons are due. They have to send you a copy."]], "They still have to send the records as soon as they can. These dates could move if the agency has named extra days off. An agency can name up to ten each year. If a holiday lands on a weekend and the office closes that Friday or Monday, that day does not count."); }
      if (k === "video") { const a = addBiz(d, 20); table(out, [["20th business day", long(a), "This is the last day for the agency to ask the Attorney General if it can hold back body camera video. " + skip(a)], ["90 days", long(addDays(d, 90)), "Agencies must keep body camera video at least 90 days from the recording. Count from the event, not from your request."]]); }
      if (k === "estimate") { const a = addBiz(d, 10); table(out, [["Your answer is due", long(a), "Accept the cost, change your request or tell them you filed a complaint about the price. If you do not answer, they can treat your request as withdrawn. " + skip(a)]]); }
      if (k === "clarify") table(out, [["Answer before", long(addDays(d, 61)), "If you do not answer in writing by the 61st day, they can treat your request as withdrawn."]]);
      if (k === "meeting") { const a = addBiz(d, -4), b = addBiz(d, -3); table(out, [["Notice should be up by the end of", long(a), "That leaves three full business days before the meeting date. " + skip(b)]], "The Open Meetings Act does not define \"business day.\" This uses the definition in the Public Information Act. Emergency meetings need only one hour."); }
      if (k === "claim") { const x = new Date(d); x.setMonth(x.getMonth() + 6); if (x.getDate() !== d.getDate()) x.setDate(0); table(out, [["Written notice of claim due by", long(x), "A city charter or ordinance may set a shorter time. Send it as soon as you can."]]); }
    };
    ["dl-kind", "dl-date"].forEach(i => $(i).addEventListener("input", run)); run();
  }
  /* Records request builder */
  if ($("rr-out")) {
    const P = window.GT_PRESETS;
    const make = () => {
      const a = val("rr-agency"), agency = a === "other" ? (val("rr-other") || "[name of agency]") : a; $("rr-other-wrap").hidden = a !== "other";
      const addr = { "City of Kenedy": "Send to: citysecretary@kenedytx.gov, or City Secretary, 303 West Main Street, Kenedy, TX 78119. Call (830) 583-2230 to confirm the designated address.", "Karnes County": "Send to: public.records@co.karnes.tx.us. Call the county to confirm the designated address." }[a] || "Find the designated address on the agency's website or in the Attorney General's contact database."; $("rr-addr").textContent = addr;
      const on = [...document.querySelectorAll("[data-rr]")].filter(c => c.checked).map(c => c.dataset.rr), what = val("rr-what") || "[describe the records by name, subject, people and place]";
      const L = ["Subject: Public information request, Government Code Chapter 552", "", "To the Officer for Public Information, " + agency + ":", "", "Under the Texas Public Information Act, I request the following records:", "", what, "", "Date range: " + (val("rr-dates") || "[start date] to [end date]") + "."];
      L.push("", { email: "Please send electronic copies by email, in their native format where possible.", inspect: "I would like to look at these records in person. Please tell me when they will be ready.", sheet: "Please provide data in spreadsheet form (.xlsx or .csv) if it exists in a database or spreadsheet." }[val("rr-format")]);
      if (on.includes("device")) L.push("", "This request includes messages about official business on any device or account, public or personal. Please ask each named person to search private devices and accounts, as Section 552.233 allows.");
      if (on.includes("waive")) L.push("", "I ask that charges be waived under Section 552.267 because releasing these records primarily benefits the general public.");
      if (on.includes("cap")) L.push("", "If charges will be more than $40, please send the itemized estimate required by Section 552.2615 before doing the work, and tell me about any less costly way to view the records.");
      if (on.includes("rolling")) L.push("", "If some records are ready before others, please release them as they become available. If you believe part of a record is confidential, please release the rest now.");
      if (on.includes("keep")) L.push("", "Please save all of these records while my request is open, including any on personal devices. See Local Government Code Section 202.002.");
      L.push("", "The law requires you to produce these records promptly, which means as soon as possible and without delay. If you cannot do that within ten business days, please send me the written notice and date that Section 552.221(d) requires. If you have no records that match, please tell me in writing by the tenth business day, as Section 552.221(f) requires.", "", "Thank you,", val("rr-name") || "[your name]", val("rr-contact") || "[email or mailing address]");
      $("rr-out").value = L.join("\n");
    };
    P.forEach((p, i) => $("rr-preset").add(new Option(p[0], i)));
    $("rr-preset").addEventListener("change", () => { const p = P[+$("rr-preset").value]; if (p && p[1]) $("rr-what").value = p[1]; make(); });
    $("records-request").addEventListener("input", make); make();
    $("rr-copy").onclick = e => window.copyText($("rr-out").value, e.target, $("rr-out")); $("rr-save").onclick = () => save("public-information-request.txt", $("rr-out").value);
  }
  /* Letters */
  if ($("lt-kind")) {
    const L = window.GT_LETTERS; let g, last = "";
    L.forEach((x, i) => { if (x.group !== last) { g = document.createElement("optgroup"); g.label = last = x.group; $("lt-kind").append(g); } g.append(new Option(x.name, i)); });
    const fill = () => {
      const x = L[+$("lt-kind").value]; $("lt-to").textContent = x.to; $("lt-tip").textContent = x.tip; $("lt-subject-label").textContent = x.subject; $("lt-facts-label").textContent = x.facts; $("lt-ask-label").textContent = x.ask;
      const f = { name: val("lt-name") || "[your name]", contact: val("lt-contact") || "[your address, phone or email]", agency: val("lt-agency") || "[agency or person]", date: val("lt-date") ? parse(val("lt-date")).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) : "[date]", subject: val("lt-subject") || "[" + x.subject.toLowerCase() + "]", facts: val("lt-facts") || "[" + x.facts.toLowerCase() + "]", ask: val("lt-ask") || "[" + x.ask.toLowerCase() + "]", today: new Date().toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) };
      $("lt-out").value = ("{today}\n\n{agency}\n\n" + x.body + "\n\n{name}\n{contact}").replace(/\{(\w+)\}/g, (_, k) => f[k]);
    };
    $("letters").addEventListener("input", fill);
    const h = /letter=([\w-]+)/.exec(location.hash); if (h) { const i = L.findIndex(x => x.id === h[1]); if (i >= 0) { $("lt-kind").value = i; $("letters").scrollIntoView(); } } fill();
    $("lt-copy").onclick = e => window.copyText($("lt-out").value, e.target, $("lt-out")); $("lt-save").onclick = () => save(L[+$("lt-kind").value].id + ".txt", $("lt-out").value);
  }
  /* Tax estimate */
  if ($("tx-value")) {
    const R = window.GT_RATES, money = n => n.toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
    const run = () => {
      const v = Math.max(0, +val("tx-value") || 0), home = $("tx-home").checked, old = $("tx-old").checked, full = $("tx-dv").checked; $("tx-old").disabled = !home; $("tx-dv").disabled = !home;
      let ex = home ? 140000 + (old ? 60000 : 0) : 0, now = 0, none = 0, school = 0;
      for (const r of R) { const t = Math.max(0, v - (r.school ? ex : 0)) * r.rate / 100; none += v * r.rate / 100; now += t; if (r.school) school += t; }
      if (home && full) { now = 0; school = 0; }
      table($("tx-out"), [["Estimated yearly bill", money(now), "School district share: " + money(school)], ["With no exemption", money(none)], ["What the exemptions save", money(none - now)]], "An estimate for a home inside the City of Kenedy and Kenedy ISD, using the rates listed on the Karnes County Appraisal District home page on December 22, 2026. It leaves out local optional exemptions, school tax freezes and the 10 percent cap. Your tax bill has the exact amount.");
    };
    $("tax-estimate").addEventListener("input", run); run();
  }
  /* Exemption screener */
  if ($("exemption-screen")) {
    const run = () => {
      const c = k => $("ex-" + k).checked, r = [];
      if (c("own") && c("live")) r.push(["Residence homestead", "$140,000 off for school taxes and a 10 percent yearly cap. File Form 50-114. Late filing goes back two years.", "Tax Code 11.13, 11.431"]);
      if (c("live") && c("heir")) r.push(["Heir property homestead", "File with an affidavit, the prior owner's death certificate and a recent utility bill. You do not need a deed in your name.", "Tax Code 11.13(h), 11.41(c), 11.43"]);
      if (c("live") && c("mobile")) r.push(["Manufactured home homestead", "Bring the state statement of ownership or proof of purchase, even if you rent the lot.", "Tax Code 11.432"]);
      if (c("live") && c("old")) r.push(["65 or older", "You get another $60,000 off for school taxes and a limit on how high they can go. Ask about local freezes and about paying in four installments.", "Tax Code 11.13(c), 11.26, 31.031"]);
      if (c("live") && c("dis")) r.push(["Disability homestead", "You get the same $60,000 and limit. You cannot use both this and the over-65 exemption for the same tax.", "Tax Code 11.13(c), 11.26"]);
      if (c("va") && !c("va100")) r.push(["Disabled veteran", "$5,000 to $12,000 off one property, depending on your rating. Late filing goes back five years. Form 50-135.", "Tax Code 11.22, 11.439"]);
      if (c("live") && c("va100")) r.push(["100 percent disabled veteran", "No property tax on the home. Bring the VA award letter.", "Tax Code 11.131"]);
      if (c("live") && c("spouse")) r.push(["Surviving spouse", "A husband or wife who has not remarried may be able to keep or get an exemption. This covers spouses of disabled veterans, service members and first responders who died.", "Tax Code 11.131(c), 11.133, 11.134"]);
      if (c("ag")) r.push(["Agricultural or wildlife appraisal", "The land is taxed on what it can produce if it has been used for farming or ranching in five of the last seven years. Apply by April 30.", "Tax Code 23.51, 23.54"]);
      if (c("solar")) r.push(["Solar or wind device", "The value it adds is exempt. Form 50-123.", "Tax Code 11.27"]);
      if (c("biz")) r.push(["Business personal property", "The first $125,000 of business equipment and stock is not taxed. There are limits for related businesses.", "Tax Code 11.145"]);
      if (r.length) table($("ex-out"), r.map(x => [x[0], x[1], x[2]]), "Take this list to the Karnes County Appraisal District, (830) 780-2433. Filing is free. There are other rules for each one, so ask before you file."); else $("ex-out").textContent = "Check what applies to you.";
    };
    $("exemption-screen").addEventListener("input", run); run();
  }
  /* Comment timer */
  if ($("ct-clock")) {
    let left = 180, t = null, total = 180; const draw = () => { $("ct-clock").textContent = Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0"); $("ct-clock").classList.toggle("low", left <= 30); };
    const words = () => { const n = val("ct-text").split(/\s+/).filter(Boolean).length, s = Math.round(n / 135 * 60); $("ct-words").textContent = n ? n + " words, about " + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") + " at a normal speaking pace." + (s > total ? " Cut about " + Math.ceil((s - total) / 60 * 135) + " words." : "") : ""; };
    const stop = () => { clearInterval(t); t = null; $("ct-go").textContent = "Start"; };
    $("ct-go").onclick = () => { if (t) return stop(); if (left <= 0) left = total; $("ct-go").textContent = "Pause"; const end = Date.now() + left * 1000; t = setInterval(() => { left = Math.max(0, Math.round((end - Date.now()) / 1000)); draw(); if (!left) stop(); }, 200); };
    $("ct-reset").onclick = () => { stop(); left = total; draw(); }; $("ct-min").addEventListener("input", () => { total = Math.max(1, Math.min(10, +val("ct-min") || 3)) * 60; stop(); left = total; draw(); words(); }); $("ct-text").addEventListener("input", words); draw();
  }
  /* Evidence log: lives in this tab only */
  if ($("ev-body")) {
    const cols = ["Date of event", "What happened", "Source or document", "How you got it, and when", "Proves or only suggests", "Still need"], body = $("ev-body");
    const add = (v = []) => { const r = body.insertRow(); cols.forEach((c, i) => { const n = document.createElement("input"); n.type = i ? "text" : "date"; n.setAttribute("aria-label", c); n.value = v[i] || ""; r.insertCell().append(n); }); };
    add(); add(); add(); const rows = () => [...body.rows].map(r => [...r.querySelectorAll("input")].map(i => i.value));
    $("ev-add").onclick = () => add(); $("ev-sort").onclick = () => { const d = rows().sort((a, b) => (a[0] || "9") < (b[0] || "9") ? -1 : 1); body.textContent = ""; d.forEach(add); };
    // A leading apostrophe keeps spreadsheet programs from reading typed text as a formula.
    $("ev-save").onclick = () => save("evidence-log.csv", "\ufeff" + [cols, ...rows().filter(r => r.some(Boolean))].map(r => r.map(c => '"' + (/^[=+\-@]/.test(c) ? "'" : "") + c.replace(/"/g, '""') + '"').join(",")).join("\r\n"), "text/csv");
    addEventListener("beforeunload", e => { if (rows().some(r => r.some(Boolean))) e.preventDefault(); });
  }
})();
