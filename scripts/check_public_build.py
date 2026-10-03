#!/usr/bin/env python3
"""Fail when generated public artifacts contain private-repository or development leakage."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
PRIVATE_NAMES = [line.strip() for line in (ROOT / "config/private-repositories.txt").read_text().splitlines() if line.strip() and not line.startswith("#")]
TEXT_SUFFIXES = {".html", ".xml", ".json", ".js", ".css", ".txt", ".svg"}
patterns = {
    "localhost URL": re.compile(
        r"https?://(?:localhost|127\.0\.0\.1)(?::\d+)?", re.I
    ),
    "file URL": re.compile(r"file://", re.I),
    "filesystem path": re.compile(
        r"(?:/workspace/|/home/[^/]+/|[A-Z]:\\\\Users\\\\)"
    ),
    "authenticated Git URL": re.compile(
        r"(?:git@github\.com:|https://[^/\s]+@github\.com/)", re.I
    ),
    "credential-like token": re.compile(
        r"(?:github_pat_|ghp_)[A-Za-z0-9_]{16,}"
    ),
}
for name in PRIVATE_NAMES:
    escaped = re.escape(name)

    patterns[f"private repository GitHub link ({name})"] = re.compile(
        rf"https?://(?:www\.)?github\.com/bibymaths/{escaped}(?:[/?#\"'<]|$)",
        re.I,
    )

    patterns[f"private repository API link ({name})"] = re.compile(
        rf"https?://api\.github\.com/repos/bibymaths/{escaped}(?:[/?#\"'<]|$)",
        re.I,
    )

    patterns[f"private repository raw link ({name})"] = re.compile(
        rf"https?://raw\.githubusercontent\.com/bibymaths/{escaped}(?:[/?#\"'<]|$)",
        re.I,
    )
if not PUBLIC.is_dir():
    raise SystemExit("public build directory does not exist")
errors: list[str] = []
for path in PUBLIC.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    for label, pattern in patterns.items():
        if pattern.search(text):
            errors.append(f"{path.relative_to(PUBLIC)}: {label}")
if errors:
    print("Public-build privacy validation failed:", file=sys.stderr)
    print("\n".join(sorted(set(errors))), file=sys.stderr)
    raise SystemExit(1)
print(f"Scanned public build: no leakage patterns found ({len(PRIVATE_NAMES)} protected repositories).")
