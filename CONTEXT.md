# Portfolio build — route and stages

One line: approved CV facts → structured `data/*.json` → static build → `index.html`, public CV PDF and external thesis link → validated, ready for a human publish decision.

| Stage | Inputs | Output | Check |
|---|---|---|---|
| 1 · Content | `../cv (20).pdf` + owner answers (recorded in `docs/content-audit.md`) | `data/*.json` | `checks/content.md` |
| 2 · Site build | `data/*.json`, `templates/index.html`, `assets/css/styles.css`, `assets/js/main.js` | `index.html` | `scripts/validate.py` → `checks/site.md` |
| 3 · CV PDF | `data/*.json`, `templates/cv.html`, `assets/fonts/*` | `downloads/xiaoyun-huang-cv.pdf` | PDF section of `validate.py` (text, privacy, 2 pages) |
| 4 · Render QA | `index.html` + `assets/` in a browser | evidence recorded in `checks/qa.md` | manual review; residual checks listed there |
| 5 · Publish (human gate) | git repo + `docs/deployment-guide.md` | GitHub Pages | **not passed** — owner approval required; no repo, remote or push exists |

## Current status (26 December 2026)

- Stage 1: pass — all sections trace to the CV or an owner answer; decisions 7.1–7.8 applied.
- Stage 2: pass — `checks/site.md` first line `pass`; site prose is first person, dissertation brackets are literal characters inside spans and wrap with the title, and "Download thesis" links (hero, Research, Publications, Contact) point to the external pCloud URL in `profile.thesis_url` (new tab, `rel="noopener"`, no local thesis file).
- Stage 3: pass — 2-page PDF; no phone/street; e-mail/ORCID/LinkedIn present; under-review papers present; PhD 09/2026.
- Owner action before publish: confirm the pCloud thesis share is public and still reachable. No local thesis PDF is tracked; update `profile.thesis_url` if the link changes, then rebuild and validate.
- Stage 4: rendered captures reviewed for desktop (light + dark) and an indicative mobile capture; residual manual checks (device-mode widths, live interaction clicks, footer/contact screenshot) are listed in `checks/qa.md` and the maintenance guide.
- Stage 5: not passed. Owner is deploying from a separate clone; no published site has been verified from this workspace. `site_url` remains empty until the deployed URL is confirmed.

## Working conventions

- `data/` is the single source of truth for facts; templates/CSS/JS are the factory and are edited only for design/behaviour changes.
- Commands run from the project root: `python scripts/build.py`, `python scripts/build_cv.py`, `python scripts/validate.py`.
- Checks are files: a stage is done when the named check passes on the current outputs; re-run after any content change.
