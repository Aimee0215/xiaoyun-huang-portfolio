#!/usr/bin/env python3
"""Build index.html for Xiaoyun Huang's portfolio from data/*.json.

Usage:
    python scripts/build.py

Inputs : data/*.json, templates/index.html
Outputs: index.html (+ robots.txt and sitemap.xml when profile.site_url is set)
Check  : scripts/validate.py (writes checks/site.md)
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TEMPLATE = ROOT / "templates" / "index.html"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

NAV = [
    ("about", "About"),
    ("research", "Research"),
    ("publications", "Publications"),
    ("talks", "Talks"),
    ("experience", "Experience"),
    ("education", "Education"),
    ("skills", "Skills"),
    ("contact", "Contact"),
]

ICONS = {
    "download": '<path d="M12 3v12m0 0 4.5-4.5M12 15l-4.5-4.5M4 20h16"/>',
    "external": '<path d="M7 17 17 7M9 7h8v8"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 7 8.5 6 8.5-6"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h8"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "arrow-up": '<path d="M12 20V5m0 0-6 6m6-6 6 6"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" '
        f'focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def load(name: str) -> dict:
    path = DATA / name
    if not path.exists():
        raise SystemExit(f"Missing data file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def rich(value: str) -> str:
    """Escape text, then allow the inline <em> tags used in some titles."""
    text = esc(value)
    return text.replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>")


def is_external_url(url: str) -> bool:
    return url.startswith(("https://", "http://"))


def thesis_link_attrs(url: str) -> str:
    """External thesis links open in a new tab; local files use download."""
    if is_external_url(url):
        return 'target="_blank" rel="noopener noreferrer"'
    return "download"


def thesis_link_icon(url: str, cls: str = "icon") -> str:
    return icon("external" if is_external_url(url) else "download", cls)


def fmt_month(ym: str) -> str:
    year, month = ym.split("-")
    return f"{MONTHS[int(month) - 1]} {year}"


def fmt_range(start: str, end: str | None) -> str:
    left, right = fmt_month(start), fmt_month(end) if end else "Present"
    if left.split()[-1] == right.split()[-1]:
        left = left.split()[0]
    return f"{left} – {right}"


def year_of(ym: str) -> str:
    return ym.split("-")[0]


# --------------------------------------------------------------------------- header


def render_header(profile: dict) -> str:
    cv = profile["cv_url"]
    links = "\n".join(
        f'            <li><a href="#{sid}">{label}</a></li>' for sid, label in NAV
    )
    return f"""  <header class="site-header" id="site-header">
    <div class="container header-inner">
      <a class="brand" href="#top" aria-label="{esc(profile['name'])} — back to top">
        <span class="brand-mark" aria-hidden="true">XH</span>
        <span class="brand-text">
          <span class="brand-name">{esc(profile['name'])}</span>
          <span class="brand-sub">Digital Linguistics</span>
        </span>
      </a>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        <ul class="nav-list">
{links}
        </ul>
        <a class="nav-cv-mobile" href="{esc(cv)}" download>{icon('download')} Download CV (PDF)</a>
      </nav>
      <div class="header-actions">
        <button class="icon-btn theme-toggle" id="theme-toggle" type="button" aria-label="Switch to dark theme" title="Switch colour theme">
          <svg class="icon icon-sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M19.1 4.9l-1.8 1.8M6.7 17.3l-1.8 1.8"/></svg>
          <svg class="icon icon-moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5 8.5 8.5 0 1 0 20.5 14.2Z"/></svg>
        </button>
        <a class="btn btn-primary btn-sm header-cv" href="{esc(cv)}" download>{icon('download')} CV</a>
        <button class="icon-btn menu-toggle" id="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
          <span class="menu-bars" aria-hidden="true"><span></span><span></span></span>
        </button>
      </div>
    </div>
  </header>
