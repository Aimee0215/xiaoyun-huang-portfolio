#!/usr/bin/env python3
"""Build the public, classic CV PDF (downloads/xiaoyun-huang-cv.pdf).

Usage:
    python scripts/build_cv.py

The CV is generated from the same data/*.json as the website, with the
differences approved for the public CV:
  * no phone number and no street address;
  * e-mail, ORCID and LinkedIn included;
  * manuscripts under review are kept (website hides them);
  * PhD completed 09/2026.

It needs Google Chrome or Microsoft Edge for the HTML -> PDF step
(headless printing). Set CHROME_PATH to override the browser location.
"""
from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TEMPLATE = ROOT / "templates" / "cv.html"
OUTPUT = ROOT / "downloads" / "xiaoyun-huang-cv.pdf"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def rich(value: str) -> str:
    text = esc(value)
    return text.replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>")


def short_range(start: str, end: str | None) -> str:
    s_y, s_m = start.split("-")
    if not end:
        return f"{s_m}/{s_y} – present"
    if end == start:
        return f"{s_m}/{s_y}"
    e_y, e_m = end.split("-")
    return f"{s_m}/{s_y} – {e_m}/{e_y}"


def soft_lower(text: str) -> str:
    """Lower-case a leading capital unless it starts an acronym (LLM, NLP...)."""
    if len(text) > 1 and text[0].isupper() and text[1].islower():
        return text[0].lower() + text[1:]
    return text


def render_header(profile: dict) -> str:
    orcid = profile["profiles"]["orcid"]
    linkedin = profile["profiles"]["linkedin"]
    sep = '<span class="sep">·</span>'
    contact = (
        f"{esc(profile['location'])} {sep} "
        f'<a href="mailto:{esc(profile["email"])}">{esc(profile["email"])}</a> {sep} '
        f'ORCID: <a href="{esc(orcid["url"])}">{esc(orcid["id"])}</a> {sep} '
        f'LinkedIn: <a href="{esc(linkedin["url"])}">{esc(linkedin["label"])}</a>'
    )
    return f"""<header class="cv-header">
  <h1>{esc(profile['name'])}</h1>
  <p class="cv-tagline">{esc(profile['tagline'])}</p>
  <p class="cv-contact">{contact}</p>
</header>
"""


def render_summary(profile: dict) -> str:
    return f"""<section aria-label="Profile">
  <h2>Research profile</h2>
  <p>{esc(profile['hero']['intro'])}</p>
</section>
"""


def render_education(profile: dict, education: dict) -> str:
    entries = []
    for entry in education["entries"]:
        extra = ""
        if entry["id"] == "phd":
            extra = (
                '<p class="entry-detail"><span class="label">Research interests:</span> '
                + esc("; ".join(soft_lower(i) for i in profile["research_interests"]))
                + ".</p>"
            )
        elif entry.get("focus"):
            extra = f'<p class="entry-detail"><span class="label">Focus:</span> {esc(soft_lower(entry["focus"]))}.</p>'
        entries.append(f"""  <div class="entry">
    <div class="entry-head"><span class="entry-title">{esc(entry['degree'])}</span><span class="entry-date">{esc(short_range(entry['start'], entry.get('end')))}</span></div>
    <div class="entry-org"><em>{esc(entry['institution'])}</em>, {esc(entry['location'])}</div>
    {extra}
  </div>""")
    return "<section aria-label=\"Education\">\n  <h2>Education</h2>\n" + "\n".join(entries) + "\n</section>\n"


