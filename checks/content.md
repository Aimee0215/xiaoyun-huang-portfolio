pass

# Content check — 18 December 2026

- Input read: `../cv (20).pdf`, 2 pages, extracted with pypdf (page count, text, one mailto annotation, metadata title "Xiaoyun Huang - Academic CV").
- Every website fact is mapped to the CV or to an owner answer in `docs/content-audit.md` `2. No fabricated degrees, roles, metrics, awards, projects or testimonials.
- Owner decisions 7.1–7.8 applied: no address/phone; e-mail + ORCID + LinkedIn published; classic 2-page CV PDF in `downloads/`; PhD and dissertation completed 09/2026; under-review manuscripts hidden from the site and kept in the PDF; Research Associate role shown as completed; "Linguistronics Company" kept; five seminars listed individually with hours; nested project folder.
- Owner-only facts (not in the source CV): PhD completion date September 2026 and diploma status, permission to publish e-mail, ORCID iD and LinkedIn URLs, removal of under-review papers from the website.
- Re-wording is limited to prose that paraphrases stated facts (audit `3). Derived counts (5 seminars, 6 talks & posters, 4 languages, PhD year) are computed at build time from the JSON.
- Open items for the owner's final read (audit `5): CV tagline retained; certificate date range as printed; "Research Secretary (Student Assistant)" kept verbatim.

- Follow-up (later 18 Dec 2026): site prose rewritten to first person per owner feedback (hero intro, About, dissertation note; citations keep published author names); dissertation annotation brackets now literal characters; a "Download thesis" link was added. Recorded in `docs/content-audit.md` section 0.
- Thesis hosting update (26 Dec 2026): the thesis link now points to the owner's external pCloud share (`profile.thesis_url`); the 90 MB local thesis PDF and the placeholder generator were removed so the repository stays small. The four links open in a new tab (hero, Research, Publications, Contact).

Residual gate: owner's final proofread of the rendered site and confirmation that the pCloud share is public and reachable before publishing. Nothing was published in this run.