"""


# --------------------------------------------------------------------------- hero


def render_hero(profile: dict, education: dict, experience: dict, talks: dict, skills: dict, publications: dict) -> str:
    pubs = {p["id"]: p for p in publications["entries"]}
    dissertation = pubs[profile["dissertation"]["publication_id"]]

    marked = rich(dissertation["title"])
    for phrase, cls in (
        ("COVID-19 Political Cartoons", "anno anno--warm"),
        ("U.S. and German Media Discourse", "anno anno--cool"),
    ):
        # Literal brackets inside the span keep them attached to the highlighted
        # phrase when the title wraps onto a new line.
        marked = marked.replace(phrase, f'<span class="{cls}">[{phrase}]</span>', 1)

    phd = next(e for e in education["entries"] if e["id"] == "phd")
    seminars = sum(len(h.get("seminars", [])) for e in experience["entries"] for h in e["highlights"])
    talk_count = len(talks["entries"])
    lang_names = [lang["name"] for lang in skills["languages"]]

    facts = [
        (year_of(phd["end"]), "PhD in Digital Linguistics, TU Darmstadt"),
        (str(seminars), "seminars designed and delivered"),
        (str(talk_count), "conference talks &amp; posters, 2025–2027"),
        (str(len(lang_names)), "languages — " + ", ".join(lang_names)),
    ]
    facts_html = "\n".join(
        f'          <li><span class="fact-value">{value}</span><span class="fact-label">{label}</span></li>'
        for value, label in facts
    )

    orcid = profile["profiles"]["orcid"]
    linkedin = profile["profiles"]["linkedin"]
    cv = profile["cv_url"]
    thesis = profile["thesis_url"]

    return f"""    <section class="hero" id="top" aria-labelledby="hero-title">
      <div class="container hero-grid">
        <div class="hero-main">
          <p class="eyebrow"><span class="eyebrow-dot" aria-hidden="true"></span>{esc(profile['hero']['eyebrow'])}</p>
          <h1 class="hero-title" id="hero-title">Xiaoyun <em>Huang</em></h1>
          <p class="hero-role">{esc(profile['hero']['role'])}</p>
          <p class="hero-intro">{esc(profile['hero']['intro'])}</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="{esc(cv)}" download>{icon('download')} Download CV <span class="btn-note">PDF</span></a>
            <a class="btn btn-ghost" href="#contact">Get in touch</a>
          </div>
          <ul class="hero-links" aria-label="Profiles">
            <li><a href="https://orcid.org/{esc(orcid['id'])}" target="_blank" rel="noopener noreferrer">ORCID {icon('external', 'icon icon-xs')}</a></li>
            <li><a href="{esc(linkedin['url'])}" target="_blank" rel="noopener noreferrer">LinkedIn {icon('external', 'icon icon-xs')}</a></li>
            <li><a href="mailto:{esc(profile['email'])}">Email</a></li>
          </ul>
        </div>
        <aside class="hero-aside" aria-label="Doctoral dissertation">
          <a class="specimen" href="#research" aria-label="Read about the doctoral dissertation research">
            <span class="specimen-top">
              <span class="mono-label">Doctoral dissertation</span>
              <span class="mono-label">TU Darmstadt · {year_of(phd['end'])}</span>
            </span>
            <span class="specimen-title">{marked}</span>
            <span class="specimen-tags" aria-hidden="true">
              <span class="tag">Metaphor</span><span class="tag">Multimodal</span><span class="tag">Corpus</span>
            </span>
            <span class="specimen-foot">
              <span class="specimen-status">{icon('check', 'icon icon-xs')} {esc(profile['dissertation']['status'])}</span>
              <span class="specimen-arrow" aria-hidden="true">{icon('external', 'icon icon-sm')}</span>
            </span>
          </a>
          <p class="thesis-download"><a class="btn btn-ghost btn-sm thesis-btn" href="{esc(thesis)}" {thesis_link_attrs(thesis)}>{thesis_link_icon(thesis)} Download thesis <span class="btn-note">PDF</span></a></p>
        </aside>
      </div>
      <div class="container">
        <ul class="facts reveal" aria-label="At a glance">
{facts_html}
        </ul>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- about


