# Xiaoyun Huang — Academic Portfolio

A lightweight, static academic portfolio for **Xiaoyun Huang**, PhD in Digital Linguistics (Technical University of Darmstadt). The site is built from one CV plus the approved follow-up answers, and is ready to deploy to GitHub Pages.

> Status: built and validated locally. **Not published yet** — no GitHub repository has been created and nothing has been pushed.

## What is here

| Path | Purpose |
|---|---|
| `index.html` | The complete, generated single-page site (open it directly or serve it). |
| `data/*.json` | Single source of truth for all content: `profile`, `education`, `experience`, `publications`, `talks`, `skills`, `training`. |
| `templates/index.html` | HTML shell with placeholders; section markup is rendered by `scripts/build.py`. |
| `templates/cv.html` | Print stylesheet and tokens for the classic CV PDF. |
| `templates/og-card.html` | Source card for the 1200 × 630 Open Graph image. |
| `assets/` | `css/styles.css`, `js/main.js`, self-hosted fonts (`fonts/`, SIL OFL), `images/` (favicon, OG image). |
| `downloads/xiaoyun-huang-cv.pdf` | Public 2-page classic CV (generated; no phone or street address; includes manuscripts under review). |
| `scripts/` | `build.py` (site), `build_cv.py` (PDF via headless Chrome/Edge), `validate.py` (checks → `checks/site.md`), `fetch_fonts.py` (re-download fonts). |
| `docs/` | Content audit, design decisions, deployment guide, maintenance guide, privacy checklist. |
| `checks/` | Recorded check results (`site.md`, `content.md`, `qa.md`). |
| `AGENTS.md`, `CONTEXT.md` | Short route files so a maintainer or agent can pick the project up cold. |

The original source CV (`../cv (20).pdf`) sits **outside** this project folder and is intentionally not part of the repository or the published site.

## Quick start (local preview)

```powershell
# from xiaoyun-huang-portfolio/
python -m http.server 8000
# then open http://localhost:8000/
```

The site also works when `index.html` is opened directly from disk (all content is static HTML; JavaScript is progressive enhancement only).

## Editing content

1. Edit the relevant file in `data/` (UTF-8 JSON). Keep titles as plain text; a few fields allow `<em>…</em>` for italics.
2. Rebuild the page:

   ```powershell
   python scripts/build.py
   python scripts/validate.py
   ```

3. If the change touches public CV content, rebuild the PDF too:

   ```powershell
   python scripts/build_cv.py
   ```

4. Commit the changed `data/` files, regenerated `index.html` and — if it changed — `downloads/xiaoyun-huang-cv.pdf`. Do not commit a local thesis PDF; the thesis is hosted externally through `profile.thesis_url`.

The validator writes `checks/site.md`; its first line is `pass` or `fail: …`. It checks content invariants, internal anchors, local resources, metadata, JSON-LD and privacy deny-lists on both the page and the PDF. The literal private strings for that deny-list (street, phone, hidden manuscript titles) live in `../.privacy-deny.txt`, **outside** the repository; without that file (for example in CI) the value-based scan is skipped, a note is recorded, and the generic checks still run.

## Content rules already applied

- No phone number and no street address anywhere on the site or in the public PDF.
- E-mail, ORCID iD (`0000-0002-2079-7219`) and LinkedIn are published with approval.
- PhD completed **September 2026** (the source CV's 03/2027 end date is superseded). The dissertation is listed as completed.
- Manuscripts **under review are hidden from the website** (`show_on_website: false` in `data/publications.json`) but kept in the downloadable CV, as approved.
- All five seminars are listed individually with their contact hours.
- The website prose is written in the first person ("I" / "My"): hero intro, About paragraphs, dissertation note and section copy. Bibliographic citations keep the author name as published.
- The thesis link is an external pCloud share configured as `profile.thesis_url`; the 90 MB thesis PDF is not stored in or committed to this repository. External links open in a new tab with `rel="noopener noreferrer"` and without a `download` attribute.
- Dissertation annotation brackets are literal characters inside the highlighted spans, so they wrap correctly with the title on every screen width.
- The website wording is derived only from the CV plus approved answers; no invented metrics, testimonials, photos or projects. See `docs/content-audit.md`.

## Features

- Editorial "annotated page" design: warm paper / ink palette, vermilion accent, serif display type, annotation-style hero card.
- Light and dark themes (respects system preference; toggle persists in `localStorage`).
- Responsive sticky header with a mobile menu and scroll-spy navigation.
- Facts computed from data; talks filter (All / Accepted for 2027 / Presented); copy-email button.
- Reveal animations that respect `prefers-reduced-motion`; complete content without JavaScript.
- SEO: title, description, Open Graph, Twitter card, JSON-LD `Person`; canonical/OG image/sitemap are added automatically once `site_url` is set.
- No runtime third-party requests: fonts are self-hosted, no analytics, no cookies, no tracking.

## Deployment

Nothing is published. Step-by-step instructions (GitHub Pages project site or user site, custom domain, troubleshooting, alternatives) are in `docs/deployment-guide.md`. Short version:

1. Create an empty GitHub repository.
2. `git init`, commit, add the remote, push `main`.
3. Repository → Settings → Pages → Source: **Deploy from a branch** → `main` / `/(root)`. (Or use the included GitHub Actions workflow with Source: **GitHub Actions**.)
4. Set `"site_url"` in `data/profile.json` to the final URL (e.g. `https://<user>.github.io/xiaoyun-huang-portfolio/`), run `python scripts/build.py`, commit and push.

## Rebuilding the CV PDF and OG image

- `scripts/build_cv.py` needs Google Chrome or Microsoft Edge (headless printing). Set `CHROME_PATH` if the browser is not auto-detected. The generated PDF is already committed, so this is only needed after editing CV content.
- `assets/images/og-image.png` is rendered from `templates/og-card.html`; see `docs/maintenance-guide.md` for the command.
- Thesis: edit `profile.thesis_url` in `data/profile.json` to the desired https URL (currently the pCloud share) or a relative local path, then run `python scripts/build.py` and `python scripts/validate.py`. External links get a new tab, an external-link icon and no `download` attribute; local paths get `download`. No local thesis PDF is included.
- Fonts: `python scripts/fetch_fonts.py` re-downloads the five woff2 files and their OFL licences into `assets/fonts/`.

## Licence notes

- Website code and content: © Xiaoyun Huang. All rights reserved unless a licence is added.
- Fonts: Newsreader, Inter and JetBrains Mono are used under the **SIL Open Font License 1.1**; licence texts are in `assets/fonts/OFL-*.txt`.