def render_experience(experience: dict) -> str:
    entries = []
    for entry in experience["entries"]:
        bullets = []
        for item in entry["highlights"]:
            label = f'<span class="label">{esc(item["label"])}:</span> ' if item.get("label") else ""
            text = esc(item["text"])
            if item.get("seminars"):
                seminars = "; ".join(
                    f'{esc(s["title"])} ({esc(s["hours"])} h)' for s in item["seminars"]
                )
                bullets.append(f'    <li>{label}{text} {seminars}.</li>')
            else:
                bullets.append(f'    <li>{label}{text}</li>')
        entries.append(f"""  <div class="entry">
    <div class="entry-head"><span class="entry-title">{esc(entry['role'])}</span><span class="entry-date">{esc(short_range(entry['start'], entry.get('end')))}</span></div>
    <div class="entry-org"><em>{esc(entry['organization'])}</em>, {esc(entry['location'])}</div>
    <ul class="bullets">
{chr(10).join(bullets)}
    </ul>
  </div>""")
    return "<section aria-label=\"Academic and professional experience\">\n  <h2>Academic and professional experience</h2>\n" + "\n".join(entries) + "\n</section>\n"


def render_publications(publications: dict) -> str:
    groups = [("Under review", "under-review"), ("Doctoral dissertation", "completed"), ("Published", "published")]
    parts = ['<section aria-label="Publications and manuscripts">', "  <h2>Publications and manuscripts</h2>"]
    for title, status in groups:
        entries = [p for p in publications["entries"] if p["status"] == status]
        if not entries:
            continue
        parts.append(f'  <h3 class="sub-label">{title}</h3>')
        parts.append('  <ul class="refs" style="list-style:none;padding-left:10pt;">')
        for p in entries:
            if p["type"] == "dissertation":
                text = (
                    f'{esc(p["authors"])}. ({esc(p["year"])}). <em>{rich(p["title"])}</em>. '
                    f'{esc(p["venue"])}.'
                )
                if p.get("note"):
                    text += f' {esc(p["note"])}.'
            elif status == "published":
                text = (
                    f'{esc(p["authors"])}. ({esc(p["year"])}). “{rich(p["title"])}.” '
                    f'<em>{esc(p["venue"])}</em>, {esc(p["volume"])}({esc(p["issue"])}), {esc(p["pages"])}.'
                )
            else:
                text = (
                    f'{esc(p["authors"])}. ({esc(p["year"])}). “{rich(p["title"])}.” '
                    f'<em>{esc(p["venue"])}</em>.'
                )
            parts.append(f"    <li>{text}</li>")
        parts.append("  </ul>")
    parts.append("</section>\n")
    return "\n".join(parts)


def render_talks(talks: dict) -> str:
    items = []
    for talk in talks["entries"]:
        event = f'<em>{esc(talk["event"])}</em>'
        if talk["status"] == "accepted":
            phrase = f'Accepted for oral presentation at the {event}, {esc(talk["location"])}'
        elif talk["type"] == "poster":
            phrase = f'Presented as a poster at {event}, {esc(talk["location"])}'
        else:
            phrase = f'Presented as an oral presentation at the {event}, {esc(talk["location"])}'
        items.append(
            f'    <li>Huang, Xiaoyun. ({esc(talk["year"])}). “{rich(talk["title"])}.” {phrase}.</li>'
        )
    return (
        '<section aria-label="Selected conference presentations">\n'
        "  <h2>Selected conference presentations</h2>\n"
        '  <ul class="refs" style="list-style:none;padding-left:10pt;">\n'
        + "\n".join(items)
        + "\n  </ul>\n</section>\n"
    )


def render_competences(skills: dict) -> str:
    items = []
    for group in skills["groups"]:
        parts = []
        for item in group["items"]:
            if item.get("cv"):
                parts.append(esc(item["cv"]))
            elif item.get("detail"):
                parts.append(f'{esc(item["name"])} ({esc(soft_lower(item["detail"]))})')
            else:
                parts.append(esc(item["name"]))
        items.append(f'    <li><span class="label">{esc(group["title"])}:</span> {"; ".join(parts)}.</li>')
    lang_parts = []
    for lang in skills["languages"]:
        text = esc(lang["name"])
        if lang["level"] == "Native":
            text += " (native)"
        else:
            text += f' ({esc(lang["level"])}' + (f', {esc(lang["note"]).lower()}' if lang.get("note") else "") + ")"
        lang_parts.append(text)
    items.append(f'    <li><span class="label">Languages:</span> {"; ".join(lang_parts)}.</li>')
    return (
        '<section aria-label="Competences">\n  <h2>Competences</h2>\n  <ul class="bullets">\n'
        + "\n".join(items)
        + "\n  </ul>\n</section>\n"
    )