def render_about(profile: dict, education: dict, skills: dict) -> str:
    paragraphs = "\n".join(
        (f'          <p class="dropcap">{esc(text)}</p>' if i == 0 else f'          <p>{esc(text)}</p>')
        for i, text in enumerate(profile["about"])
    )
    chips = "\n".join(
        f'            <li>{esc(item)}</li>' for item in profile["research_interests"]
    )
    beyond = "".join(
        f'<li>{esc(item)}</li>' for item in profile["beyond"]["items"]
    )
    phd = next(e for e in education["entries"] if e["id"] == "phd")
    lang_names = ", ".join(lang["name"] for lang in skills["languages"])
    return f"""    <section class="section" id="about" aria-labelledby="about-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">01</span> Profile</p>
          <div class="section-head-row">
            <h2 class="section-title" id="about-title">About</h2>
            <p class="section-lead">Words, images, and the patterns between them.</p>
          </div>
        </header>
        <div class="about-grid">
          <div class="about-prose reveal">
{paragraphs}
            <div class="beyond">
              <p class="mono-label">{esc(profile['beyond']['label'])}</p>
              <p class="beyond-text">{esc(profile['beyond']['text'])}</p>
              <ul class="beyond-list">{beyond}</ul>
            </div>
          </div>
          <aside class="profile-card reveal" aria-label="Profile at a glance">
            <p class="mono-label">At a glance</p>
            <dl class="profile-list">
              <div><dt>Field</dt><dd>Digital linguistics</dd></div>
              <div><dt>Degree</dt><dd>{esc(phd['degree'])}, {esc(phd['institution'])}</dd></div>
              <div><dt>Based in</dt><dd>{esc(profile['location'])}</dd></div>
              <div><dt>Languages</dt><dd>{esc(lang_names)}</dd></div>
            </dl>
            <div class="profile-areas">
              <p class="mono-label">Areas of expertise</p>
              <ul class="chips">
{chips}
              </ul>
            </div>
          </aside>
        </div>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- research


def render_research(profile: dict, publications: dict) -> str:
    pubs = {p["id"]: p for p in publications["entries"]}
    dissertation = pubs[profile["dissertation"]["publication_id"]]
    themes = "\n".join(
        f"""          <article class="theme-card reveal">
            <span class="card-no mono" aria-hidden="true">{i:02d}</span>
            <h3 class="theme-title">{esc(theme['title'])}</h3>
            <p class="theme-text">{esc(theme['text'])}</p>
          </article>"""
        for i, theme in enumerate(profile["research_themes"], start=1)
    )
    tags = "".join(f"<li>{esc(tag)}</li>" for tag in profile["dissertation"]["tags"])
    thesis = profile["thesis_url"]
    return f"""    <section class="section section-alt" id="research" aria-labelledby="research-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">02</span> Research</p>
          <div class="section-head-row">
            <h2 class="section-title" id="research-title">Research</h2>
            <p class="section-lead">How metaphor works across language, image and corpus.</p>
          </div>
        </header>
        <div class="research-grid">
{themes}
        </div>
        <article class="dissertation reveal" aria-labelledby="dissertation-title">
          <div class="dissertation-top">
            <p class="mono-label dissertation-eyebrow">{esc(profile['dissertation']['eyebrow'])}</p>
            <span class="badge badge-on-dark">{icon('check', 'icon icon-xs')} {esc(profile['dissertation']['status'])}</span>
          </div>
          <h3 class="dissertation-title" id="dissertation-title">{rich(dissertation['title'])}</h3>
          <p class="dissertation-note">{esc(profile['dissertation']['note'])}</p>
          <ul class="chips chips-on-dark" aria-label="Keywords">
            {tags}
          </ul>
          <p class="dissertation-actions"><a class="btn btn-ghost btn-sm dissertation-btn" href="{esc(thesis)}" {thesis_link_attrs(thesis)}>{thesis_link_icon(thesis)} Download thesis <span class="btn-note">PDF</span></a></p>
        </article>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- publications


