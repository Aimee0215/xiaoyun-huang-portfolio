pass

# QA record — 18 December 2026

## Automated checks (on the final files)

- `python scripts/build.py` — exit 0, wrote `index.html` (43,323 bytes on disk after the latest rebuild).
- `python scripts/validate.py` — exit 0; `checks/site.md` first line `pass`. Checks: data invariants, metadata (description, OG, Twitter, JSON-LD Person), all 35 anchors and 7 linked resources resolve, required visible strings (name, degrees, roles, 5 seminar titles, 6 talk titles, e-mail/ORCID/LinkedIn/CV links), privacy deny-list on `index.html` and PDF, no mention of under-review papers on the site, PDF 2 pages with required/forbidden text checks, and external thesis link security attributes.
- `node --check assets/js/main.js` — exit 0.
- Local HTTP preview (Python `http.server` on 127.0.0.1, ephemeral port): `/`, `/index.html`, `/assets/css/styles.css`, `/assets/js/main.js`, the Newsreader woff2, `og-image.png`, `favicon.svg` and the CV PDF all returned HTTP 200 with non-zero bodies. `robots.txt` and `sitemap.xml` return 404 while `site_url` is empty, as designed (they are generated when `site_url` is set). Python's simple server sends the woff2 as `application/octet-stream`; GitHub Pages serves `font/woff2` and browsers accept both.
- `pypdf` inspection of `downloads/xiaoyun-huang-cv.pdf`: 2 pages; text includes "Under review" (2 manuscripts), "Completed September 2026", e-mail, ORCID, LinkedIn; three clickable URI annotations (mailto, ORCID, LinkedIn); no phone, street, postcode or source-CV filename; metadata Title "Xiaoyun Huang — Curriculum Vitae".
- No runtime third-party URLs in `index.html`; fonts and scripts are local.

## Rendered review (headless Chrome, 18 Dec 2026)

Captures were full-length viewport screenshots stored outside the repository (they are QA evidence, not deliverables):

| Capture | Viewport | File | SHA-256 |
|---|---|---|---|
| Desktop light | 1440 × 10000 | desktop-light-full.png | a2d9a69139403f16331c5b67dfd1e1e9f536eef49ee2b828db4bcc2e4aeb6aa2 |
| Desktop dark | 1440 × 10000 | desktop-dark-full.png | f2edf456a767c0a13e910c3f770781fd89e88336b0f1c06ab97d5b7fe144d37f |
| Mobile light | 390 × 9500 | mobile-light-full.png | e3227a0fe873bc581822ccda65ba207a3cc61d2d8c0dd45c334f06ae753ea561 |
| Mobile dark | 390 × 9500 | mobile-dark-full.png | 23966935b0444cbdf24c3f3e300a793f91be8756ac6a193f9d0a102fa480288f |

Reviewed in the captures: hero (name, intro, specimen card, facts strip), About + profile card, Research cards + dissertation panel, Publications, Talks + filters, Experience timeline + seminar rows, Education cards, Skills, beginning of Training; light and dark themes. Additional captures were inspected at segmented crops (desktop light) for typography and spacing. The OG image was rendered and visually reviewed at 1200 × 630.

Findings fixed after the captures:

1. Annotation brackets on the hero specimen used absolutely positioned pseudo-elements, which misplaced the closing bracket when a highlighted phrase wrapped across lines. Replaced with inline pseudo-elements (bracket characters flow with the text) and `box-decoration-break: clone`. **Superseded by the follow-up below: brackets are now literal inline characters inside the highlighted spans.**
2. Accepted-talk badge contrast was 4.38:1 in light mode. Badge text now uses `--accent-strong`: 6.11:1 light / 7.19:1 dark (computed).

Capture limits (honest scope):

- The screenshot viewport ended at 10,000 px (desktop) / 9,500 px (mobile); the end of Training, the Contact section and the footer lay below the fold and were **not** visually captured. They were verified structurally (HTML generation, validation, CSS review) only.
- Reveal-on-scroll animations do not finish reliably under headless virtual time: some captures show a reveal block blank even though the element already carries `is-visible` (confirmed with an instrumented page). In a normal browser the 0.75 s animation completes; `prefers-reduced-motion` and no-JS paths show content immediately. Treat blank blocks in the screenshots as a headless artefact.
- Headless Chrome's minimum window width made the 390 px capture an indicative (clipped) view rather than an exact device emulation. Responsive rules were reviewed against the stylesheet at ≤1040 / ≤820 / ≤760 / ≤680 / ≤600 px; no fixed width above ~330 px was found in the mobile rules.
- Interactive controls (theme toggle, mobile menu open/close, talk filters, copy-email) were syntax-checked and reviewed in code but **not clicked in a live browser** during this run because the headless browser could not be relaunched for an interactive session.

## Residual manual checks before first publish (≈5 minutes)

1. Serve locally and open at 1440 px, ~1024 px and 390 px (DevTools device mode): check footer/contact rendering, no horizontal scroll, hero specimen, wrapped brackets.
2. Toggle theme, reload (persistence), open/close mobile menu with mouse and Escape, click all nav links, apply each talk filter, press "Copy email".
3. Tab through the header and main content; confirm the focus ring is visible and the skip link works.
4. With reduced motion emulated, confirm all sections are visible immediately.
5. Open the downloaded CV PDF and confirm the 2-page layout and clickable links. Follow a "Download thesis" link from all four locations and confirm the external pCloud thesis page opens in a new tab.

## Follow-up update — later on 18 December 2026

Applied owner feedback after the captures above:

1. **First-person voice:** hero intro, all About paragraphs, `seo.description` and the dissertation note now use "I"/"My". Citations keep published author names. Validator enforces first-person profile copy and rejects third-person self-reference patterns.
2. **Bracket rendering:** removed `.anno::before`/`.anno::after` entirely. Dissertations spans in `index.html` now contain literal `[COVID-19 Political Cartoons]` and `[U.S. and German Media Discourse]` inside `<span class="anno">`, so brackets are normal inline characters and wrap with their words at every width.
3. **Thesis link:** added `profile.thesis_url`; four "Download thesis" links (hero, Research panel, Publications dissertation entry, Contact). It originally pointed to a local PDF; on 26 December 2026 it was changed to the owner's external pCloud share and the 90 MB local file was removed.

Checks after the follow-ups: `python scripts/build.py` wrote `index.html` (43,323 bytes); `python scripts/validate.py` → `PASS` (29 ids, 35 anchors, 7 linked resources, 1,286 visible words; CV PDF unchanged at 2 pages / 303,911 bytes; thesis link is external pCloud URL, opens in a new tab with `rel="noopener noreferrer"`, no `download` attribute). `node --check assets/js/main.js` was not re-run because JavaScript was not changed. **No new visual captures were taken after these edits**; the browser parts of the residual list above (including wrapping brackets and the four external thesis links) still need a quick manual look before publishing. The pCloud share is the owner's to confirm public.