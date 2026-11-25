#!/usr/bin/env python3
"""Fail when the built site contains private-repository or development leakage.

Same patterns as the Hugo-era scripts/check_public_build.py, generalised:
- the build directory is an argument (default: <site root>/dist)
- protected names come from <repo root>/config/private-repositories.txt
- protected names are never printed; findings refer to "protected repo #n"
"""
from __future__ import annotations

import argparse
import json
import os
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
TEXT_SUFFIXES = {".html", ".xml", ".json", ".js", ".mjs", ".css", ".txt", ".svg", ".webmanifest", ".ics", ".bib"}  # .ics/.bib: D-76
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


# Strings a page must never contain (exact, case-sensitive, anywhere in the HTML). The strings themselves stay
# out of git (D-44): one per line in config/cv-forbidden.local.txt (gitignored) or in the environment variable
# CV_FORBIDDEN (CI: a repository secret). Without a list the check is skipped with a warning; the page must
# still exist. /portfolio/ (the CV): personal and application details kept off the CV page (P3.7b).
# the CV page and the machine-readable files that carry CV text (D-76)
FORBIDDEN_PAGES = ["portfolio/index.html", "api/cv.json", "llms-full.txt", "llms.txt"]
FORBIDDEN_FILE = "config/cv-forbidden.local.txt"


def forbidden_strings() -> list[str] | None:
    raw = os.environ.get("CV_FORBIDDEN")
    if raw is None and (REPO_ROOT / FORBIDDEN_FILE).is_file():
        raw = (REPO_ROOT / FORBIDDEN_FILE).read_text(encoding="utf-8")
    if raw is None:
        return None
    return [line.strip() for line in raw.splitlines() if line.strip() and not line.startswith("#")]


def check_forbidden(site_dir: Path, words: list[str] | None) -> list[str]:
    errors = []
    for rel in FORBIDDEN_PAGES:
        page = site_dir / rel
        if not page.is_file():
            errors.append(f"{rel}: page missing (expected for the forbidden-string check)")
            continue
        if words:
            text = page.read_text(encoding="utf-8", errors="ignore")
            errors += [f"{rel}: contains forbidden string #{i} of {FORBIDDEN_FILE} / CV_FORBIDDEN "
                       "(remove it from data/cv.yaml or the page)"
                       for i, w in enumerate(words, start=1) if w in text]
    return errors


def squash(text: str) -> str:
    """lower-case, without "-", "_" and white space, so separator variants of a name match too (D-46)"""
    return re.sub(r"[-_\s]", "", text.lower())


def private_project_identifiers() -> list[list[str]]:
    """Per private project (data/projects.yaml): its DOI and its Zenodo records' DOIs, concept DOIs and record
    URLs/ids (data/metrics.json). None of these may appear in the build (D-58): Zenodo record titles name the
    repository."""
    try:
        import yaml
    except ImportError:
        return []
    projects = yaml.safe_load((REPO_ROOT / "data" / "projects.yaml").read_text(encoding="utf-8")) or []
    metrics_file = REPO_ROOT / "data" / "metrics.json"
    metrics = json.loads(metrics_file.read_text(encoding="utf-8")).get("projects", {}) if metrics_file.exists() else {}
    out = []
    for p in projects:
        if p.get("repo_visibility") != "private":
            continue
        ids = {str(p["doi"]).lower()} if p.get("doi") else set()
        for r in ((metrics.get(p.get("id")) or {}).get("zenodo") or {}).get("records") or []:
            for k in ("doi", "concept_doi", "url"):
                if r.get(k):
                    ids.add(str(r[k]).lower())
            if r.get("record_id"):
                ids.add(f"zenodo.org/records/{r['record_id']}")
        if ids:
            out.append(sorted(ids))
    return out


def protected_name_hits(text: str, names: list[str]) -> list[int]:
    """1-based numbers of protected names found anywhere in the text: bare, in URLs, ids, titles; case, "-", "_"
    and spaces ignored."""
    low = squash(text)
    return [i for i, n in enumerate(names, start=1) if squash(n) in low]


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
    private_ids = private_project_identifiers()
    errors: set[str] = set()
    scanned = 0
    for path in site_dir.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if "pagefind" in path.relative_to(site_dir).parts:
            continue  # search index fragments are compressed; their source HTML is scanned
        scanned += 1
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(site_dir)
        for label, pattern in patterns.items():
            # D-63: reveal.js (vendored by Quarto into presentations/_libs/) compares the page origin with the
            # string 'file://' in its speaker-notes plugin; only that generic pattern is skipped there
            if label == "file URL" and rel.parts[:2] == ("presentations", "_libs"):
                continue
            if pattern.search(text):
                errors.add(f"{rel}: {label}")
        # D-42: a protected name must not appear at all (bare, in docs URLs, ids or anchors)
        low = text.lower()
        for n, ids in enumerate(private_ids, start=1):
            if any(i in low for i in ids):
                errors.add(f"{path.relative_to(site_dir)}: private project #{n}: its DOI or Zenodo link appears (D-58)")
        for n in protected_name_hits(text, private_names):
            errors.add(f"{path.relative_to(site_dir)}: protected repo #{n}: name appears in the page")
    words = forbidden_strings()
    if words is None:
        print(f"warning: no {FORBIDDEN_FILE} and no CV_FORBIDDEN; the CV forbidden-string check is skipped", file=sys.stderr)
    errors.update(check_forbidden(site_dir, words))
    if errors:
        print("Public-build privacy validation failed:", file=sys.stderr)
        print("\n".join(sorted(errors)), file=sys.stderr)
        return 1
    forbidden_note = (f"{len(words)} forbidden strings absent from {', '.join(FORBIDDEN_PAGES)}" if words
                      else "forbidden-string check skipped (no list)")
    print(f"Privacy scan: {scanned} files, no leakage patterns found ({len(private_names)} protected repositories); "
          f"no protected names; {forbidden_note}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