def pub_venue_html(pub: dict) -> str:
    if pub["type"] == "dissertation":
        return f"{esc(pub['venue'])}."
    text = f"<em>{esc(pub['venue'])}</em>"
    if pub.get("volume"):
        text += f", {esc(pub['volume'])}"
    if pub.get("issue"):
        text += f"({esc(pub['issue'])})"
    if pub.get("pages"):
        text += f", {esc(pub['pages'])}"
    return text + "."


def render_publications(profile: dict, publications: dict) -> str:
    entries = [p for p in publications["entries"] if p.get("show_on_website")]
    entries.sort(key=lambda p: (-int(p["year"]), 0 if p["type"] == "dissertation" else 1))
    items = []
    for pub in entries:
        note = ""
        if pub.get("note"):
            note = f' <span class="pub-status">{icon("check", "icon icon-xs")} {esc(pub["note"])}</span>'
        thesis_link = ""
        if pub["type"] == "dissertation":
            thesis_link = f'<p class="pub-download-row"><a class="pub-download" href="{esc(profile["thesis_url"])}" {thesis_link_attrs(profile["thesis_url"])}>{thesis_link_icon(profile["thesis_url"], "icon icon-xs")} Download thesis (PDF)</a></p>'
        items.append(f"""          <li class="pub reveal">
            <p class="pub-year" aria-hidden="true">{esc(pub['year'])}</p>
            <div class="pub-body">
              <p class="pub-type">{esc(pub['status_label'])}</p>
              <h3 class="pub-title">{rich(pub['title'])}</h3>
              <p class="pub-meta"><span class="pub-authors">{esc(pub['authors'])}.</span> <span class="pub-venue">{pub_venue_html(pub)}</span>{note}</p>{thesis_link}
            </div>
          </li>""")
    listing = "\n".join(items)
    return f"""    <section class="section" id="publications" aria-labelledby="publications-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">03</span> Publications</p>
          <div class="section-head-row">
            <h2 class="section-title" id="publications-title">Publications</h2>
            <p class="section-lead">A journal article and a doctoral dissertation.</p>
          </div>
        </header>
        <ol class="pub-list">
{listing}
        </ol>
        <p class="section-foot reveal"><a class="text-link" href="{esc(profile['cv_url'])}" download>{icon('download')} Download the full CV (PDF)</a></p>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- talks


def render_talks(profile: dict, talks: dict) -> str:
    entries = talks["entries"]
    counts = {
        "all": len(entries),
        "accepted": sum(1 for t in entries if t["status"] == "accepted"),
        "presented": sum(1 for t in entries if t["status"] == "presented"),
    }
    items = []
    for talk in entries:
        if talk["status"] == "accepted":
            badge = f'<span class="badge badge-accepted">Accepted · {esc(talk["type"])}</span>'
        else:
            badge = f'<span class="badge badge-presented">Presented · {esc(talk["type"])}</span>'
        items.append(f"""          <li class="talk reveal" data-status="{esc(talk['status'])}">
            <div class="talk-side">
              <span class="talk-year" aria-hidden="true">{esc(talk['year'])}</span>
              {badge}
            </div>
            <div class="talk-main">
              <h3 class="talk-title">{rich(talk['title'])}</h3>
              <p class="talk-event"><span class="talk-event-name">{esc(talk['event'])}</span><span class="sep" aria-hidden="true"> · </span><span class="talk-location">{esc(talk['location'])}</span></p>
            </div>
          </li>""")
    listing = "\n".join(items)
    return f"""    <section class="section section-alt" id="talks" aria-labelledby="talks-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">04</span> Talks</p>
          <div class="section-head-row">
            <h2 class="section-title" id="talks-title">Talks &amp; presentations</h2>
            <p class="section-lead">Six conference contributions, from Giessen to Helsinki.</p>
          </div>
        </header>
        <div class="filter-bar reveal" role="group" aria-label="Filter talks by status">
          <button class="filter-chip" type="button" data-filter="all" aria-pressed="true">All <span class="filter-count">{counts['all']}</span></button>
          <button class="filter-chip" type="button" data-filter="accepted" aria-pressed="false">Accepted for 2027 <span class="filter-count">{counts['accepted']}</span></button>
          <button class="filter-chip" type="button" data-filter="presented" aria-pressed="false">Presented <span class="filter-count">{counts['presented']}</span></button>
        </div>
        <p class="visually-hidden" id="talk-filter-status" role="status" aria-live="polite"></p>
        <ol class="talk-list" id="talk-list">
{listing}
        </ol>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- experience


