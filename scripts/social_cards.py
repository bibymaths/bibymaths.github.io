#!/usr/bin/env python3
"""Generate 1200×630 social-preview cards (port of the Hugo-era generate_social_cards.rb).

Cards come from:
  - data/social_cards.yaml            (static cards: site, sections, dossiers, publications)
  - src/content/blog/*/index.md(x)    (published posts under /blog/ → slug "blog-<folder>"; not /posts/)
  - data/conferences.yaml             (→ slug "conference-<id>")
SVGs are written to public/images/social/<slug>.svg; with --png each is rendered to PNG
with rsvg-convert (as in the old CI). Output is gitignored and regenerated on every build.

  python3 scripts/social_cards.py                 # SVG only
  python3 scripts/social_cards.py --png           # SVG + PNG (fails if rsvg-convert is missing)
  python3 scripts/social_cards.py --png --allow-missing-png   # local builds without librsvg
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

SITE_ROOT = Path(__file__).resolve().parents[1]


def find_repo_root() -> Path:
    for candidate in (SITE_ROOT, *SITE_ROOT.parents):
        if (candidate / "data" / "projects.yaml").exists():
            return candidate
    raise SystemExit("data/projects.yaml not found above " + str(SITE_ROOT))


REPO_ROOT = find_repo_root()
OUT = SITE_ROOT / "public" / "images" / "social"


def front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    return (yaml.safe_load(match.group(1)) or {}) if match else {}


def wrap(title: str, width: int = 31, max_lines: int = 3) -> list[str]:
    lines = [""]
    for word in title.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append(word)
        else:
            lines[-1] = f"{lines[-1]} {word}".strip()
    return lines[:max_lines]


def svg(card: dict) -> str:
    esc = lambda value: html.escape(str(value or ""), quote=True)  # noqa: E731
    title_lines = "\n".join(
        f'  <text x="80" y="{285 + i * 76}" fill="#f8fafc" font-family="Arial,Helvetica,sans-serif" '
        f'font-size="64" font-weight="700">{esc(line)}</text>'
        for i, line in enumerate(wrap(str(card["title"])))
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc">
  <title id="title">{esc(card['title'])}</title><desc id="desc">{esc(card.get('subtitle'))}</desc>
  <rect width="1200" height="630" fill="#0f172a"/>
  <circle cx="1080" cy="90" r="230" fill="#2563eb" opacity=".18"/>
  <circle cx="1050" cy="560" r="320" fill="#38bdf8" opacity=".08"/>
  <path d="M80 104h88" stroke="#7dd3fc" stroke-width="8"/>
  <text x="80" y="165" fill="#7dd3fc" font-family="Arial,Helvetica,sans-serif" font-size="26" font-weight="700" letter-spacing="3">{esc(str(card.get('eyebrow') or '').upper())}</text>
{title_lines}
  <text x="80" y="515" fill="#cbd5e1" font-family="Arial,Helvetica,sans-serif" font-size="30">{esc(card.get('subtitle'))}</text>
  <text x="80" y="570" fill="#94a3b8" font-family="Arial,Helvetica,sans-serif" font-size="24">bibymaths.github.io · Abhinav Mishra</text>
</svg>
"""


def collect() -> list[dict]:
    cards = list(yaml.safe_load((REPO_ROOT / "data" / "social_cards.yaml").read_text(encoding="utf-8")) or [])
    blog_dir = SITE_ROOT / "src" / "content" / "blog"
    for post in sorted(blog_dir.glob("*/index.md*")) if blog_dir.is_dir() else []:
        meta = front_matter(post)
        if meta.get("draft"):
            continue
        # legacy /posts/… entries had no card in Hugo (the Ruby generator read content/blog/ only); they use site.png
        if str(meta.get("path") or "").startswith("/posts/"):
            continue
        cards.append({
            "slug": f"blog-{post.parent.name}",
            "eyebrow": meta.get("kind") or "Blog",
            "title": meta.get("title") or post.parent.name,
            "subtitle": meta.get("description") or "Research notes by Abhinav Mishra",
        })
    conferences = (yaml.safe_load((REPO_ROOT / "data" / "conferences.yaml").read_text(encoding="utf-8")) or {}).get("conferences") or []
    for event in conferences:
        cards.append({
            "slug": f"conference-{event['id']}",
            "eyebrow": event.get("status"),
            "title": event.get("name"),
            "subtitle": ", ".join(x for x in (event.get("city"), event.get("country")) if x),
        })
    slugs = [c["slug"] for c in cards]
    dupes = sorted({s for s in slugs if slugs.count(s) > 1})
    if dupes:
        raise SystemExit(f"duplicate social-card slugs: {dupes}")
    return cards


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--allow-missing-png", action="store_true")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    cards = collect()
    for card in cards:
        (OUT / f"{card['slug']}.svg").write_text(svg(card), encoding="utf-8")
    print(f"social_cards: {len(cards)} SVG cards in {OUT.relative_to(SITE_ROOT)}")

    if args.png:
        rsvg = shutil.which("rsvg-convert")
        if not rsvg:
            msg = "rsvg-convert not found (Fedora: librsvg2-tools, Ubuntu: librsvg2-bin)"
            if args.allow_missing_png:
                print(f"social_cards: {msg}; PNGs skipped")
                return 0
            raise SystemExit(msg)
        for card in cards:
            src = OUT / f"{card['slug']}.svg"
            subprocess.run([rsvg, "--width", "1200", "--height", "630", str(src), "--output", str(src.with_suffix(".png"))], check=True)
        print(f"social_cards: {len(cards)} PNGs rendered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
