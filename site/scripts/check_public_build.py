#!/usr/bin/env python3
"""Fail when the built site contains private-repository or development leakage.

Same patterns as the Hugo-era scripts/check_public_build.py, generalised:
- the build directory is an argument (default: <site root>/dist)
- protected names come from <repo root>/config/private-repositories.txt
- protected names are never printed; findings refer to "protected repo #n"
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parents[1]


def find_repo_root() -> Path:
    for candidate in (SITE_ROOT, *SITE_ROOT.parents):
        if (candidate / "data" / "projects.yaml").exists():
            return candidate
    raise SystemExit("data/projects.yaml not found above " + str(SITE_ROOT))


REPO_ROOT = find_repo_root()
TEXT_SUFFIXES = {".html", ".xml", ".json", ".js", ".mjs", ".css", ".txt", ".svg", ".webmanifest"}
OWNER = "bibymaths"


def build_patterns(private_names: list[str]) -> dict[str, re.Pattern]:
    patterns: dict[str, re.Pattern] = {
        "localhost URL": re.compile(r"https?://(?:localhost|127\.0\.0\.1)(?::\d+)?", re.I),
        "file URL": re.compile(r"file://", re.I),
        "filesystem path": re.compile(r"(?:/workspace/|/home/[^/\s]+/|/Users/[^/\s]+/|[A-Z]:\\\\Users\\\\)"),
        "authenticated Git URL": re.compile(r"(?:git@github\.com:|https://[^/\s]+@github\.com/)", re.I),
        "credential-like token": re.compile(r"(?:github_pat_|ghp_|gho_|ghs_)[A-Za-z0-9_]{16,}"),
    }
    for index, name in enumerate(private_names, start=1):
        escaped = re.escape(name)
        tail = r"(?:[/?#\"'<\s]|$)"
        label = f"protected repo #{index}"
        patterns[f"{label}: GitHub link"] = re.compile(rf"https?://(?:www\.)?github\.com/{OWNER}/{escaped}{tail}", re.I)
        patterns[f"{label}: API link"] = re.compile(rf"https?://api\.github\.com/repos/{OWNER}/{escaped}{tail}", re.I)
        patterns[f"{label}: raw link"] = re.compile(rf"https?://raw\.githubusercontent\.com/{OWNER}/{escaped}{tail}", re.I)
    return patterns


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site-dir", default=str(SITE_ROOT / "dist"))
    args = ap.parse_args()

    site_dir = Path(args.site_dir).resolve()
    if not site_dir.is_dir():
        raise SystemExit(f"build directory does not exist: {site_dir}")
    names_file = REPO_ROOT / "config" / "private-repositories.txt"
    private_names = []
    if names_file.exists():
        private_names = [line.strip() for line in names_file.read_text().splitlines()
                         if line.strip() and not line.startswith("#")]
    else:
        print(f"warning: {names_file.relative_to(REPO_ROOT)} not found; only generic patterns are checked", file=sys.stderr)

    patterns = build_patterns(private_names)
    errors: set[str] = set()
    scanned = 0
    for path in site_dir.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if "pagefind" in path.relative_to(site_dir).parts:
            continue  # search index fragments are compressed; their source HTML is scanned
        scanned += 1
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in patterns.items():
            if pattern.search(text):
                errors.add(f"{path.relative_to(site_dir)}: {label}")
    if errors:
        print("Public-build privacy validation failed:", file=sys.stderr)
        print("\n".join(sorted(errors)), file=sys.stderr)
        return 1
    print(f"Privacy scan: {scanned} files, no leakage patterns found ({len(private_names)} protected repositories).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
