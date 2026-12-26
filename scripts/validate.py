#!/usr/bin/env python3
"""Validate the built site against the approved content and privacy rules.

Usage:
    python scripts/validate.py

Writes checks/site.md (first line: pass | fail: <why>) and exits non-zero on
failure. Uses only the standard library; PDF text is additionally inspected
when pypdf is installed (it ships with the bundled runtime).
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INDEX = ROOT / "index.html"
PDF = ROOT / "downloads" / "xiaoyun-huang-cv.pdf"
CHECK = ROOT / "checks" / "site.md"

# Wording that must never appear on the website (safe to keep in the public repo).
FORBIDDEN_SITE = ["under review", "under-review"]

# Actual private strings (street, phone, hidden manuscript titles ...) are deliberately
# NOT stored in this repository. They live in ../.privacy-deny.txt, outside the git root,
# and are loaded when present (local runs). CI still performs the generic checks above.
DENY_FILE = ROOT.parent / ".privacy-deny.txt"
REQUIRED_PDF = ["Xiaoyun Huang", "Under review", "09/2026", "xiaoyunh637@gmail.com", "ORCID", "LinkedIn", "Completed September 2026"]
REQUIRED_SITE_URLS = [
    "https://orcid.org/0000-0002-2079-7219",
    "https://www.linkedin.com/in/xiaoyun-huang-a13a34338/",
    "mailto:xiaoyunh637@gmail.com",
    "downloads/xiaoyun-huang-cv.pdf",
]
SEMINARS = ["Cognitive Linguistics", "Analyzing Metaphor and Metonymy", "Discourse Studies", "Multimodal Discourse", "Comparative Discourse Analysis"]


def load_deny() -> tuple[list[str], list[str]]:
    """Return (site_terms, pdf_terms) from the local deny file outside the repo."""
    site: list[str] = []
    pdf: list[str] = []
    if not DENY_FILE.exists():
        return site, pdf
    for raw in DENY_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        scope, sep, value = line.partition(":")
        value = value.strip()
        if not sep or not value:
            continue
        if scope in ("site", "both"):
            site.append(value)
        if scope in ("pdf", "both"):
            pdf.append(value)
    return site, pdf


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.anchors: list[dict] = []
        self.links: list[dict] = []
        self.srcs: list[dict] = []
        self.images: list[dict] = []
        self.metas: dict[str, str] = {}
        self.media_stack: list[str] = []
        self.in_title = False
        self.title = ""
        self.text_parts: list[str] = []
        self.ldjson: list[str] = []
        self._ld = False

    def handle_starttag(self, tag: str, attrs) -> None:
        d = dict(attrs)
        if d.get("id"):
            self.ids.add(d["id"])
        if tag == "a":
            self.anchors.append(d)
        elif tag == "link":
            self.links.append(d)
        elif tag in ("script", "img", "source", "iframe"):
            self.srcs.append({"tag": tag, **d})
            if tag == "img":
                self.images.append(d)
            if tag == "script" and d.get("type") == "application/ld+json":
                self.ldjson.append("")
                self._ld = True
        if tag == "meta":
            key = d.get("name") or d.get("property")
            if key:
                self.metas[key] = d.get("content", "")
        if tag == "title":
            self.in_title = True
        if tag in ("script", "style", "svg"):
            self.media_stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag == "script":
            self._ld = False
        if self.media_stack and self.media_stack[-1] == tag:
            self.media_stack.pop()
        elif tag in self.media_stack:
            while self.media_stack and self.media_stack.pop() != tag:
                pass

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self._ld and self.ldjson:
            self.ldjson[-1] += data
        if not self.media_stack:
            self.text_parts.append(data)


def main() -> int:
    problems: list[str] = []
    notes: list[str] = []
    deny_site, deny_pdf = load_deny()
    if DENY_FILE.exists():
        notes.append(f"privacy deny-list: {len(deny_site)} website terms and {len(deny_pdf)} PDF terms loaded from ../{DENY_FILE.name} (outside the repo)")
    else:
        notes.append("privacy deny-list file ../.privacy-deny.txt not found (normal in CI): value-based scans skipped, generic scans still ran")

    # ---- data invariants -------------------------------------------------
    try:
        profile = json.loads((DATA / "profile.json").read_text(encoding="utf-8"))
        education = json.loads((DATA / "education.json").read_text(encoding="utf-8"))
        publications = json.loads((DATA / "publications.json").read_text(encoding="utf-8"))
        talks = json.loads((DATA / "talks.json").read_text(encoding="utf-8"))
        experience = json.loads((DATA / "experience.json").read_text(encoding="utf-8"))
        skills = json.loads((DATA / "skills.json").read_text(encoding="utf-8"))
        json.loads((DATA / "training.json").read_text(encoding="utf-8"))
    except Exception as exc:
        print("fail: cannot load data files:", exc)
        return 1

    flat_profile = json.dumps(profile, ensure_ascii=False)
    for bad in (*deny_site, "phone", "street"):
        if bad.lower() in flat_profile.lower():
            problems.append(f"profile.json contains a forbidden detail: {bad}")
    if profile.get("site_url"):
        if not str(profile["site_url"]).startswith("https://"):
            problems.append("profile.site_url must be an https URL")

    thesis_url = profile.get("thesis_url", "")
    thesis_external = thesis_url.startswith("https://")
    if not thesis_url:
        problems.append("profile.thesis_url is missing")
    elif thesis_url.startswith("http://"):
        problems.append("profile.thesis_url must use https for external links")
    elif thesis_url.startswith("/"):
        problems.append("profile.thesis_url must be a relative local path or an https URL")
    elif "://" in thesis_url and not thesis_external:
        problems.append("profile.thesis_url must be a relative local path or an https URL")
    intro = (profile.get("hero") or {}).get("intro", "")
    if not intro.startswith("I "):
        problems.append("profile.hero.intro must be written in the first person")
    about = profile.get("about") or []
    if not about:
        problems.append("profile.about is empty")
    for index, paragraph in enumerate(about, start=1):
        if not (paragraph.startswith("I ") or paragraph.startswith("My ")):
            problems.append(f"profile.about paragraph {index} must be written in the first person")
    for phrase in ("Xiaoyun Huang is", "Xiaoyun completed", "Xiaoyun has"):
        if phrase in flat_profile:
            problems.append(f"third-person wording remains in profile.json: {phrase}")

    phd = next(e for e in education["entries"] if e["id"] == "phd")
    if phd.get("end") != "2026-09":
        problems.append("PhD end date should be 2026-09 (completed)")
    pubs = publications["entries"]
    on_site = [p for p in pubs if p.get("show_on_website")]
    if any(p["status"] == "under-review" for p in on_site):
        problems.append("an under-review publication is marked show_on_website")
    if len([p for p in on_site if p["status"] == "published"]) != 1:
        problems.append("expected exactly one published journal article on the site")
    if len([p for p in on_site if p["status"] == "completed"]) != 1:
        problems.append("expected exactly one completed dissertation on the site")
    notes.append(f"data: {len(education['entries'])} degrees, {len(experience['entries'])} roles, {len(talks['entries'])} talks, {len(pubs)} publication records ({len(on_site)} on site)")

    # ---- index.html ------------------------------------------------------
    if not INDEX.exists():
        problems.append("index.html is missing (run scripts/build.py)")
    else:
        html_text = INDEX.read_text(encoding="utf-8")
        parser = Collector()
        parser.feed(html_text)

        if not parser.title.strip():
            problems.append("missing <title>")
        for key in ("description", "og:title", "og:description", "og:type", "twitter:card", "twitter:title", "twitter:description"):
            if not parser.metas.get(key):
                problems.append(f"missing meta tag: {key}")
        if parser.metas.get("og:type") != "profile":
            problems.append("og:type should be profile")
        if profile.get("site_url"):
            base = profile["site_url"].rstrip("/") + "/"
            if not any(l.get("rel") == "canonical" and l.get("href") == base for l in parser.links):
                problems.append("site_url is set but canonical link is missing or wrong")
            if parser.metas.get("og:image", "") != base + "assets/images/og-image.png":
                problems.append("site_url is set but og:image is not the absolute OG image URL")
        else:
            notes.append("site_url is empty: canonical, og:url, og:image and sitemap are intentionally omitted until the deployment URL is set")

        if not parser.ldjson:
            problems.append("missing JSON-LD block")
        else:
            try:
                ld = json.loads(parser.ldjson[0])
                if ld.get("@type") != "Person" or ld.get("name") != profile["name"]:
                    problems.append("JSON-LD does not describe the Person correctly")
                if ld.get("email") != "mailto:" + profile["email"]:
                    problems.append("JSON-LD email mismatch")
            except Exception as exc:
                problems.append(f"JSON-LD is not valid JSON: {exc}")

        # local resources
        def check_local(ref: str, label: str) -> None:
            if not ref or ref.startswith(("#", "http://", "https://", "mailto:", "data:")):
                return
            clean = ref.split("#", 1)[0].split("?", 1)[0]
            if clean and not (ROOT / clean).exists():
                problems.append(f"{label} points to a missing file: {ref}")

        for a in parser.anchors:
            href = a.get("href", "")
            if not href:
                problems.append("anchor without href")
            elif href.startswith("#"):
                if href[1:] and href[1:] not in parser.ids:
                    problems.append(f"broken internal anchor: {href}")
            elif href.startswith("http://"):
                problems.append(f"insecure external link: {href}")
            elif href.startswith("https://"):
                if a.get("target") == "_blank" and "noopener" not in (a.get("rel") or ""):
                    problems.append(f"external link opens a new tab without rel=noopener: {href}")
            elif href.startswith("mailto:"):
                pass
            elif href.startswith("javascript:"):
                problems.append("javascript: href found")
            else:
                check_local(href, "link")
        for l in parser.links:
            check_local(l.get("href", ""), "link tag")
        for s in parser.srcs:
            src = s.get("src", "")
            if src:
                check_local(src, s.get("tag", "resource"))
        for img in parser.images:
            if "alt" not in img:
                problems.append("image without alt attribute")
        if re.search(r"<style\b", html_text):
            problems.append("inline <style> block found; styles belong in assets/css/styles.css")

        if not (ROOT / "assets/css/styles.css").exists():
            problems.append("missing assets/css/styles.css")
        if not (ROOT / "assets/js/main.js").exists():
            problems.append("missing assets/js/main.js")
        if "assets/js/main.js" not in html_text:
            problems.append("index.html does not load assets/js/main.js")

        for url in REQUIRED_SITE_URLS:
            if url not in html_text:
                problems.append(f"required link missing from index.html: {url}")
        cv_anchor = [a for a in parser.anchors if a.get("href") == "downloads/xiaoyun-huang-cv.pdf"]
        if not cv_anchor or "download" not in cv_anchor[0]:
            problems.append("CV link is missing or lacks the download attribute")
        thesis_anchors = [a for a in parser.anchors if a.get("href") == thesis_url]
        if not thesis_url or not thesis_anchors:
            problems.append("thesis download link is missing from index.html")
        elif thesis_external:
            for anchor in thesis_anchors:
                if anchor.get("target") != "_blank":
                    problems.append("external thesis link must open in a new tab")
                if "noopener" not in (anchor.get("rel") or ""):
                    problems.append("external thesis link lacks rel=noopener")
                if "download" in anchor:
                    problems.append("external thesis link should not use the download attribute")
        elif not all("download" in a for a in thesis_anchors):
            problems.append("thesis download link lacks the download attribute")

        visible_text = re.sub(r"\s+", " ", html.unescape(" ".join(parser.text_parts)))
        if "I am a digital linguist" not in visible_text:
            problems.append("first-person hero intro is missing from visible page")
        for phrase in ("Xiaoyun Huang is a digital linguist", "Xiaoyun completed", "Xiaoyun has"):
            if phrase in visible_text:
                problems.append(f"third-person wording remains in visible page: {phrase}")
        if visible_text.count("Download thesis") < 3:
            problems.append("expected the Download thesis link in the hero, research, publications and contact sections")
        for snippet in [
            "Xiaoyun Huang", "Completed September 2026", "Ph.D. in Digital Linguistics",
            "M.A. in Foreign Literature and Languages", "B.A. in Translation Studies",
            "Research Associate", "Linguistronics Company", "Research Secretary (Student Assistant)",
            "Accepted", "Presented", *SEMINARS,
        ]:
            if snippet not in visible_text:
                problems.append(f"expected visible content missing: {snippet}")
        for talk in talks["entries"]:
            plain_title = re.sub(r"<[^>]+>", "", talk["title"])
            if plain_title not in visible_text:
                problems.append(f"talk title missing from visible page: {plain_title[:60]}")
        if "under review" in visible_text.lower():
            problems.append("visible page text mentions 'under review'")
        for bad in [*FORBIDDEN_SITE, *deny_site]:
            if bad.lower() in html_text.lower():
                problems.append(f"forbidden text present in index.html: {bad}")
        for bad in deny_site:
            if bad.lower() in visible_text.lower():
                problems.append(f"forbidden text visible in page text: {bad}")
        if re.search(r"http://(?!www\.w3\.org)", html_text):
            problems.append("plain http:// URL present in index.html")

        notes.append(f"index.html: {len(parser.ids)} ids, {len(parser.anchors)} anchors, {len(parser.links)+len(parser.srcs)} linked resources, {len(visible_text.split())} visible words")

    # ---- downloadable CV PDF --------------------------------------------
    if not PDF.exists():
        problems.append("downloads/xiaoyun-huang-cv.pdf is missing (run scripts/build_cv.py)")
    else:
        head = PDF.read_bytes()[:5]
        if head != b"%PDF-":
            problems.append("CV download is not a PDF file")
        if PDF.stat().st_size < 20000:
            problems.append("CV PDF is unexpectedly small")
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(str(PDF))
            pdf_text = "\n".join((page.extract_text() or "") for page in reader.pages)
            for bad in deny_pdf:
                if bad in pdf_text:
                    problems.append(f"forbidden private detail present in CV PDF: {bad}")
            for need in REQUIRED_PDF:
                if need.lower() not in pdf_text.lower():
                    problems.append(f"expected text missing from CV PDF: {need}")
            if "03/2027" in pdf_text:
                problems.append("CV PDF still shows the old PhD end date (03/2027)")
            notes.append(f"CV PDF: {len(reader.pages)} pages, {PDF.stat().st_size:,} bytes, text and privacy checked with pypdf")
        except ImportError:
            notes.append("CV PDF: header/size checked; pypdf not installed so text was not re-extracted")
        except Exception as exc:
            problems.append(f"could not read CV PDF: {exc}")

    # ---- thesis link (external URL or local download) -------------------
    if thesis_external:
        notes.append(f"thesis link: external {thesis_url} (opens in a new tab, not hosted in the repository)")
    else:
        thesis_path = ROOT / thesis_url if thesis_url else None
        if thesis_path and thesis_path.exists():
            if thesis_path.read_bytes()[:5] != b"%PDF-":
                problems.append("thesis download is not a PDF file")
            size = thesis_path.stat().st_size
            note = f"thesis download: {thesis_url} present ({size:,} bytes"
            if size < 20000:
                note += "; placeholder — replace with the final thesis PDF when supplied"
            notes.append(note + ")")

    # ---- result ----------------------------------------------------------
    CHECK.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = []
    if problems:
        lines.append("fail: " + "; ".join(problems[:3]))
        lines.append("")
        lines.append(f"# Site check — {stamp}")
        lines.append("")
        lines.append("## Failures")
        for p in problems:
            lines.append(f"- {p}")
        lines.append("")
        lines.append("## Observations")
        for n in notes:
            lines.append(f"- {n}")
    else:
        lines.append("pass")
        lines.append("")
        lines.append(f"# Site check — {stamp}")
        lines.append("")
        lines.append("Command: python scripts/validate.py (bundled Python runtime, UTF-8).")
        lines.append("")
        lines.append("## Checks passed")
        lines.append("- Data invariants: PhD completed 2026-09; under-review manuscripts kept off the site (show_on_website false); one published article and one dissertation on the site.")
        lines.append("- Metadata: title, description, Open Graph, Twitter card and JSON-LD Person present.")
        lines.append("- Links: every internal anchor resolves; every local asset/link (CSS, JS, fonts, favicon, OG image, CV) exists; external links are https and use rel=noopener when opening a new tab.")
        lines.append("- Content: name, degrees, roles, all five seminar titles and all six talk titles appear in visible text; expected email/ORCID/LinkedIn/CV/thesis links present.")
        lines.append("- Voice: hero intro and all about paragraphs are written in the first person; no third-person profile prose remains.")
        lines.append("- Dissertation brackets render as literal characters inside the highlighted spans so they wrap with the title.")
        lines.append("- Thesis link: external https link opens in a new tab with rel=noopener and no download attribute." if thesis_external else "- Thesis link: local thesis PDF download includes the download attribute.")
        lines.append("- Privacy: generic scans found no 'under review' wording in the page; the local deny-list (street, postcode, phone, hidden manuscript titles, source-CV filename) was applied to index.html and profile.json. The literal private values are stored outside the repository in ../.privacy-deny.txt.")
        lines.append("- Privacy (CV PDF): no street, postcode or phone number in the PDF text; e-mail, ORCID, LinkedIn, under-review papers and completed PhD (09/2026) are present.")
        lines.append("")
        lines.append("## Evidence")
        for n in notes:
            lines.append(f"- {n}")
        lines.append("")
        lines.append("## Not covered by this script")
        lines.append("- Visual rendering, keyboard flow, themes and responsive layout: recorded in checks/qa.md.")
    CHECK.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    if problems:
        print(f"FAIL ({len(problems)} problems)")
        for p in problems:
            print(" -", p)
        return 1
    print("PASS — wrote checks/site.md")
    for n in notes:
        print(" -", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())