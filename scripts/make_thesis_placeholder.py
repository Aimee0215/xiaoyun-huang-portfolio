#!/usr/bin/env python3
"""Write a small placeholder PDF for the doctoral dissertation download.

Usage:
    python scripts/make_thesis_placeholder.py

The website links to downloads/xiaoyun-huang-dissertation.pdf. Until the
final thesis PDF is supplied, replace that file with the real one (same
filename) or run this script to recreate the placeholder.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "downloads" / "xiaoyun-huang-dissertation.pdf"

LINES = [
    ("F1", 20, "Xiaoyun Huang"),
    ("F1", 14, "Doctoral dissertation - PDF placeholder"),
    ("F1", 11, "Replace downloads/xiaoyun-huang-dissertation.pdf with the final thesis file."),
]


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf() -> bytes:
    stream_parts = ["BT"]
    y = 760
    for index, (font, size, text) in enumerate(LINES):
        if index == 0:
            stream_parts.append(f"/{font} {size} Tf 72 {y} Td ({_pdf_escape(text)}) Tj")
            y -= 34
        else:
            stream_parts.append(f"0 -{28 if index == 2 else 34} Td /{font} {size} Tf ({_pdf_escape(text)}) Tj")
    stream_parts.append("ET")
    stream = ("\n".join(stream_parts)).encode("latin-1", "replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode("latin-1"))
        pdf.extend(body)
        pdf.extend(b"\nendobj\n")

    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(pdf)


def main() -> int:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    data = build_pdf()
    OUTPUT.write_bytes(data)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(data):,} bytes) - placeholder for the final thesis PDF")
    return 0


if __name__ == "__main__":
    sys.exit(main())
