#!/usr/bin/env python3
"""Snapshot of the public container images on GitHub's package registry (GHCR) for /software/index/ (D-66).

Lists the public container packages of the account through the GitHub REST API and keeps only those linked to a
public repository that is the `repo` of a project in data/projects.yaml with `repo_visibility: public`, where
neither the repository name nor the image name is in config/private-repositories.txt. Writes site/src/data/ghcr-snapshot.json:
  {generated_at, packages: [{project, name, image, url}]}
No numbers: GitHub's API gives no download count for container packages (only the package web page shows one).

Token lookup as in fetch_github_snapshot.py ($GITHUB_TOKEN, $GH_TOKEN, then `gh auth token`); it needs the
read:packages scope and is never written.

  python3 scripts/fetch_ghcr_snapshot.py
"""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import yaml

SITE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE_ROOT / "scripts"))
from fetch_github_snapshot import REPO_ROOT, token  # noqa: E402

ACCOUNT = "bibymaths"
OUT = SITE_ROOT / "src" / "data" / "ghcr-snapshot.json"


def get(tok: str, url: str) -> tuple[list | dict, str | None]:
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "bibymaths-site-snapshot"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        nxt = None
        for part in (resp.headers.get("Link") or "").split(","):
            if 'rel="next"' in part:
                nxt = part[part.index("<") + 1:part.index(">")]
        return json.load(resp), nxt


def main() -> int:
    tok = token()
    projects = yaml.safe_load((REPO_ROOT / "data" / "projects.yaml").read_text(encoding="utf-8"))
    protected = set()
    pf = REPO_ROOT / "config" / "private-repositories.txt"
    if pf.exists():
        protected = {ln.strip().lower() for ln in pf.read_text().splitlines() if ln.strip() and not ln.startswith("#")}
    by_repo = {
        p["repo"].rstrip("/").lower(): p["id"]
        for p in projects
        if p.get("repo_visibility") == "public" and p.get("repo")
        and p["repo"].rstrip("/").rsplit("/", 1)[-1].lower() not in protected
    }

    url = f"https://api.github.com/users/{ACCOUNT}/packages?" + urllib.parse.urlencode(
        {"package_type": "container", "visibility": "public", "per_page": 100})
    packages, skipped = [], 0
    while url:
        page, url = get(tok, url)
        for item in page:
            repo = item.get("repository") or {}
            if item.get("visibility") != "public" or repo.get("private") is not False:
                skipped += 1
                continue
            project = by_repo.get((repo.get("html_url") or "").rstrip("/").lower())
            # the image's own name must not be a protected name either, even when its repository is public
            if not project or item["name"].lower() in protected:
                skipped += 1
                continue
            name = item["name"]
            packages.append({
                "project": project,
                "name": name,
                "image": f"ghcr.io/{ACCOUNT}/{name}",
                "url": f"https://github.com/users/{ACCOUNT}/packages/container/package/{urllib.parse.quote(name, safe='')}",
            })
    packages.sort(key=lambda p: (p["project"], p["name"]))
    data = {"generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "packages": packages}
    OUT.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"ghcr snapshot: {len(packages)} public container packages for public projects; {skipped} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
