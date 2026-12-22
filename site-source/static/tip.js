(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const config = window.GOT_TEA_CONFIG || {};
  const form = $("tip-form");
  if (form) {
    const recipient = String(config.editorialEmail || "");
    const active = /^[^\s@?&#]+@[^\s@?&#]+\.[^\s@?&#]+$/.test(recipient);
    const fields = $("tip-fields"), status = $("form-status"),
      identity = $("named-fields"), name = $("tip-name"), email = $("tip-email"),
      draft = $("tip-draft"), draftText = $("draft-text");
    const showStatus = (message, type = "") => { status.textContent = message; status.className = "status " + type; };
    const syncIdentity = () => {
      const named = form.querySelector('input[name="identity"]:checked')?.value === "named";
      identity.hidden = !named; name.disabled = !named; email.disabled = !named; name.required = named;
      if (!named) { name.value = ""; email.value = ""; }
    };
    form.querySelectorAll('input[name="identity"]').forEach(x => x.addEventListener("change", syncIdentity));
    syncIdentity();
    fields.disabled = !active;
    const subject = "Got Tea? Local government tip";
    const prepare = () => {
      if (!active || !form.reportValidity()) return null;
      const data = new FormData(form);
      const get = (key) => String(data.get(key) || "").trim();
      const named = get("identity") === "named";
      const body = [
        "LOCAL GOVERNMENT TIP",
        "Governmental body: " + get("agency"),
        "Type of concern: " + get("topic"),
        "Date or period: " + (get("when") || "Not provided"),
        "Basis of knowledge: " + get("basis"),
        "Reporter: " + (named ? get("name") : "Name withheld in report"),
        ...(named && get("email") ? ["Preferred contact: " + get("email")] : []),
        "", "What happened:", get("summary"),
        "", "Public evidence or leads:", get("evidence") || "Not provided",
        "", "Publication considerations:", get("risk") || "Not provided",
        "", "I am sharing this tip in good faith. Please check it before you use it."
      ].join("\r\n");
      draftText.value = body;
      draft.hidden = false;
      return body;
    };
    const openDraft = (body) => {
      const base = "mailto:" + recipient + "?subject=" + encodeURIComponent(subject);
      const url = base + "&body=" + encodeURIComponent(body);
      if (url.length > 1800) {
        showStatus("Your report is ready below. Because it is long, copy the full message and paste it into the email draft. Nothing has been sent.");
        draftText.focus(); draftText.select();
        // Do not launch a partial message silently. The user can open an empty draft below.
        return;
      }
      showStatus("Your email app should open with the draft. Review it and press Send there. Nothing has been sent by this website.");
      location.href = url;
    };
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const body = prepare();
      if (body !== null) openDraft(body);
    });
    $("copy-tip").addEventListener("click", async () => {
      const body = prepare();
      if (body === null) return;
      try {
        await navigator.clipboard.writeText(body);
        showStatus("Report copied. Open your email app or webmail, address it to " + recipient + ", and paste the message. Nothing has been sent.");
      } catch {
        draftText.focus(); draftText.select();
        showStatus("Your report is ready below. Select and copy the text into your email app. Nothing has been sent.");
      }
    });
    $("copy-draft").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(draftText.value); showStatus("Draft copied. Paste it into your email message. Nothing has been sent."); }
      catch { draftText.focus(); draftText.select(); showStatus("Select and copy the draft below. Nothing has been sent."); }
    });
  }
})();
