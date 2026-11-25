#!/usr/bin/env python3
"""Compare the <head> SEO fields of Hugo baseline pages with the new Astro build (P2.2, Phase 3).

For each URL path it prints one line per field: same / MISSING (in Hugo, not in the new page) /
added (only in the new page) / DIFF, then one line per JSON-LD @type.

Normalisation, so that only real differences show:
- Hugo emitted many OG/Twitter tags twice (PaperMod plus layouts/partials/extend_head.html);
  repeated identical values count once, and empty values ("None", "") are ignored.
- Root-relative URLs are resolved against https://bibymaths.github.io/.
- ISO timestamps are compared as instants (Hugo +00:00 vs JavaScript .000Z); Hugo's
  0001-01-01 "no date" placeholder counts as absent (D-17).
- Text is compared with whitespace collapsed and HTML entities unescaped.
- BlogPosting `articleBody` and `wordCount` are ignored (intentionally dropped, D-17).

Known intentional differences still print, marked `intentional`, so the reader sees them:
og:locale en_US (D-17); CreativeWork author lists all authors from outputs.yaml (D-U11).

Usage (from the repository root, after `npm run build` in site/):
  python3 migration/tools/head_parity.py / /about/
  python3 migration/tools/head_parity.py /research/phoskintime/ --strict   # exit 1 on MISSING/DIFF
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

REPO = Path(__file__).resolve().parents[2]
BASELINE = REPO / "migration" / "baseline"
DIST = REPO / "site" / "dist"
SITE = "https://bibymaths.github.io/"
INTENTIONAL = {"og:locale"}  # D-17
IGNORED_LD_KEYS = {"articleBody", "wordCount"}  # D-17
# D-U11: publication pages list every author from outputs.yaml (CreativeWork and its subtype
# ScholarlyArticle, e.g. /publications/mishra-2019-prostate/)
INTENTIONAL_LD_KEYS = {"CreativeWork": {"author"}, "ScholarlyArticle": {"author"}}

FIELDS = [
    ("title", "title"), ("description", "meta description"), ("keywords", "meta keywords"),
    ("canonical", "link canonical"), ("hreflang alternate", "link alternate"), ("robots", "meta robots"),
    ("theme-color", "meta theme-color"), ("TileColor", "meta msapplication-TileColor"),
    ("og:type", "meta og:type"), ("og:title", "meta og:title"), ("og:description", "meta og:description"),
    ("og:url", "meta og:url"), ("og:image", "meta og:image"), ("og:site_name", "meta og:site_name"),
    ("og:locale", "meta og:locale"), ("article:section", "meta article:section"),
    ("article:published_time", "meta article:published_time"), ("article:modified_time", "meta article:modified_time"),
    ("article:tag", "meta article:tag"),
    ("twitter:card", "meta twitter:card"), ("twitter:title", "meta twitter:title"),
    ("twitter:description", "meta twitter:description"), ("twitter:image", "meta twitter:image"),
    ("favicon .ico", "link icon"), ("favicon 16", "link icon image/png sizes=16x16"),
    ("favicon 32", "link icon image/png sizes=32x32"), ("apple-touch-icon", "link apple-touch-icon"),
    ("mask-icon", "link mask-icon"), ("RSS link", "link alternate application/rss+xml"),
]


class Head(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.fields: dict[str, list[str]] = {}
        self.jsonld: list[dict] = []
        self.in_head = True
        self.capture: str | None = None
        self.buf = ""

    def add(self, key: str, value: str) -> None:
        self.fields.setdefault(key, [])
        if value not in self.fields[key]:
            self.fields[key].append(value)

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.in_head = False
        if not self.in_head:
            return
        a = dict(attrs)
        if tag == "title":
            self.capture, self.buf = "title", ""
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.add(f"meta {key}", a.get("content") or "")
        elif tag == "link":
            key = f"link {a.get('rel')}" + (f" {a['type']}" if a.get("type") else "") + (f" sizes={a['sizes']}" if a.get("sizes") else "")
            self.add(key, a.get("href") or "")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self.capture, self.buf = "ld", ""

    def handle_endtag(self, tag):
        if tag == "title" and self.capture == "title":
            self.add("title", self.buf.strip())
            self.capture = None
        elif tag == "script" and self.capture == "ld":
            data = json.loads(self.buf)
            self.jsonld.extend(data if isinstance(data, list) else [data])
            self.capture = None

    def handle_data(self, data):
        if self.capture:
            self.buf += data


def norm(value):
    if value in (None, "", "None"):
        return None
    if isinstance(value, str):
        if value.startswith("0001-01-01"):
            return None  # Hugo's placeholder for "no date" (D-17: omitted)
        if re.match(r"^\d{4}-\d\d-\d\dT", value):
            return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
        if value.startswith("/"):
            return urljoin(SITE, value)
        value = " ".join(html.unescape(value).split()) or None  # whitespace and &amp; are not differences
    return value


def page_file(root: Path, url_path: str) -> Path:
    return root / url_path.strip("/") / "index.html" if url_path.strip("/") else root / "index.html"


def compare(url_path: str) -> int:
    old_file, new_file = page_file(BASELINE, url_path), page_file(DIST, url_path)
    print(f"\n## {url_path}")
    if not old_file.exists():
        print(f"  baseline missing: {old_file.relative_to(REPO)}")
        return 1
    if not new_file.exists():
        print(f"  new page missing: {new_file.relative_to(REPO)} (not built yet)")
        return 1
    old, new = Head(), Head()
    old.feed(old_file.read_text(encoding="utf-8"))
    new.feed(new_file.read_text(encoding="utf-8"))
    problems = 0
    for label, key in FIELDS:
        a = sorted({v for v in (norm(x) for x in old.fields.get(key, [])) if v})
        b = sorted({v for v in (norm(x) for x in new.fields.get(key, [])) if v})
        if a == b:
            status = "same"
        elif a and not b:
            status = "MISSING"
        elif b and not a:
            status = "added"
        else:
            status = "intentional" if label in INTENTIONAL else "DIFF"
        problems += status in ("MISSING", "DIFF")
        print(f"  {label:24} {status:11} hugo={a} new={b}"[:300])
    old_ld = {d.get("@type"): d for d in old.jsonld}
    new_ld = {d.get("@type"): d for d in new.jsonld}
    for t in sorted(set(old_ld) | set(new_ld), key=str):
        a = {k: norm(v) for k, v in old_ld.get(t, {}).items() if k not in IGNORED_LD_KEYS}
        b = {k: norm(v) for k, v in new_ld.get(t, {}).items() if k not in IGNORED_LD_KEYS}
        if t not in new_ld:
            status = "MISSING"
        elif t not in old_ld:
            status = "added"
        else:
            diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
            allowed = INTENTIONAL_LD_KEYS.get(t, set())
            real = [k for k in diff if k not in allowed]
            if real:
                status = f"DIFF {real}"
            elif diff:
                status = f"intentional {diff}"
            else:
                status = "same"
        problems += status == "MISSING" or status.startswith("DIFF")
        print(f"  JSON-LD {str(t):17} {status}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="URL paths such as / or /about/")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any field is MISSING or DIFF")
    args = ap.parse_args()
    total = sum(compare(p) for p in args.paths)
    print(f"\n{total} MISSING/DIFF field(s)")
    return 1 if (args.strict and total) else 0


if __name__ == "__main__":
    sys.exit(main())
