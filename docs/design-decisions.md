# Design decisions

## Direction

**"Annotated page"** — an editorial academic identity that borrows from close reading and corpus annotation rather than from generic portfolio templates. The person's work is about metaphor, multimodal discourse and annotation schemes, so the visual motif is a page marked up by a careful reader: serif text, margin-like metadata in monospace, highlights and square brackets on key phrases, numbered sections, hairline rules and generous margins.

This fits an early-career researcher in the humanities / digital linguistics: credible, warm and readable, with enough character to be memorable. It avoids corporate dashboards, stock photography, neon gradients and fabricated statistics.

## Palette (CSS custom properties in `assets/css/styles.css`)

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#f6f1e8` warm paper | `#131312` | Page background |
| `--bg-alt` | `#eee7d9` | `#181715` | Alternating sections |
| `--bg-elev` | `#fcf9f3` | `#1d1b18` | Cards, specimen, menus |
| `--ink` / `--ink-2` / `--ink-3` | `#1d1b18` / `#47423b` / `#6b6459` | `#eee8dc` / `#bdb5a6` / `#918a7d` | Text hierarchy |
| `--accent` | `#b23a26` vermilion | `#e7836b` | Links, highlights, section markers |
| `--accent-cool` | `#3d6052` sage | `#8fb6a3` | Secondary highlights, "completed" |
| `--hl` / `--hl-cool` | `#f2d79f` / `#cfe0d3` | `#4a3619` / `#24382f` | Marker fills on annotated spans |
| `--panel-bg` | `#1e1c19` | `#201e1b` | Dissertation feature card |

Measured WCAG 2.1 contrast ratios (computed 2026-12-18):

| Pair | Light | Dark |
|---|---|---|
| ink on bg | 15.27 | 15.24 |
| ink-2 on bg | 8.84 | 9.14 |
| ink-3 on bg | 5.20 | 5.43 |
| accent on bg | 5.29 | 6.96 |
| ink-3 on bg-alt | 4.75 | 5.23 |
| accent on bg-alt | 4.84 | 6.70 |
| panel text on panel | 15.11 | 14.25 |
| panel-muted on panel | 9.34 | 7.74 |
| accepted badge (accent-strong on accent-soft) | 6.11 | 7.19 |

All body-size pairs meet WCAG AA (4.5:1); large display text exceeds 3:1 comfortably.

## Typography

- **Display serif:** Newsreader (variable, italic available) for the name, section titles, card titles, citation titles, quotation marks.
- **Text sans:** Inter (variable) for body copy, navigation, UI.
- **Mono:** JetBrains Mono for labels, dates, section numbers, hours, tags.
- All five woff2 files are self-hosted in `assets/fonts/` with their SIL OFL licence texts (about 263 KB total), so there is no request to Google Fonts and no third-party dependency.
- Fluid type uses `clamp()` so the same design scales from 360 px to wide desktops. Headings use `text-wrap: balance` and paragraphs `text-wrap: pretty` where supported.
- A serif initial ("drop cap") opens the About prose; it is purely decorative CSS.

## Layout & navigation

- Single page, nine numbered sections and a footer. Navigation: About, Research, Publications, Talks, Experience, Education, Skills, Contact. Training sits between Skills and Contact without a nav item.
- Sticky translucent header; desktop inline nav with an animated underline and scroll-spy (`aria-current="location"`). Below 1040 px the same nav becomes a dropdown opened by the menu button (aria-expanded/controls, closes on Escape, outside click, link click or resize).
- Hero: two-column (large name + intro on the left, dissertation specimen card on the right) with a facts strip beneath. Below 1040 px it stacks.
- Alternating `--bg` / `--bg-alt` bands separate content kingdoms: About (plain), Research (alt), Publications (plain), Talks (alt), Experience (plain), Education (alt), Skills/Training (plain), Contact (alt).
- Max content width 1180 px; section padding fluid 4.5–8 rem.

## Components

- **Dissertation specimen (hero):** a paper card with a 12 px offset block shadow, mono labels, the dissertation title with two highlighted "annotation spans" (brackets are literal `[` `]` characters inside each span, so they wrap with the title on every screen width) and a status line. A "Download thesis (PDF)" link sits below the card; the same thesis link appears in the Research panel, the Publications entry and the Contact actions. It points to the owner's external pCloud share and opens in a new tab with an external-link icon.
- **Facts strip:** four metrics computed at build time from the JSON data.
- **Theme cards:** 2 × 2 grid, numbered in mono, accent line on hover.
- **Dissertation panel:** inverted dark panel with an oversized, low-opacity quotation mark.
- **Publications:** year rail + citation detail with type label, title, authors and venue; no filter because only two entries are shown.
- **Talks:** filter chips (All / Accepted for 2027 / Presented) with counts; each row carries a year, a status badge and full title/event/location.
- **Experience:** timeline with mono dates, accent dots and individual seminar chips showing hours.
- **Education:** three column cards with top rules, range + completed badge, degree, institution, focus/dissertation.
- **Skills:** three columns (computational, research & teaching, languages with CEFR-style levels as given).
- **Contact:** large email link, copy-email button with a polite live region, Download CV and Download thesis links, and a list of profile/CV cards.
- **Voice:** site prose (hero intro, About, dissertation note) is first person. Bibliographic citations retain the published author name.

## Interaction & motion

- Theme toggle (button, aria-label updates), persisted in `localStorage` under `xh-theme`; first visit follows `prefers-color-scheme`. A tiny inline script sets the theme before paint to avoid flashing.
- Mobile menu and scroll-spy as above.
- Reveal-on-scroll uses IntersectionObserver adding `.is-visible`; content is fully visible without JavaScript (the `js` class is only added by `main.js`). `prefers-reduced-motion` disables all motion and shows content immediately.
- Copy-email uses the Clipboard API with a `textarea` fallback and an `aria-live` confirmation.
- Talk filter uses `aria-pressed` and a visually hidden `role="status"` announcement.
- Hover lifts are 1–4 px; no parallax, autoplay or carousels.

## Accessibility

- Semantic landmarks (header/nav/main/footer), one h1, ordered h2/h3 hierarchy, labelled sections with `aria-labelledby`.
- Skip link, visible `:focus-visible` ring (2 px accent), keyboard-operable menu and filters.
- Decorative SVGs are `aria-hidden="true" focusable="false"`; interactive links have discernible text.
- The mobile nav panel is hidden with `visibility: hidden` (not focusable) until opened.
- Reduced-motion support and a print stylesheet that hides controls and flattens inversions.
- Text contrast measured above; no information is conveyed by colour alone (badges carry text, not just colour).

## Performance & robustness

- One HTML file (~42 KB), one CSS file (~41 KB), one small JS file (~9 KB), five woff2 fonts (~263 KB) and small SVG/PNG images. No frameworks, no build step at runtime, no third-party requests.
- Every fact is rendered into static HTML at build time, so search engines and no-JS visitors see the full content; `file://` previews also work.
- The structure supports subpath hosting (GitHub Pages project sites) because every internal link is relative.
- `site_url` starts empty; canonical/OG URL/image and sitemap are added once the final address is known (documented in the deployment guide).

## Deliberately not included

- No portrait or stock photography (none was supplied; the hero is typographic).
- No invented statistics, testimonials, project case studies, awards or memberships.
- No contact form (a static host cannot process one; e-mail is the approved channel).
- No analytics, tracking pixels or cookie banners; the only client-side storage is the functional theme preference.
- No separate multi-page routes; a single page keeps maintenance light. `pages/` is therefore absent.