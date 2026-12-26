# Maintenance guide

The site is deliberately small: static HTML, one stylesheet, one small script, and JSON files that generate the page and the CV PDF.

## Commands (run from the project root)

| Command | What it does |
|---|---|
| `python scripts/build.py` | Reads `data/*.json` and `templates/index.html`, writes `index.html` (and `robots.txt` + `sitemap.xml` when `site_url` is set). |
| `python scripts/build_cv.py` | Rebuilds `downloads/xiaoyun-huang-cv.pdf` from the same JSON via headless Chrome/Edge. |
| `python scripts/validate.py` | Runs content/link/privacy checks and writes `checks/site.md`; exits non-zero on failure. |
| `python scripts/fetch_fonts.py` | Re-downloads the self-hosted woff2 fonts and OFL licences. |
| `python -m http.server 8000` | Serves the folder for local preview at http://localhost:8000/. |

Use Python 3.10 or newer (the scripts use standard-library features from 3.9+). `validate.py` uses `pypdf` for PDF text checks when it is installed and simply notes the skip when it is not. If `python` is not on PATH, use `py -3` or the Python runtime that ships with your tools.

Typical loop after changing content:

```powershell
python scripts/build.py
python scripts/build_cv.py      # only when public CV content changed
python scripts/validate.py
```

## Edit content, not HTML

Never edit `index.html` by hand — it is generated and will be overwritten. Edit `data/*.json`, then rebuild. `templates/index.html` is only the shell (head, header placeholder, main placeholders, footer, script tag); section markup lives in the render functions of `scripts/build.py`. For design-only changes, edit `assets/css/styles.css` or `assets/js/main.js` and reload — no rebuild is needed for CSS/JS.

### `data/profile.json`

- `name`, `title`, `tagline`, `location`, `email`, `profiles.orcid`, `profiles.linkedin` — identity and approved contact details.
- `site_url` — final public URL (with trailing slash) or `""`. Setting it adds canonical/OG URL/OG image and writes `robots.txt` + `sitemap.xml` on the next build.
- `cv_url` — path to the PDF (default `downloads/xiaoyun-huang-cv.pdf`).
- `thesis_url` — URL of the thesis. Currently the owner's external pCloud share (https). Linked from the hero card, Research panel, Publications entry and Contact section. External URLs open in a new tab with `rel="noopener noreferrer"`, no `download` attribute and an external-link icon; a relative local PDF path uses the `download` attribute. No thesis PDF is committed.
- Voice: `hero.intro`, every `about` paragraph and the dissertation `note` are first-person; `scripts/validate.py` fails if third-person profile prose is reintroduced.
- `seo.title` / `seo.description` — browser title, meta description, Open Graph/Twitter text.
- `hero.eyebrow`, `hero.role`, `hero.intro` — hero copy.
- `about` — array of paragraphs (the first gets the decorative drop cap).
- `research_interests` — chips in the About card.
- `research_themes` — four cards in Research (`title`, `text`).
- `dissertation` — `publication_id` points at the entry in `publications.json` (title is reused from there), plus `eyebrow`, `note`, `tags`, `status`.
- `beyond` — label, intro line, list of interests.
- `updated` — the "Last updated" text in the footer.

### `data/education.json`

`entries` in display order. Fields: `id`, `degree`, `institution`, `location`, `start`, `end` (`"YYYY-MM"`), `status`, `status_label` (shows a "completed" badge when non-null), `focus` (or null), `dissertation_id` (pulls the title from `publications.json`), `note` (used by the PDF builders). The hero "PhD in Digital Linguistics, TU Darmstadt" fact comes from the first entry.

### `data/experience.json`

`entries` in display order. Fields: `role`, `organization`, `location`, `start`, `end` (`end: null` renders "Present" in the PDF; the date logic in the site falls back to "Present" too), `highlights`. Each highlight has `label` (bold lead-in or null), `text`, and optional `seminars` (`[{"title": "...", "hours": 24}]`). The hero "seminars" count adds up all `seminars` entries.

### `data/publications.json`

Each entry: `id`, `type` (`"journal-article"` or `"dissertation"`), `status` (`"published"`, `"under-review"`, `"completed"`), `status_label`, `year`, `authors`, `title` (may contain `<em>…</em>`), `venue`, optional `volume`, `issue`, `pages`, `note`, `show_on_website`.

- `show_on_website: false` hides the entry from the website only. The PDF still includes it (the PDF groups entries by status: Under review → Doctoral dissertation → Published).
- The website sorts visible entries newest first. To add a paper, append an entry and rebuild both outputs.

### `data/talks.json`

`entries` in display order. `year`, `status` (`"accepted"` or `"presented"`), `type` (`"oral"` or `"poster"`), `title`, `event`, `location`. Counts and filter chips are computed, so new talks appear automatically. 2027 entries currently sit first; keep reverse-chronological order by hand.

### `data/skills.json`

`groups` = array of `{title, items:[{name, detail}]}`; `detail` may be null. The optional `cv` field on an item overrides how it is written in the CV PDF. `languages` = `[{name, level, note}]`; `level` is shown as the pill, `note` underneath. The About card lists language names and the hero fact counts them.

### `data/training.json`

