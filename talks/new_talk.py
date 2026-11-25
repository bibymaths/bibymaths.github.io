#!/usr/bin/env python3
"""Start a new talk from the template: talks/<slug>/index.qmd (P5.2, D-63; see talks/README.md).

  python3 talks/new_talk.py my-talk "My talk title"
"""
import re
import shutil
import sys
from pathlib import Path

TALKS = Path(__file__).resolve().parent


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    slug, title = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise SystemExit(f"slug {slug!r}: use lower-case letters, digits and single hyphens (it becomes /presentations/{slug}/)")
    target = TALKS / slug
    if target.exists():
        raise SystemExit(f"{target} exists already")
    shutil.copytree(TALKS / "_template", target)
    qmd = target / "index.qmd"
    text = qmd.read_text(encoding="utf-8").replace('title: "TITLE"', f'title: "{title}"', 1)
    text = re.sub(r"^# Template for a new talk.*\n", "", text, count=1, flags=re.M)
    qmd.write_text(text, encoding="utf-8")
    print(f"created {qmd.relative_to(TALKS.parent)}; next steps: talks/README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
