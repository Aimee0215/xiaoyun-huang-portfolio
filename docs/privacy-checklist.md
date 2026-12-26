# Privacy & publication checklist

Prepared 18 December 2026. This file records what is public, what is not, and the checks that enforce it. GitHub Pages with a free account is a **public** host; treat every committed file as public.

## 1. Approval record

The content owner reviewed a content plan on 18 December 2026 and answered each item (see `docs/content-audit.md` `1):

- **No street address, no phone number** in any public artifact.
- **E-mail address approved** for publication (it is the only contact channel in the CV).
- **ORCID and LinkedIn approved** and added.
- **Classic CV PDF approved** as a download; it keeps the two under-review manuscripts but must not contain the address or phone.
- **PhD/dissertation completion (September 2026)** confirmed by the owner.
- Research Associate role confirmed as completed; "Linguistronics Company" retained as written.
- Thesis hosted on the owner's external pCloud share (26 December 2026); no thesis PDF is stored in the repository.

## 2. Public vs. private inventory

| Item | Website (`index.html`) | Public CV PDF (`downloads/`) | Source CV (`../cv (20).pdf`) |
|---|---|---|---|
| Name, field, degrees, institutions, dates | Yes (PhD end 09/2026) | Yes (PhD end 09/2026) | Yes (PhD end 03/2027, superseded) |
| Work experience, skills, languages, training, interests | Yes | Yes | Yes |
| Published article, dissertation, six talks | Yes | Yes | Yes |
| Dissertation PDF download | Yes — external pCloud share (`profile.thesis_url`); no thesis PDF in this repository | n/a (external link) | n/a |
| Two under-review manuscripts | **No** (`show_on_website: false`) | Yes (owner's instruction) | Yes |
| E-mail address | Yes | Yes | Yes |
| ORCID iD + LinkedIn URL | Yes | Yes | No (added from owner's message) |
| City, country ("Darmstadt, Germany") | Yes | Yes | Yes |
| Street address, postcode | **No** | **No** | Yes (stays local, unpublished) |
| Phone number | **No** | **No** | Yes (stays local, unpublished) |
| Date of birth, ID numbers, photo | None in source | None | None |
| CV file name / original PDF | Not referenced | Not referenced | Local file |

## 3. What protects these decisions

- The source CV lives in the parent folder, outside the git repository root, so a normal `git add .` inside the project cannot pick it up.
- `data/*.json` and `data/profile.json` contain no phone, street or postcode fields (the validator scans them).
- `scripts/validate.py` scans `index.html` and the PDF for the private strings, the two under-review titles/venues (website only), and any mention of "under review". The literal deny-list values are **not committed**: they live in `../.privacy-deny.txt`, next to the source CV outside the repository, with scopes `site`, `pdf` or `both`. When that file is absent (e.g. in CI) the value-based scan is skipped and noted in `checks/site.md`; the generic checks still run. It writes `checks/site.md` (first line `pass`).
- `data/publications.json` keeps the manuscripts under review with `show_on_website: false`; `scripts/build.py` never renders them; `scripts/build_cv.py` includes them by design (so the public PDF intentionally contains those two titles).
- Fonts are self-hosted; the page makes no runtime request to Google Fonts or any analytics/tracker. There is no contact form, no cookie banner and no server-side code.
- The thesis is not stored in this repository. The public pCloud share is linked externally; the owner controls its sharing settings. Treat the linked PDF as public once the share is accessible, and check it contains no street address or phone number.
- The only client-side storage is `localStorage` key "xh-theme" (the theme switch); it holds "light" or "dark" only.
- No portrait or stock photography is used, so there is no image-rights or likeness question in the visual design.

## 4. Release checklist (repeat before every publish)

- [ ] `python scripts/build.py` and `python scripts/validate.py` run; `checks/site.md` first line is `pass`.
- [ ] Open `index.html`, search for personal details, and confirm only approved contact data appears.
- [ ] Open `downloads/xiaoyun-huang-cv.pdf`: 2 pages; no street address or phone; under-review manuscripts present; e-mail/ORCID/LinkedIn correct.
- [ ] Confirm the external thesis link (`profile.thesis_url`) opens in a logged-out browser, the pCloud share is public, and the thesis contains no street address or phone number.
- [ ] Confirm no local thesis PDF (the 90 MB file) is committed or staged; the thesis is hosted externally.
- [ ] `git status` inside `xiaoyun-huang-portfolio/` lists no source CV, screenshots, QA scratch files, browser profiles or other private documents.
- [ ] Commit history contains nothing private (once something is pushed, assume it is public even if later deleted).
- [ ] Owner has explicitly approved publishing this version. **Nothing has been pushed or published by the build.**

## 5. Caveats and future changes

- **Search engines and archives copy public pages.** Removing content later does not recall caches or copies.
- **Git history.** If a private item is ever committed, deleting it in a new commit is not enough; the history must be rewritten (e.g. with git-filter-repo) and the remote force-pushed, and GitHub caches may persist for a while. Prevention is cheaper: check before committing.
- **GitHub Pages visibility.** On free GitHub accounts, Pages sites from private repositories are not available; publishing means a public repository. Requiring a private repo would mean a different host (for example Cloudflare Pages) — see `docs/deployment-guide.md`.
- **New content.** Confirm with the owner before adding a phone number, address, portrait, third-party letter of recommendation, unpublished manuscript title, or any new personal data. Should the owner later want the under-review manuscripts removed from the downloadable PDF, set `show_on_website: false` (already) and remove those entries from `data/publications.json` for the PDF as well, then rebuild both outputs.
- **Downloads.** Any file placed in `downloads/` or `assets/` is public. Do not drop the original CV, scans or raw correspondence there. The thesis PDF must stay external (current pCloud share); do not commit it.
- **External links.** A pCloud share can be changed, restricted or removed by the owner; the website only stores the URL. Keep the share public and test it before publishing.
- **Legal.** This checklist is a practical privacy review, not legal advice. Germany/EU considerations (e.g. an Impressum) depend on whether the site is private or commercial; add one only with the owner's decision and never with unapproved address/phone data.

## 6. Evidence

- `checks/site.md` — automated privacy/content/link checks, date and counts.
- `checks/content.md` — human content traceability record.
- `checks/qa.md` — rendered QA notes and residual manual checks.