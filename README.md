# Got Tea? — Kenedy / Karnes County

A lightweight, independent editorial watchdog site. Plain HTML, CSS and JavaScript; no build process, database, tracking scripts or external fonts. The project can be served directly from a GitHub Pages repository. The site comes with no allegations, fabricated reports, operator identity, or third-party form service.

## Publish on GitHub Pages

1. Create the dedicated GitHub organization or account intentionally associated with this project. Enable multifactor authentication. Consider the visibility of your profile, repository owner, contributors, commit author metadata, and any domain registration. A separate account is a way to separate brands, not a promise of anonymity. Set a suitable GitHub-provided no-reply commit address.
2. Create an empty public repository named `got-tea-karnes` (or your preferred name). The repository is only for website code and approved public reporting.
3. Extract this package and upload the contents of `got-tea-karnes/`, including the hidden `.nojekyll` file, to the root of the new repository. Commit to `main`.
4. In the repository settings, select **Pages → Build and deployment → Deploy from a branch → main → /(root)**. Save. Wait for the published URL to appear. Verify HTTPS.
5. Review the website on a phone and computer. Share the Pages URL only after the launch checks below.

Official GitHub documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

## Email-based tip desk (no external form service)

The tip form is a local message builder. It prepares an email to `gotteakenedy@proton.me` and opens the visitor's email app using a mailto link. The visitor reviews and sends the email. There is no web form relay, API key, endpoint, or form service submission limit.

- Set the deliberately public editorial address in `assets/config.js` and update the visible fallback links if the inbox changes.
- If a visitor has no configured email app, or has a lengthy report, the form offers a full copyable message and a blank email link. Pasting the report into webmail is also supported. Browser and email app behavior varies; the website cannot confirm delivery.
- Withholding a name omits the name and optional contact fields from the generated body, but does not mask the sender's email address or configured sender name. Ordinary email does not guarantee anonymity or end-to-end encryption. The site must not advertise anonymous or protected submission.
- The page does not intentionally store or transmit form entries. Opening an email draft hands the report to the visitor's email app; copying places it in their clipboard. The recipient and email service process the message if sent.
- Keep the dedicated inbox restricted with MFA and documented access and retention rules. Review risks before accepting highly sensitive information. Do not place private reports, raw attachments, or credentials in Git or a public issue tracker.
- Test short named and name-withheld sample reports, the copy workflow, a long report, and a device with no configured email handler after deployment. Send only synthetic test data.

No file uploads are included. Links, descriptions, file metadata and document content can reveal identity.

## Operating the editorial site

Keep tip intake separate from case publishing. Never put raw tips in Git. For each concern, create a restricted case file outside Git with the following:

- internal case ID; received date; source access preference; privacy risk
- specific, testable claim; public-interest relevance; jurisdiction; primary record leads
- chronology; evidence log; verification / counter-evidence; legal or policy context
- affected party's response or documented request for response
- editorial decision, legal review when warranted, and approved redactions

Use statuses: received → triage → records review → corroboration → response requested → review → publish / decline / defer.
Do not publish a list of received or unverified accusations. The public investigations page intentionally starts empty.

When an independently reviewed investigation is ready, duplicate `report-template.html` into a new sensibly named HTML file. Replace all placeholders, use actual source links and verify redactions. Add a link and neutral summary to `investigations.html`. For each public report, state what is known, unknown and disputed; no implication of misconduct should exceed the evidence. Date substantive corrections.

## File map

- `index.html` — editorial homepage
- `resources.html` — citizen guides, official links and local-only TPIA request generator
- `tip.html` — local email draft builder
- `investigations.html` — public archive, no placeholder accusations
- `about.html` — editorial standards, process, corrections and privacy
- `report-template.html` — unpublished report skeleton (no claims)
- `assets/site.css` — shared responsive visual system
- `assets/site.js` — request generator, guide filter, privacy-aware tip UI
- `assets/config.js` — public configuration only

## Local preview

From the extracted site root: `python3 -m http.server 8000`. Open http://localhost:8000 in a browser. No other dependencies or build steps are needed.

## Initial launch checks

- [ ] Dedicated owner identity, public repo metadata and commit metadata reviewed.
- [ ] Local guides checked against current state law, local charter/ordinances/policy and current contact information.
- [ ] Editorial reviewer and documented conflict-of-interest approach in place.
- [ ] Dedicated restricted Proton Mail inbox verified.
- [ ] Intake privacy and retention notice reflect real operational practices.
- [ ] Synthetic named and name-withheld email drafts and delivery verified end-to-end.
- [ ] Mobile/desktop checks performed using the actual published URL.
- [ ] No sensitive records or identifying source information committed to Git.
- [ ] Confirm official-source links periodically.

Initial resource sources were checked December 22, 2026. The site explains common procedures rather than asserting specific unverified local internal workflows. General information only; not legal advice.
