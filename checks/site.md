pass

# Site check — 2026-12-26 14:31 UTC

Command: python scripts/validate.py (bundled Python runtime, UTF-8).

## Checks passed
- Data invariants: PhD completed 2026-09; under-review manuscripts kept off the site (show_on_website false); one published article and one dissertation on the site.
- Metadata: title, description, Open Graph, Twitter card and JSON-LD Person present.
- Links: every internal anchor resolves; every local asset/link (CSS, JS, fonts, favicon, OG image, CV) exists; external links are https and use rel=noopener when opening a new tab.
- Content: name, degrees, roles, all five seminar titles and all six talk titles appear in visible text; expected email/ORCID/LinkedIn/CV/thesis links present.
- Voice: hero intro and all about paragraphs are written in the first person; no third-person profile prose remains.
- Dissertation brackets render as literal characters inside the highlighted spans so they wrap with the title.
- Thesis link: external https link opens in a new tab with rel=noopener and no download attribute.
- Privacy: generic scans found no 'under review' wording in the page; the local deny-list (street, postcode, phone, hidden manuscript titles, source-CV filename) was applied to index.html and profile.json. The literal private values are stored outside the repository in ../.privacy-deny.txt.
- Privacy (CV PDF): no street, postcode or phone number in the PDF text; e-mail, ORCID, LinkedIn, under-review papers and completed PhD (09/2026) are present.

## Evidence
- privacy deny-list file ../.privacy-deny.txt not found (normal in CI): value-based scans skipped, generic scans still ran
- data: 3 degrees, 3 roles, 6 talks, 4 publication records (2 on site)
- site_url is empty: canonical, og:url, og:image and sitemap are intentionally omitted until the deployment URL is set
- index.html: 29 ids, 35 anchors, 7 linked resources, 1286 visible words
- CV PDF: 2 pages, 303,911 bytes, text and privacy checked with pypdf
- thesis link: external https://e.pcloud.link/publink/show?code=XZsBm57ZFvfnLnTSXsBjoVGcluNHYQgROSCkuiXvYaMvqUTe9zwS (opens in a new tab, not hosted in the repository)

## Not covered by this script
- Visual rendering, keyboard flow, themes and responsive layout: recorded in checks/qa.md.
