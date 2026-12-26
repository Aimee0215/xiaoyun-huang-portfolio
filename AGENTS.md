# Xiaoyun Huang — academic portfolio

Static one-page portfolio generated from `data/*.json`. Outputs: `index.html`, `downloads/xiaoyun-huang-cv.pdf` and a linked thesis hosted externally (pCloud URL in `profile.thesis_url`; no thesis PDF is stored in this repository). **Nothing is published from here without the owner's explicit approval.**

## Where things live

| Path | Holds |
|---|---|
| `data/` | Approved content (product for the build): `profile`, `education`, `experience`, `publications`, `talks`, `skills`, `training` |
| `templates/` | `index.html` shell with tokens; `cv.html` print template; `og-card.html` source for the OG image |
| `assets/` | `css/styles.css`, `js/main.js`, self-hosted fonts, favicon, OG image |
| `scripts/` | `build.py`, `build_cv.py`, `validate.py`, `fetch_fonts.py` |
| `checks/` | `site.md` (script verdict), `content.md`, `qa.md` |
| `docs/` | Content audit, design decisions, deployment, maintenance, privacy checklist |
| `downloads/` | Public classic CV PDF only. The thesis is an external pCloud link, not stored here. |

The source CV (`../cv (20).pdf`) is read-only context outside this folder; never copy it in.

## Route by what you need

| If you need to… | Go to | Then stop at |
|---|---|---|
| change site content | edit `data/*.json` → run `python scripts/build.py` | `python scripts/validate.py` → first line of `checks/site.md` is `pass` |
| change the public CV PDF | edit `data/*.json` → run `python scripts/build_cv.py` | `python scripts/validate.py` (PDF section also passes) |
| change the thesis link | edit `profile.thesis_url` in `data/profile.json` to an https URL (or a relative local PDF) → run `python scripts/build.py` | `python scripts/validate.py` (external link checks: new tab, `rel=noopener`, no `download` attribute) |
| change look or behaviour | `assets/css/styles.css`, `assets/js/main.js`; markup in `templates/index.html` + `scripts/build.py` | rebuild + validate + manual QA list in `docs/maintenance-guide.md` |
| answer a privacy question | `docs/privacy-checklist.md` | `validate.py` passes; no private detail in public files |
| publish | `docs/deployment-guide.md` | owner approval (human gate — not yet given) |
| diagnose a check failure | `checks/site.md` | fix output, re-run `validate.py` |

## Rules

- Never edit `index.html` by hand; it is generated and overwritten.
- No phone number or street address on the site or in the CV PDF.
- Under-review manuscripts stay off the website (`show_on_website: false`) and stay in the PDF (owner decision 7.4).
- Website prose is first person ("I"/"My"); bibliographic citations keep author names as published. The validator enforces first-person profile copy.
- Dissertation annotation brackets are literal `[` `]` characters inside the highlighted spans, never CSS pseudo-elements, so they wrap with the title.
- The thesis link (`profile.thesis_url`) points to the owner's external pCloud share; there is no thesis PDF in this repository. External thesis links open in a new tab with `rel="noopener noreferrer"` and no `download` attribute; local relative paths keep `download`.
- Final publish approval belongs to the owner; the build never pushes or creates a repository.
- Private deny-list values (street, phone, hidden manuscript terms) live in `../.privacy-deny.txt`, outside this repository. Never copy them into tracked files.