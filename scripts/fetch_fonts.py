#!/usr/bin/env python3
"""Fetch the self-hosted webfonts and their licences.

Run once (or again to refresh the fonts):
    python scripts/fetch_fonts.py

The site does not call any third-party font service at runtime; the files in
assets/fonts/ are committed with the repository. All three families are
published under the SIL Open Font License 1.1.
"""
from __future__ import annotations

import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
CDN = "https://cdn.jsdelivr.net/npm"

FILES = {
    "newsreader-latin-wght-normal.woff2": f"{CDN}/@fontsource-variable/newsreader/files/newsreader-latin-wght-normal.woff2",
    "newsreader-latin-wght-italic.woff2": f"{CDN}/@fontsource-variable/newsreader/files/newsreader-latin-wght-italic.woff2",
    "inter-latin-wght-normal.woff2": f"{CDN}/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
    "inter-latin-wght-italic.woff2": f"{CDN}/@fontsource-variable/inter/files/inter-latin-wght-italic.woff2",
    "jetbrains-mono-latin-wght-normal.woff2": f"{CDN}/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2",
    "OFL-Newsreader.txt": f"{CDN}/@fontsource-variable/newsreader/LICENSE",
    "OFL-Inter.txt": f"{CDN}/@fontsource-variable/inter/LICENSE",
    "OFL-JetBrainsMono.txt": f"{CDN}/@fontsource-variable/jetbrains-mono/LICENSE",
}


def main() -> int:
    FONTS.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, url in FILES.items():
        target = FONTS / name
        if target.exists() and target.stat().st_size > 0:
            print(f"exists  {name} ({target.stat().st_size} bytes)")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=45).read()
            target.write_bytes(data)
            print(f"saved   {name} ({len(data)} bytes)")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failed += 1
            print(f"FAILED  {name}: {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