`entries`: `title`, `organizer`, `location`, `start`, `end`, `date_label` (used on the website), `detail`. The CV PDF builds its own date range from `start`/`end`.

## Common tasks

**Change the e-mail address.** Edit `profile.email` and rebuild + validate. The address appears in the contact section, the hero "Email" link, the JSON-LD and both CV PDF links.

**Change the public CV.** Edit the relevant `data/*.json`, run `python scripts/build_cv.py`, then `python scripts/validate.py`. Open the PDF and confirm it is still 2 pages, the font is embedded and no private details appeared. The source CV in the parent folder is never read or modified by the build.

**Hide a publication from the website but keep it in the CV.** Set `show_on_website: false` and rebuild. The validator fails if the title/venue/society strings leak into `index.html`.

**Remove a publication from both outputs.** Delete its entry from `data/publications.json` and rebuild both.

**Add a new section.** Add a render function in `scripts/build.py`, insert a `{{TOKEN}}` in `templates/index.html` (and in the tokens dict), add a `data` file if needed, add a nav entry to `NAV`, add CSS, and extend `scripts/validate.py` if the section carries content rules. Rebuild and validate.

**Update the hero card.** The marked phrases are selected in `render_hero()` by two literal strings ("COVID-19 Political Cartoons", "U.S. and German Media Discourse"). If the dissertation title changes, update those strings there. Each replacement wraps `[phrase]` in a literal-bracket span so the brackets stay attached and wrap with the title (do not move brackets back into `::before`/`::after` pseudo-elements).

**Change the thesis link.** Edit `profile.thesis_url` in `data/profile.json`, then run `python scripts/build.py` and `python scripts/validate.py`. An `https://` URL (e.g. the pCloud share) opens in a new tab with `rel="noopener noreferrer"`, no `download` attribute, and an external-link icon in all four locations. A relative path such as `downloads/thesis.pdf` is treated as a local download: the validator then requires the file, the `download` attribute, and a `%PDF-` header. Do not commit a very large thesis PDF; the current 90 MB file was removed and is hosted on pCloud.

**Change the accent / palette.** Edit the custom properties at the top of `assets/css/styles.css` for both themes. Re-check contrast (target AA 4.5:1 for body text) — the ratios in `docs/design-decisions.md` were measured with a small contrast script.

## Rebuilding the Open Graph image

`assets/images/og-image.png` (1200 × 630) is a screenshot of `templates/og-card.html`. From the project root:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1200,630 --virtual-time-budget=3000 --user-data-dir="$env:TEMP\og-profile" --screenshot="assets\images\og-image.png" "file:///D:/cyihe/Documents/deepseek-harness/personal-folder/xiaoyun-huang-cv-website/xiaoyun-huang-portfolio/templates/og-card.html"
```

Use the path to your browser and your project folder. On macOS the executable is inside `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`. The card uses the self-hosted fonts via a relative path, so open it from `templates/`.

## Fonts

The five woff2 files plus `OFL-*.txt` licences live in `assets/fonts/`; they are about 263 KB total and loaded with `@font-face` at the top of `styles.css`. `scripts/fetch_fonts.py` re-downloads them from jsDelivr (only at maintenance time, never at runtime). Keep the licence files with the fonts.

## Checks and QA

- `python scripts/validate.py` → `checks/site.md`; first line must be `pass`. It covers data invariants, anchors, local resources, metadata/JSON-LD, visible required strings, privacy deny-lists for `index.html` and (with `pypdf`) the CV PDF. The literal deny-list values live in `../.privacy-deny.txt` (outside the repo, scopes `site` / `pdf` / `both`); copy that file next to the project on any new machine to get the value-based scan. Without it (e.g. CI) the scan is skipped and noted, while generic checks still run.
- `node --check assets/js/main.js` (optional, if Node is available) for JS syntax.
- Manual pass after substantive changes:
  1. Serve locally; check 1440 px, ~1024 px and ~390 px widths for horizontal scrolling.
  2. Toggle light/dark; confirm the choice survives a reload; check text contrast.
  3. Open the mobile menu, tab through it, close with Escape and with a link.
  4. Click every nav/footer link; test the talks filters (All 6, Accepted 3, Presented 3); test "Copy email".
  5. Enable reduced motion (or emulate it) and confirm content is visible immediately.
  6. Open `downloads/xiaoyun-huang-cv.pdf`: 2 pages, links clickable, no phone/address. Click a "Download thesis" link and confirm the external pCloud page opens in a new tab and is publicly reachable.
  7. If `site_url` is set, check the page source for canonical/`og:image` and open `robots.txt` / `sitemap.xml`.
- Record the date, commands and results in `checks/qa.md`.

## Git workflow

- Branch for anything non-trivial, commit small, and keep `data` + regenerated `index.html` + `downloads/xiaoyun-huang-cv.pdf` in the same commit. Never commit the thesis PDF; it is hosted externally.
- A failed deploy can be rolled back with `git revert <sha>` (or Actions → re-run a previous deployment).
- Never commit the source CV (`../cv (20).pdf`), private correspondence, or unapproved personal data. See `docs/privacy-checklist.md`.

## Route files

`AGENTS.md` is the one-screen entry point (where things live, which command to run). `CONTEXT.md` describes the build pipeline and where its checks live. Keep them short and accurate if the structure changes.