def render_training(training: dict) -> str:
    entries = []
    for entry in training["entries"]:
        entries.append(f"""  <div class="entry">
    <div class="entry-head"><span class="entry-title">{esc(entry['title'])}</span><span class="entry-date">{esc(short_range(entry['start'], entry.get('end')))}</span></div>
    <div class="entry-org"><em>{esc(entry['organizer'])}</em>, {esc(entry['location'])}</div>
    <p class="entry-detail">{esc(entry['detail'])}</p>
  </div>""")
    return (
        '<section aria-label="Advanced training">\n  <h2>Advanced training</h2>\n'
        + "\n".join(entries)
        + "\n</section>\n"
    )


def render_interests(profile: dict) -> str:
    return (
        '<section aria-label="Interests">\n  <h2>Interests</h2>\n'
        f"  <p>{esc(soft_lower(', '.join(profile['beyond']['items'])))}.</p>\n</section>\n"
    )


def find_browser() -> str | None:
    env = os.environ.get("CHROME_PATH")
    candidates = [env] if env else []
    candidates += [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/microsoft-edge",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    return None


def main() -> int:
    profile = load("profile.json")
    education = load("education.json")
    experience = load("experience.json")
    publications = load("publications.json")
    talks = load("talks.json")
    skills = load("skills.json")
    training = load("training.json")

    font_base = (ROOT / "assets" / "fonts").as_uri().rstrip("/") + "/"
    tokens = {
        "FONT_BASE": font_base,
        "HEADER": render_header(profile),
        "SUMMARY": render_summary(profile),
        "EDUCATION": render_education(profile, education),
        "EXPERIENCE": render_experience(experience),
        "PUBLICATIONS": render_publications(publications),
        "TALKS": render_talks(talks),
        "COMPETENCES": render_competences(skills),
        "TRAINING": render_training(training),
        "INTERESTS": render_interests(profile),
    }
    html_out = TEMPLATE.read_text(encoding="utf-8")
    for key, value in tokens.items():
        html_out = html_out.replace("{{" + key + "}}", value)

    build_dir = ROOT / ".build"
    build_dir.mkdir(exist_ok=True)
    rendered = build_dir / "cv.html"
    rendered.write_text(html_out, encoding="utf-8", newline="\n")

    browser = find_browser()
    if not browser:
        print("Chrome/Edge was not found. Install one, or set CHROME_PATH. Rendered HTML:", rendered, file=sys.stderr)
        return 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if OUTPUT.exists():
        OUTPUT.unlink()
    user_dir = Path(tempfile.mkdtemp(prefix="xh-cv-chrome-"))
    args = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--disable-extensions",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-crash-reporter",
        "--disable-breakpad",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=6000",
        f"--user-data-dir={user_dir}",
        f"--print-to-pdf={OUTPUT}",
        rendered.as_uri(),
    ]
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=120)
    finally:
        shutil.rmtree(user_dir, ignore_errors=True)
    if result.returncode != 0 or not OUTPUT.exists():
        print("PDF generation failed (exit", result.returncode, ").", file=sys.stderr)
        print((result.stderr or "")[-2000:], file=sys.stderr)
        return 1

    # Report what was produced.
    try:
        from pypdf import PdfReader  # type: ignore

        pages = len(PdfReader(str(OUTPUT)).pages)
        print(f"Wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size:,} bytes, {pages} pages)")
    except Exception:  # pypdf is optional
        print(f"Wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size:,} bytes)")
    # Keep the build folder clean; the rendered HTML can be recreated any time.
    try:
        rendered.unlink()
        build_dir.rmdir()
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())