def render_experience(profile: dict, experience: dict) -> str:
    items = []
    for entry in experience["entries"]:
        blocks = []
        for h in entry["highlights"]:
            label = f'<strong class="highlight-label">{esc(h["label"])}</strong> ' if h.get("label") else ""
            blocks.append(f'              <p class="highlight">{label}{esc(h["text"])}</p>')
            if h.get("seminars"):
                rows = "\n".join(
                    f'                <li><span class="seminar-title">{esc(s["title"])}</span><span class="seminar-hours mono">{esc(s["hours"])} h</span></li>'
                    for s in h["seminars"]
                )
                blocks.append(f'              <ul class="seminar-list" aria-label="Seminars taught">\n{rows}\n              </ul>')
        items.append(f"""          <li class="timeline-item reveal">
            <p class="timeline-date">{esc(fmt_range(entry['start'], entry.get('end')))}</p>
            <div class="timeline-body">
              <h3 class="role">{esc(entry['role'])}</h3>
              <p class="org">{esc(entry['organization'])}<span class="org-loc"> · {esc(entry['location'])}</span></p>
{chr(10).join(blocks)}
            </div>
          </li>""")
    listing = "\n".join(items)
    return f"""    <section class="section" id="experience" aria-labelledby="experience-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">05</span> Experience</p>
          <div class="section-head-row">
            <h2 class="section-title" id="experience-title">Experience</h2>
            <p class="section-lead">Research, teaching, translation and academic administration.</p>
          </div>
        </header>
        <ol class="timeline">
{listing}
        </ol>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- education


def render_education(profile: dict, education: dict, publications: dict) -> str:
    pubs = {p["id"]: p for p in publications["entries"]}
    items = []
    for entry in education["entries"]:
        badge = ""
        if entry.get("status_label"):
            badge = f'<span class="badge badge-done">{icon("check", "icon icon-xs")} {esc(entry["status_label"])}</span>'
        extra = []
        if entry.get("focus"):
            extra.append(f'              <p class="edu-note"><span class="edu-key">Focus</span> {esc(entry["focus"])}</p>')
        if entry.get("dissertation_id"):
            title = rich(pubs[entry["dissertation_id"]]["title"])
            extra.append(f'              <p class="edu-note"><span class="edu-key">Dissertation</span> <em>{title}</em></p>')
        items.append(f"""          <li class="edu reveal">
            <div class="edu-top">
              <span class="edu-years mono-label">{esc(fmt_range(entry['start'], entry.get('end')))}</span>
              {badge}
            </div>
            <h3 class="edu-degree">{esc(entry['degree'])}</h3>
            <p class="edu-inst">{esc(entry['institution'])}<span class="edu-loc"> · {esc(entry['location'])}</span></p>
{chr(10).join(extra)}
          </li>""")
    listing = "\n".join(items)
    return f"""    <section class="section section-alt" id="education" aria-labelledby="education-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">06</span> Education</p>
          <div class="section-head-row">
            <h2 class="section-title" id="education-title">Education</h2>
            <p class="section-lead">Three degrees, one thread: language and how it means.</p>
          </div>
        </header>
        <ol class="edu-list">
{listing}
        </ol>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- skills & training


