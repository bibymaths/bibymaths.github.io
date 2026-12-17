#!/usr/bin/env python3
"""Posters as SVG, old poster PDF URLs as stub PDFs (P5.3, D-67).

For each poster on /posters/ (data/conference_outputs.yaml, type Poster with a /posters/ URL; old PDF names in OLD_PDF):
  1. the poster PDF (Hugo's static/images/posters/, until cutover) → one SVG, public/posters/<id>.svg, with the
     converter and photo limit of the talk decks (talks/build_decks.py: pdftocairo, mutool fallback, photos
     > 2400 px or 400 KB re-encoded); skipped when the PDF is gone and the SVG exists;
  2. the old PDF URL (/images/posters/<name>.pdf) gets a one-page stub PDF: the poster's title and a link to
     https://bibymaths.github.io/posters/#<id> (user: stub PDFs; a .pdf URL cannot be redirected on GitHub Pages).
Both outputs are committed. The stub PDF is written directly (Helvetica, a URI link annotation; no dependency).

  python3 scripts/poster_svgs.py            # convert what is missing, write the stubs, check
  python3 scripts/poster_svgs.py --check    # check only
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import textwrap
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
REPO = SITE  # the Astro root is the repository root since cutover
sys.path.insert(0, str(REPO / "talks"))
from build_decks import complete_svg, convert_page, shrink_images  # noqa: E402

import yaml  # noqa: E402

SVG_DIR = SITE / "public" / "posters"
STUB_DIR = SITE / "public" / "images" / "posters"
SOURCES = [REPO / "static" / "images" / "posters"]  # Hugo static/ until cutover
SITE_URL = "https://bibymaths.github.io"


# The poster PDF URLs Hugo published (migration/urls/hugo.txt), by conference output id. Fixed: they are old URLs.
OLD_PDF = {
    "poster-nscsb-2016-docking": "nscsb2016.pdf",
    "poster-ifa-2023-fm-index": "ifa2023_fmindex.pdf",
    "poster-ifa-2023-multiomics": "ifa2023_dsdl.pdf",
}


# posters added after cutover: source PDF handed over in incoming/ (git-ignored); they have no old URL, so no stub
NEW_PDF = {
    "poster-cbc-2026-phoskintime": REPO / "incoming" / "cbc-2026" / "poster.pdf",
}


def posters() -> list[dict]:
    """Posters shown on /posters/ (conference outputs of type Poster with a /posters/ URL), with their old PDF."""
    outputs = yaml.safe_load((REPO / "data" / "conference_outputs.yaml").read_text())["outputs"]
    found = [{"id": o["id"], "title": o["title"], "pdf": OLD_PDF.get(o["id"])}
             for o in outputs if o.get("type") == "Poster" and str(o.get("url", "")).startswith("/posters/#")]
    missing = [p["id"] for p in found if not p["pdf"] and p["id"] not in NEW_PDF]
    if missing:
        raise SystemExit(f"posters without an old PDF name in OLD_PDF: {missing}")
    return found


def pdf_string(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def stub_pdf(title: str, url: str) -> bytes:
    """A one-page A4 PDF: the title, a sentence and the URL as a link."""
    lines = textwrap.wrap(title, 38)
    ops, y = [], 760
    for ln in lines:
        ops.append(f"BT /F2 20 Tf 72 {y} Td ({pdf_string(ln)}) Tj ET")
        y -= 26
    y -= 18
    ops.append(f"BT /F1 12 Tf 72 {y} Td (This poster is now on the website, as an image you can zoom:) Tj ET")
    y -= 22
    ops.append(f"BT /F1 12 Tf 0.12 0.37 0.75 rg 72 {y} Td ({pdf_string(url)}) Tj ET")
    width = int(len(url) * 12 * 0.556) + 4  # Helvetica average advance
    rect = f"[70 {y - 4} {72 + width} {y + 13}]"
    content = "\n".join(ops).encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> "
        b"/Contents 4 0 R /Annots [7 0 R] >>",
        b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        f"<< /Type /Annot /Subtype /Link /Rect {rect} /Border [0 0 0] /A << /S /URI /URI ({pdf_string(url)}) >> >>".encode("latin-1"),
        f"<< /Title ({pdf_string(title)}) /Producer (bibymaths.github.io poster_svgs.py) >>".encode("latin-1"),
    ]
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 8 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    problems = []
    for p in posters():
        name = p["pdf"]
        svg = SVG_DIR / f"{p['id']}.svg"
        if not name:
            src = NEW_PDF[p["id"]]
            if not args.check and src.is_file() and not complete_svg(svg):
                convert_page(src, 1, svg)
                shrink_images(svg)
            if not complete_svg(svg):
                problems.append(f"{p['id']}: {svg.relative_to(SITE)} missing or incomplete")
            continue
        stub = STUB_DIR / name
        if not args.check:
            src = next((d / name for d in SOURCES if (d / name).is_file()), None)
            if src and not complete_svg(svg):
                SVG_DIR.mkdir(parents=True, exist_ok=True)
                how = convert_page(src, 1, svg)
                shrunk = shrink_images(svg)
                print(f"{p['id']}: {src.name} → {svg.relative_to(SITE)} ({how}, {shrunk} photos shrunk)")
            STUB_DIR.mkdir(parents=True, exist_ok=True)
            stub.write_bytes(stub_pdf(p["title"], f"{SITE_URL}/posters/#{p['id']}"))
        if not complete_svg(svg):
            problems.append(f"{p['id']}: {svg.relative_to(SITE)} missing or incomplete")
        if not stub.is_file() or stub.stat().st_size > 10_000:
            problems.append(f"{p['id']}: stub {stub.relative_to(SITE)} missing or not a stub")
        else:
            text = subprocess.run(["pdftotext", str(stub), "-"], capture_output=True, text=True).stdout
            if f"/posters/#{p['id']}" not in text:
                problems.append(f"{p['id']}: stub text does not contain its link")
    if problems:
        print("poster_svgs: check failed:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print(f"poster_svgs: {len(posters())} posters as SVG; the old PDF URLs serve stubs linking to /posters/#<id>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
