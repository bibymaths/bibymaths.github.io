#!/usr/bin/env python3
"""Fetch public GitHub metadata for curated projects into src/data/github-snapshot.json.

Only projects in data/projects.yaml with `repo_visibility: public` and a `repo` URL are
queried. The script aborts WITHOUT writing if a curated repository is reported as private,
or matches a name in config/private-repositories.txt.

Token lookup: $GITHUB_TOKEN, then $GH_TOKEN, then `gh auth token`. The token is never written.

Usage (from site/, or from the repo root after cutover):
  python3 scripts/fetch_github_snapshot.py               # write snapshot, print candidates
  python3 scripts/fetch_github_snapshot.py --dry-run     # print, do not write
  python3 scripts/fetch_github_snapshot.py --allow-missing  # record unresolved repos under "errors"
  python3 scripts/fetch_github_snapshot.py --print-query    # show the GraphQL query and exit (no token needed)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

API = "https://api.github.com/graphql"
REST = "https://api.github.com"
CODE_FREQ_TRIES = 8  # GitHub answers 202 while it computes repository statistics
OWNER = "bibymaths"
BATCH = 20
WINDOW_DAYS = 365
REPO_RE = re.compile(r"^https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+?)(?:\.git)?/?$")

SITE_ROOT = Path(__file__).resolve().parents[1]


def find_repo_root() -> Path:
    for candidate in (SITE_ROOT, *SITE_ROOT.parents):
        if (candidate / "data" / "projects.yaml").exists():
            return candidate
    raise SystemExit("data/projects.yaml not found above " + str(SITE_ROOT))


REPO_ROOT = find_repo_root()
OUT = SITE_ROOT / "src" / "data" / "github-snapshot.json"

FRAGMENT = """
fragment R on Repository {
  nameWithOwner url isPrivate isArchived isFork createdAt pushedAt stargazerCount forkCount
  primaryLanguage { name }
  latestRelease { tagName publishedAt }
  defaultBranchRef {
    target {
      ... on Commit {
        total: history { totalCount }
        recent: history(since: $since) { totalCount }
      }
    }
  }
}
"""

CANDIDATES_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      pageInfo { hasNextPage endCursor }
      nodes { name url isArchived }
    }
  }
}
"""


def token() -> str:
    for var in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(var):
            return os.environ[var]
    try:
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True)
        if out.stdout.strip():
            return out.stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass
    raise SystemExit("No GitHub token: set GITHUB_TOKEN or run `gh auth login`.")