def render_skills(profile: dict, skills: dict) -> str:
    groups = []
    for group in skills["groups"]:
        rows = []
        for item in group["items"]:
            detail = f'<span class="skill-detail">{esc(item["detail"])}</span>' if item.get("detail") else ""
            rows.append(f'              <li><span class="skill-name">{esc(item["name"])}</span>{detail}</li>')
        groups.append(f"""          <div class="skill-group reveal">
            <h3 class="skill-title">{esc(group['title'])}</h3>
            <ul class="skill-list">
{chr(10).join(rows)}
            </ul>
          </div>""")
    lang_rows = []
    for lang in skills["languages"]:
        note = f'<span class="lang-note">{esc(lang["note"])}</span>' if lang.get("note") else ""
        lang_rows.append(f"""              <li class="lang">
                <div class="lang-row"><span class="lang-name">{esc(lang['name'])}</span><span class="lang-level">{esc(lang['level'])}</span></div>
                {note}
              </li>""")
    groups.append(f"""          <div class="skill-group reveal">
            <h3 class="skill-title">Languages</h3>
            <ul class="lang-list">
{chr(10).join(lang_rows)}
            </ul>
          </div>""")
    return f"""    <section class="section" id="skills" aria-labelledby="skills-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">07</span> Skills</p>
          <div class="section-head-row">
            <h2 class="section-title" id="skills-title">Skills &amp; languages</h2>
            <p class="section-lead">Computational methods, research practice and four languages.</p>
          </div>
        </header>
        <div class="skills-grid">
{chr(10).join(groups)}
        </div>
      </div>
    </section>
"""


def render_training(profile: dict, training: dict) -> str:
    items = []
    for entry in training["entries"]:
        items.append(f"""          <li class="training-item reveal">
            <p class="training-date">{esc(entry['date_label'])}</p>
            <div class="training-body">
              <h3 class="training-title">{esc(entry['title'])}</h3>
              <p class="training-org">{esc(entry['organizer'])}<span class="org-loc"> · {esc(entry['location'])}</span></p>
              <p class="training-detail">{esc(entry['detail'])}</p>
            </div>
          </li>""")
    return f"""    <section class="section" id="training" aria-labelledby="training-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">08</span> Training</p>
          <div class="section-head-row">
            <h2 class="section-title" id="training-title">Training &amp; certifications</h2>
            <p class="section-lead">Continuing education in AI, NLP and data analytics.</p>
          </div>
        </header>
        <ol class="training-list">
{chr(10).join(items)}
        </ol>
      </div>
    </section>
"""


# --------------------------------------------------------------------------- contact & footer


