# Content audit — website copy vs. source CV

Recorded: 18 December 2026; voice and thesis-hosting updates recorded later. Source CV: `../cv (20).pdf` (2 pages, LaTeX, created 2026-12-18, one mailto annotation). Nothing in this project changes that file.

## 0. Later owner feedback (applied)
- Website prose is written in the first person ("I" / "My"), replacing the earlier third-person profile copy. Bibliographic citations keep author names as published.
- Dissertation annotation brackets are literal characters inside the highlighted spans, so they wrap with the title.
- On 26 December 2026, the thesis link was changed to the owner's external pCloud share (`profile.thesis_url`): the 90 MB local thesis PDF and the placeholder generator were removed. The four "Download thesis" links open the pCloud page in a new tab.

## 1. Decisions taken from the owner's review

| # | Question | Owner's instruction | Implemented as |
|---|---|---|---|
| 7.1 | Address, phone, e-mail, profiles | No address, no phone. E-mail OK. ORCID and LinkedIn added. | Street address and phone appear nowhere. E-mail, ORCID iD and LinkedIn are in the page, the JSON-LD and the CV PDF. "Darmstadt, Germany" only. |
| 7.2 | CV download | Provide a downloadable classic CV PDF. | `downloads/xiaoyun-huang-cv.pdf` (2 pages, A4), generated from `templates/cv.html` + `data/*.json`. |
| 7.3 | Dissertation | Finished 09/2026, diploma received. | PhD end date 09/2026, badge "Completed September 2026", dissertation listed as completed. Old CV end date 03/2027 is gone from both site and PDF. |
| 7.4 | Under-review papers | Remove them from the website, keep them in the PDF version. | Two under-review manuscripts have `show_on_website: false`; the website build skips them and the validator fails if any trace appears in `index.html`. The PDF includes them under "Under review". |
| 7.5 | Research Associate role | Completed. | Displayed as Jul 2024 – Mar 2026, no "present"/"current" wording. |
| 7.6 | Employer name | Keep "Linguistronics Company". | Kept verbatim (online). |
| 7.7 | Seminars | Describe/title each seminar explicitly. | Five separate rows, each with title and contact hours: Cognitive Linguistics (24 h), Analyzing Metaphor and Metonymy (18 h), Discourse Studies (18 h), Multimodal Discourse (48 h), Comparative Discourse Analysis (24 h). |
| 7.8 | Folder | Nested project folder approved. | Site lives in `xiaoyun-huang-portfolio/`; the source CV stays in the parent folder. |
| 7.9 | Thesis hosting (26 Dec 2026) | Use the external pCloud link instead of the local thesis PDF. | `profile.thesis_url` is the pCloud URL; links open in a new tab; no thesis PDF is committed. |

Additional decision from the owner: canonical ORCID URL used as `https://orcid.org/0000-0002-2079-7219` instead of the personal "my-orcid" link supplied in the message.

## 2. Where each website fact comes from

