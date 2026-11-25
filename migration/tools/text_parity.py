#!/usr/bin/env python3
"""Compare the visible main text of two HTML pages (Hugo baseline vs Astro build).

Usage:
  text_parity.py OLD.html NEW.html [--min-ratio 0.98] [--selector main|article|body]

Extracts text inside the first <main> (falls back to <article>, then <body>), skipping
<script>, <style>, <nav>, <noscript>, <svg>, <template> and elements with aria-hidden="true",
normalises whitespace and typographic quotes, splits into sentences, and prints the
similarity ratio plus sentences that are only in one of the two pages.
Exit code 1 if the ratio is below --min-ratio.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SKIP = {"script", "style", "nav", "noscript", "svg", "template", "button"}
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "dt", "dd", "figcaption",
         "blockquote", "pre", "div", "section", "article", "header", "footer", "tr", "br"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class TextExtractor(HTMLParser):
    def __init__(self, container: str) -> None:
        super().__init__(convert_charrefs=True)
        self.container = container
        self.depth_in_container = 0
        self.skip_depth = 0
        self.stack: list[str] = []
        self.parts: list[str] = []
        self.found = False

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            if tag == "br" and self.depth_in_container:
                self.parts.append("\n")
            return
        attrs_d = dict(attrs)
        self.stack.append(tag)
        if self.depth_in_container == 0 and tag == self.container and not self.found:
            self.depth_in_container = len(self.stack)
            self.found = True
            return
        if self.depth_in_container and not self.skip_depth:
            if tag in SKIP or attrs_d.get("aria-hidden") == "true" or "data-pagefind-ignore" in attrs_d:
                self.skip_depth = len(self.stack)
        if tag in BLOCK and self.depth_in_container:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        # pop to the matching tag (tolerate sloppy HTML)
        while self.stack:
            top = self.stack.pop()
            depth = len(self.stack) + 1
            if self.skip_depth and depth == self.skip_depth:
                self.skip_depth = 0
            if self.depth_in_container and depth == self.depth_in_container:
                self.depth_in_container = 0
            if top == tag:
                break
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.depth_in_container and not self.skip_depth:
            self.parts.append(data)


def extract(path: Path, selector: str) -> str:
    html = path.read_text(encoding="utf-8", errors="ignore")
    for container in ([selector] if selector != "auto" else ["main", "article", "body"]):
        parser = TextExtractor(container)
        parser.feed(html)
        if parser.found:
            return "".join(parser.parts)
    return ""


def normalise(text: str) -> list[str]:
    text = (text.replace("’", "'").replace("‘", "'").replace("“", '"')
                .replace("”", '"').replace(" ", " ").replace("–", "-").replace("—", "-"))
    chunks: list[str] = []
    for block in text.split("\n"):
        block = re.sub(r"\s+", " ", block).strip()
        if not block:
            continue
        chunks.extend(s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", block) if s.strip())
    return chunks


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--min-ratio", type=float, default=0.98)
    ap.add_argument("--selector", default="auto")
    args = ap.parse_args()

    old = normalise(extract(Path(args.old), args.selector))
    new = normalise(extract(Path(args.new), args.selector))
    if not old:
        print(f"No text extracted from {args.old}", file=sys.stderr)
        return 2

    ratio = difflib.SequenceMatcher(None, " ".join(old), " ".join(new), autojunk=False).ratio()
    only_old = [s for s in old if s not in set(new)]
    only_new = [s for s in new if s not in set(old)]

    print(f"similarity ratio: {ratio:.3f}  (sentences old {len(old)}, new {len(new)})")
    if only_old:
        print(f"\nOnly in OLD ({len(only_old)}):")
        for s in only_old:
            print(f"  - {s}")
    if only_new:
        print(f"\nOnly in NEW ({len(only_new)}):")
        for s in only_new:
            print(f"  + {s}")
    return 0 if ratio >= args.min_ratio else 1


if __name__ == "__main__":
    sys.exit(main())