def render_contact(profile: dict) -> str:
    orcid = profile["profiles"]["orcid"]
    linkedin = profile["profiles"]["linkedin"]
    cv = profile["cv_url"]
    thesis = profile["thesis_url"]
    return f"""    <section class="section section-alt contact" id="contact" aria-labelledby="contact-title">
      <div class="container">
        <header class="section-head reveal">
          <p class="section-kicker"><span class="kicker-no">09</span> Contact</p>
          <div class="section-head-row">
            <h2 class="section-title" id="contact-title">Get in touch</h2>
            <p class="section-lead">The best way to get in touch is by email.</p>
          </div>
        </header>
        <div class="contact-grid">
          <div class="contact-main reveal">
            <p class="contact-lead">For research, teaching and translation enquiries:</p>
            <p class="contact-email-row"><a class="contact-email" href="mailto:{esc(profile['email'])}">{esc(profile['email'])}</a></p>
            <div class="contact-actions">
              <button class="btn btn-primary copy-btn" type="button" data-copy="{esc(profile['email'])}">{icon('copy')} Copy email</button>
              <a class="btn btn-ghost" href="{esc(cv)}" download>{icon('download')} Download CV</a>
              <a class="btn btn-ghost" href="{esc(thesis)}" {thesis_link_attrs(thesis)}>{thesis_link_icon(thesis)} Download thesis</a>
            </div>
            <p class="copy-status" id="copy-status" role="status" aria-live="polite"></p>
            <p class="contact-location"><span class="eyebrow-dot" aria-hidden="true"></span>Based in {esc(profile['location'])}</p>
          </div>
          <ul class="contact-cards reveal" aria-label="Profiles and CV">
            <li>
              <a class="contact-card" href="https://orcid.org/{esc(orcid['id'])}" target="_blank" rel="noopener noreferrer">
                <span class="contact-card-label mono-label">ORCID iD</span>
                <span class="contact-card-value">{esc(orcid['id'])}</span>
                {icon('external', 'icon icon-sm contact-card-arrow')}
              </a>
            </li>
            <li>
              <a class="contact-card" href="{esc(linkedin['url'])}" target="_blank" rel="noopener noreferrer">
                <span class="contact-card-label mono-label">LinkedIn</span>
                <span class="contact-card-value">{esc(linkedin['label'])}</span>
                {icon('external', 'icon icon-sm contact-card-arrow')}
              </a>
            </li>
            <li>
              <a class="contact-card" href="{esc(cv)}" download>
                <span class="contact-card-label mono-label">Curriculum vitae</span>
                <span class="contact-card-value">Classic CV · PDF</span>
                {icon('download', 'icon icon-sm contact-card-arrow')}
              </a>
            </li>
          </ul>
        </div>
      </div>
    </section>
"""


def render_footer(profile: dict) -> str:
    mini = ["about", "research", "publications", "talks", "contact"]
    labels = dict(NAV)
    links = "".join(f'<li><a href="#{sid}">{labels[sid]}</a></li>' for sid in mini)
    return f"""  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-brand">
        <a class="brand" href="#top" aria-label="{esc(profile['name'])} — back to top">
          <span class="brand-mark" aria-hidden="true">XH</span>
          <span class="brand-text">
            <span class="brand-name">{esc(profile['name'])}</span>
            <span class="brand-sub">{esc(profile['tagline'])}</span>
          </span>
        </a>
      </div>
      <nav class="footer-nav" aria-label="Footer">
        <ul>{links}</ul>
      </nav>
      <div class="footer-meta">
        <p>© 2026 {esc(profile['name'])}</p>
        <p>Last updated {esc(profile['updated'])} · <a href="#top">Back to top {icon('arrow-up', 'icon icon-xs')}</a></p>
      </div>
    </div>
  </footer>
"""


# --------------------------------------------------------------------------- metadata


def render_meta(profile: dict) -> str:
    seo = profile["seo"]
    site = (profile.get("site_url") or "").strip().rstrip("/")
    base = site + "/" if site else ""
    image_abs = base + "assets/images/og-image.png" if base else ""
    lines = []
    if base:
        lines.append(f'<link rel="canonical" href="{esc(base)}">')
    lines.append('<meta property="og:type" content="profile">')
    lines.append(f'<meta property="og:site_name" content="{esc(profile["name"])} — Portfolio">')
    lines.append(f'<meta property="og:title" content="{esc(seo["title"])}">')
    lines.append(f'<meta property="og:description" content="{esc(seo["description"])}">')
    lines.append('<meta property="og:locale" content="en_US">')
    if base:
        lines.append(f'<meta property="og:url" content="{esc(base)}">')
        lines.append(f'<meta property="og:image" content="{esc(image_abs)}">')
        lines.append('<meta property="og:image:width" content="1200">')
        lines.append('<meta property="og:image:height" content="630">')
        lines.append(f'<meta property="og:image:alt" content="{esc(profile["name"])} — Digital Linguistics portfolio">')
    lines.append(f'<meta name="twitter:card" content="{"summary_large_image" if base else "summary"}">')
    lines.append(f'<meta name="twitter:title" content="{esc(seo["title"])}">')
    lines.append(f'<meta name="twitter:description" content="{esc(seo["description"])}">')
    if base:
        lines.append(f'<meta name="twitter:image" content="{esc(image_abs)}">')
    return "\n  ".join(lines)