| Page area | Content | Source |
|---|---|---|
| Hero | Name, field line "Digital Linguistics · Darmstadt, Germany", role line, 5-sentence intro | CV header + PhD/Digital Linguistics + research interests + owner's completion date. |
| Hero facts | 2026 (PhD), 5 seminars, 6 talks & posters, 4 languages | Counted from `data/education.json`, `data/experience.json`, `data/talks.json`, `data/skills.json` at build time; nothing typed by hand. |
| Hero card | Dissertation title, "Completed September 2026", tags | `data/publications.json` (id `covid-cartoons-2026`) and approved status. |
| About | Three paragraphs; at-a-glance card; "Beyond research" | Paragraph 1–3 rephrase CV education, research interests and roles. Card fields computed. Interests: cooking, hiking, traditional Chinese martial arts (Tai Chi, Zhan Zhuang) — CV "Interests". |
| Research | Four theme cards | CV "Research interests" (usage-based & corpus-based metaphor; multimodal discourse analysis; conceptual metaphor & blending; annotation scheme design; LLM-assisted corpus annotation) plus CV talk titles for the documentary/social-media examples. |
| Dissertation panel | Title, note, keywords | Title and status from approved data; note paraphrases the title's scope; tags are keywords from the CV / title. |
| Publications | Dissertation (2026, completed) and 2019 journal article | CV "Selected publications and manuscripts". Under-review manuscripts deliberately excluded (see 7.4). |
| Talks | Six entries, 2027 × 3 accepted, 2026 × 2 presented, 2025 × 1 poster | CV "Selected conference presentations". Status wording follows the CV ("Accepted for oral presentation" vs "Presented as …"). |
| Experience | Three roles with dates, organisations, locations, bullet text | CV "Working experiences". Seminar hours 24/18/18/48/24 are from the CV. |
| Education | PhD (Apr 2022 – Sep 2026, completed), M.A. (2018–2021), B.A. (2014–2018) | CV education section; PhD end date per owner (7.3). |
| Skills | Computational methods, research & teaching practice, languages | CV "Competences" and the experience section; "Research & teaching" group is a re-organisation of CV experience, not new claims. |
| Training | Three entries | CV "Advanced training". |
| Contact | E-mail, ORCID, LinkedIn, CV, external thesis link, location | Owner (7.1, 7.9) + CV. |

## 3. Wording that is edited rather than verbatim

The CV's bullet style has been turned into readable website prose. Facts, numbers, titles, dates and organisation names are unchanged. Specifically:

- About paragraphs, research-theme descriptions, section lead lines and the dissertation note are original phrasing that summarises the CV. Website prose is first person; research-theme descriptions and section leads are neutral noun phrases or gerunds where no pronoun is needed.
- "Brings corpus linguistics and cognitive linguistics together" restates the CV tagline and listed research interests.
- "Centre on usage-based and corpus-based approaches to metaphor …" restates the CV research-interest list.
- "Five seminars", "six conference talks & posters, 2025–2027", "four languages" are counts of CV items. The 2027 accepted talks are included in the count, and are clearly labelled "Accepted" in the list.
- Skill detail strings: "Data processing, visualization, web scraping, API pipelines" is verbatim; "Corpus data and statistical analysis" / "Data querying and modelling" summarise the CV's Python/R corpus bullet and the training line "advanced SQL/R data modeling".
- "PhD dissertation, Technical University of Darmstadt" is the CV's own venue description.

## 4. Deliberately omitted or hidden

- Phone number and street address — no publication (7.1).
- Two manuscripts under review — hidden from the website (7.4), retained in the CV PDF as instructed.
- Nothing else in the CV was dropped: all roles, degrees, training, presentations, interests, languages and skills are represented.
- The CV lists no awards, memberships, independent projects, photo or other profile links; none were invented.
- The 90 MB dissertation PDF is not stored in the repository; the site links to the owner's pCloud share instead (26 December 2026).

## 5. Items worth a second look (not errors)

1. "English Linguistics · Corpus Linguistics · Cognitive Linguistics" is kept as the CV tagline even though the degree is "Digital Linguistics".
2. The CV does not state a specific completion month for the Google/NVIDIA certificate beyond 10/2024 – 09/2025; the website keeps the range.
3. The CV says "Research Secretary (Student Assistant)" — the parenthetical is kept.
4. The website describes a completed PhD (owner's 7.3) while the original PDF in the parent folder still shows 03/2027; the source CV is intentionally untouched and is not published.
5. Google "Data Analytics Professional Certificate" and "NVIDIA Deep Learning Fundamentals" are listed together as one CV training entry, so they are shown as one entry.

## 6. Verification

The automated check (`scripts/validate.py`) verifies the required strings, the absence of the two under-review paper titles/venues from `index.html`, the absence of private strings, the external thesis link's https/new-tab/noopener attributes, and required/forbidden strings in the PDF. Result: `checks/site.md` first line `pass`. Human approval of the final rendered site and a public-link check of the pCloud share remain the last gates before publishing.