def graphql(tok: str, query: str, variables: dict) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"bearer {tok}",
        "Content-Type": "application/json",
        "User-Agent": "bibymaths-site-snapshot",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.load(resp)
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"GitHub API HTTP {exc.code}: {exc.read().decode(errors='ignore')[:500]}")
    if payload.get("errors") and not payload.get("data"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload


def code_frequency(tok: str, owner: str, name: str) -> list[list] | None:
    """Monthly lines added/deleted on the default branch, from GET /repos/{o}/{n}/stats/code_frequency
    (weekly [unix_week_start, additions, -deletions]). Returns [["YYYY-MM", added, deleted], ...] for months
    with any change, sorted; None when GitHub has no statistics (202 after all retries, 204 empty or a
    repository with 10,000+ commits, which GitHub does not compute). Never guessed or filled in."""
    req = urllib.request.Request(f"{REST}/repos/{owner}/{name}/stats/code_frequency", headers={
        "Authorization": f"bearer {tok}", "Accept": "application/vnd.github+json",
        "User-Agent": "bibymaths-site-snapshot"})
    for attempt in range(CODE_FREQ_TRIES):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                status, raw = resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 422:  # too many commits for GitHub to compute
                return None
            raise SystemExit(f"GitHub API HTTP {exc.code} for {owner}/{name} code_frequency")
        if status == 202 or not raw.strip():
            if status == 204:
                return None
            time.sleep(3 + 2 * attempt)
            continue
        weeks = json.loads(raw)
        if not isinstance(weeks, list):
            return None
        months: dict[str, list[int]] = {}
        for ts, added, deleted in weeks:
            key = dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m")
            m = months.setdefault(key, [0, 0])
            m[0] += int(added)
            m[1] += -int(deleted)
        return [[k, a, d] for k, (a, d) in sorted(months.items()) if a or d]
    return None


def languages(tok: str, owner: str, name: str) -> dict[str, int] | None:
    """Bytes of code per language as GitHub's language statistics report them (GET /repos/{o}/{n}/languages;
    linguist leaves out vendored, generated and data files). None when GitHub returns nothing."""
    req = urllib.request.Request(f"{REST}/repos/{owner}/{name}/languages", headers={
        "Authorization": f"bearer {tok}", "Accept": "application/vnd.github+json",
        "User-Agent": "bibymaths-site-snapshot"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"GitHub API HTTP {exc.code} for {owner}/{name} languages")
    if not isinstance(data, dict) or not data:
        return None
    return {k: int(v) for k, v in sorted(data.items())}


def curated_repos() -> tuple[dict[str, tuple[str, str]], set[str]]:
    projects = yaml.safe_load((REPO_ROOT / "data" / "projects.yaml").read_text(encoding="utf-8"))
    repos: dict[str, tuple[str, str]] = {}
    for p in projects:
        if p.get("repo_visibility") != "public" or not p.get("repo"):
            continue
        match = REPO_RE.match(str(p["repo"]))
        if not match:
            raise SystemExit(f"projects.yaml: {p.get('id')}: repo is not a github.com/<owner>/<name> URL: {p['repo']}")
        repos[p["id"]] = (match.group(1), match.group(2))
    protected_file = REPO_ROOT / "config" / "private-repositories.txt"
    protected = set()
    if protected_file.exists():
        protected = {line.strip().lower() for line in protected_file.read_text().splitlines()
                     if line.strip() and not line.startswith("#")}
    return repos, protected


def build_query(batch: list[tuple[str, tuple[str, str]]]) -> str:
    parts = [f"  r{i}: repository(owner: {json.dumps(o)}, name: {json.dumps(n)}) {{ ...R }}"
             for i, (_, (o, n)) in enumerate(batch)]
    return "query($since: GitTimestamp!) {\n" + "\n".join(parts) + "\n}\n" + FRAGMENT


def normalise(node: dict) -> dict:
    target = ((node.get("defaultBranchRef") or {}).get("target") or {})
    release = node.get("latestRelease")
    return {
        "name_with_owner": node["nameWithOwner"],
        "url": node["url"],
        "created_at": node["createdAt"],
        "pushed_at": node.get("pushedAt"),
        "stars": node["stargazerCount"],
        "forks": node["forkCount"],
        "archived": node["isArchived"],
        "language": (node.get("primaryLanguage") or {}).get("name"),
        "latest_release": {"tag": release["tagName"], "published_at": release.get("publishedAt")} if release else None,
        "commits_total": (target.get("total") or {}).get("totalCount"),
        "commits_recent": (target.get("recent") or {}).get("totalCount"),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--print-query", action="store_true")
    args = ap.parse_args()

    repos, protected = curated_repos()
    for pid, (_, name) in repos.items():
        if name.lower() in protected:
            raise SystemExit(f"ABORT: curated public project '{pid}' points to a protected repository. Fix data/projects.yaml.")

    items = sorted(repos.items())
    batches = [items[i:i + BATCH] for i in range(0, len(items), BATCH)]
    if args.print_query:
        print(build_query(batches[0]) if batches else "(no curated public repos)")
        return 0

    tok = token()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    since = (now - dt.timedelta(days=WINDOW_DAYS)).isoformat().replace("+00:00", "Z")

    result: dict[str, dict] = {}
    errors: dict[str, str] = {}
    for batch in batches:
        payload = graphql(tok, build_query(batch), {"since": since})
        data = payload.get("data") or {}
        for i, (pid, (owner, name)) in enumerate(batch):
            node = data.get(f"r{i}")
            if node is None:
                errors[pid] = f"{owner}/{name} could not be resolved (renamed, deleted or not public)"
                continue
            if node.get("isPrivate"):
                raise SystemExit(f"ABORT: GitHub reports {owner}/{name} ('{pid}') as PRIVATE. Nothing written.")
            result[pid] = normalise(node)
            result[pid]["code_frequency"] = code_frequency(tok, owner, name)
            result[pid]["languages"] = languages(tok, owner, name)

    if errors and not args.allow_missing:
        for pid, msg in errors.items():
            print(f"ERROR {pid}: {msg}", file=sys.stderr)
        raise SystemExit("Unresolved curated repositories; fix data/projects.yaml or rerun with --allow-missing. Nothing written.")

    # candidates: public repos of OWNER not curated
    curated_names = {f"{o}/{n}".lower() for o, n in repos.values()}
    candidates: list[str] = []
    cursor = None
    while True:
        payload = graphql(tok, CANDIDATES_QUERY, {"login": OWNER, "cursor": cursor})
        conn = payload["data"]["user"]["repositories"]
        for node in conn["nodes"]:
            if f"{OWNER}/{node['name']}".lower() not in curated_names:
                candidates.append(f"{node['url']}{'  (archived)' if node['isArchived'] else ''}")
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    snapshot = {
        "schema_version": 1,
        "generated_at": now.isoformat().replace("+00:00", "Z"),
        "source": "GitHub GraphQL API",
        "commits_window_days": WINDOW_DAYS,
        "repos": result,
        "errors": errors,
    }

    previous = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    def strip(s):
        return {k: v for k, v in (s or {}).items() if k != "generated_at"}

    # report changes
    for pid in sorted(result):
        old = ((previous or {}).get("repos") or {}).get(pid)
        new = result[pid]
        if old is None:
            print(f"NEW   {pid}: ★{new['stars']} commits {new['commits_total']}")
        else:
            diffs = [f"{k} {old.get(k)}→{new[k]}" for k in ("stars", "commits_total", "commits_recent", "pushed_at", "archived") if old.get(k) != new[k]]
            if diffs:
                print(f"CHG   {pid}: " + ", ".join(diffs))
    print(f"\n{len(result)} repos fetched, {len(errors)} errors.")
    if candidates:
        print(f"\nCandidates (public, not in data/projects.yaml) — add with /add-project only if you want them on the site:")
        for c in candidates:
            print(f"  {c}")

    if args.dry_run:
        print("\n--dry-run: nothing written.")
        return 0
    if previous is not None and strip(previous) == strip(snapshot):
        print(f"\nNo data changes; {OUT.relative_to(REPO_ROOT)} left untouched.")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