def build_jsonld(profile: dict, education: dict, skills: dict) -> str:
    site = (profile.get("site_url") or "").strip().rstrip("/")
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": profile["name"],
        "jobTitle": "Digital linguist",
        "description": profile["seo"]["description"],
        "email": "mailto:" + profile["email"],
        "sameAs": [profile["profiles"]["orcid"]["url"], profile["profiles"]["linkedin"]["url"]],
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": e["institution"]}
            for e in education["entries"]
        ],
        "knowsLanguage": [
            {"@type": "Language", "name": lang["name"]} for lang in skills["languages"]
        ],
        "knowsAbout": [
            "Corpus linguistics",
            "Cognitive linguistics",
            "Multimodal discourse analysis",
            "Conceptual metaphor",
            "Annotation scheme design",
            "LLM-assisted corpus annotation",
        ],
    }
    if site:
        data["url"] = site + "/"
    return (
        '<script type="application/ld+json">\n  '
        + json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/").replace("\n", "\n  ")
        + "\n  </script>"
    )


# --------------------------------------------------------------------------- build


def main() -> int:
    profile = load("profile.json")
    education = load("education.json")
    experience = load("experience.json")
    publications = load("publications.json")
    talks = load("talks.json")
    skills = load("skills.json")
    training = load("training.json")

    tokens = {
        "PAGE_TITLE": esc(profile["seo"]["title"]),
        "PAGE_DESCRIPTION": esc(profile["seo"]["description"]),
        "META_BLOCK": render_meta(profile),
        "JSONLD": build_jsonld(profile, education, skills),
        "HEADER": render_header(profile),
        "HERO": render_hero(profile, education, experience, talks, skills, publications),
        "ABOUT": render_about(profile, education, skills),
        "RESEARCH": render_research(profile, publications),
        "PUBLICATIONS": render_publications(profile, publications),
        "TALKS": render_talks(profile, talks),
        "EXPERIENCE": render_experience(profile, experience),
        "EDUCATION": render_education(profile, education, publications),
        "SKILLS": render_skills(profile, skills),
        "TRAINING": render_training(profile, training),
        "CONTACT": render_contact(profile),
        "FOOTER": render_footer(profile),
    }

    template = TEMPLATE.read_text(encoding="utf-8")

    def replace(match: re.Match) -> str:
        key = match.group(1)
        if key not in tokens:
            raise SystemExit(f"Unknown template token: {key}")
        return tokens[key]

    html_out = re.sub(r"\{\{([A-Z_]+)\}\}", replace, template)
    (ROOT / "index.html").write_text(html_out, encoding="utf-8", newline="\n")

    # Optional files that only make sense once the final URL is known.
    site = (profile.get("site_url") or "").strip().rstrip("/")
    robots = ROOT / "robots.txt"
    sitemap = ROOT / "sitemap.xml"
    if site:
        base = site + "/"
        robots.write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8", newline="\n")
        sitemap.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"  <url><loc>{base}</loc><changefreq>monthly</changefreq><priority>1.0</priority></url>\n"
            "</urlset>\n",
            encoding="utf-8",
            newline="\n",
        )
        print("Wrote robots.txt and sitemap.xml for", base)
    else:
        for stale in (robots, sitemap):
            if stale.exists():
                stale.unlink()

    print(f"Built index.html ({len(html_out):,} bytes) from {len(tokens)} sections")
    return 0


if __name__ == "__main__":
    sys.exit(main())