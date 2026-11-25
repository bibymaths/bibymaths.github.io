#!/usr/bin/env python3
"""Prove that every validation rule of the old Ruby scripts still fails the new build.

For each case, the tool makes a throw-away copy of the repository pieces the build needs
(data/, config/, site/ without node_modules; static/ and assets/ are symlinked), applies one
mutation, runs `astro sync` (schema rules) or `astro build` (cross-file rules) in the copy,
and expects a non-zero exit whose output contains the expected text.

A clean, unmutated copy must build successfully first; otherwise the tool stops, because the
failures would mean nothing.

Usage (from the repository root, after `npm ci` in site/):
  python3 migration/tools/validation_parity.py            # all cases
  python3 migration/tools/validation_parity.py --only private-with-repo bad-doi
  python3 migration/tools/validation_parity.py --list
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import yaml

REPO = Path(__file__).resolve().parents[2]


# ---------- helpers ----------

def load(root: Path, name: str):
    return yaml.safe_load((root / "data" / name).read_text(encoding="utf-8"))


def save(root: Path, name: str, value) -> None:
    (root / "data" / name).write_text(yaml.safe_dump(value, sort_keys=False, allow_unicode=True), encoding="utf-8")


def edit(name: str, fn: Callable) -> Callable[[Path], None]:
    def apply(root: Path) -> None:
        value = load(root, name)
        fn(value)
        save(root, name, value)
    return apply


def first(items, pred):
    for item in items:
        if pred(item):
            return item
    raise LookupError("no entry matches this case's precondition")


VALID_CONFERENCE = {
    "id": "parity-test-conference", "name": "Parity Test Conference", "start_date": "2026-01-10",
    "end_date": "2026-01-12", "city": "Berlin", "country": "Germany", "status": "Registered",
    "section": "upcoming", "notes": "validation parity fixture",
}


def conference(mutate: Callable[[dict], None]) -> Callable[[Path], None]:
    def apply(root: Path) -> None:
        data = load(root, "conferences.yaml") or {}
        event = dict(VALID_CONFERENCE)
        mutate(event)
        data["conferences"] = [*(data.get("conferences") or []), event]
        save(root, "conferences.yaml", data)
    return apply


def blog_front_matter(mutate: Callable[[dict], None]) -> Callable[[Path], None]:
    def apply(root: Path) -> None:
        posts = sorted((root / "site" / "src" / "content" / "blog").glob("*/index.md*"))
        if not posts:
            raise LookupError("no blog content imported yet (run P1.3 first)")
        text = posts[0].read_text(encoding="utf-8")
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
        front = yaml.safe_load(match.group(1)) or {}
        mutate(front)
        posts[0].write_text("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True) + "---\n" + text[match.end():], encoding="utf-8")
    return apply


@dataclass
class Case:
    id: str
    rule: str
    stage: str  # "sync" or "build"
    mutate: Callable[[Path], None]
    expect: str


def has_repo(p):
    return p.get("repo_visibility") == "public" and p.get("repo")


CASES: list[Case] = [
    # projects (Zod)
    Case("visibility-enum", "R1", "sync", edit("projects.yaml", lambda d: d[0].__setitem__("repo_visibility", "internal")), "repo_visibility"),
    Case("private-with-repo", "R2", "sync", edit("projects.yaml", lambda d: first(d, lambda p: p.get("repo_visibility") == "private").__setitem__("repo", "https://github.com/bibymaths/example")), "private"),
    Case("repo-http", "R3", "sync", edit("projects.yaml", lambda d: first(d, has_repo).__setitem__("repo", first(d, has_repo)["repo"].replace("https://", "http://"))), "https"),
    Case("bad-research-tag", "R4", "sync", edit("projects.yaml", lambda d: d[0].setdefault("research_tags", []).append("Astrology")), "research_tags"),
    Case("missing-summary", "R5", "sync", edit("projects.yaml", lambda d: d[0].pop("summary")), "summary"),
    Case("bad-theme", "N1", "sync", edit("projects.yaml", lambda d: d[0].__setitem__("theme", "Astronomy")), "theme"),
    Case("unknown-project-key", "N2", "sync", edit("projects.yaml", lambda d: d[0].__setitem__("reop", "typo")), "reop"),
    Case("bad-doi", "N3", "sync", edit("projects.yaml", lambda d: d[0].__setitem__("doi", "zenodo-12345")), "doi"),
    Case("duplicate-project-id", "R19", "sync", edit("projects.yaml", lambda d: d[1].__setitem__("id", d[0]["id"])), "duplicate id"),
    # conferences (Zod)
    Case("conference-missing-city", "R6", "sync", conference(lambda e: e.pop("city")), "city"),
    Case("conference-bad-section", "R7", "sync", conference(lambda e: e.__setitem__("section", "past")), "section"),
    Case("conference-bad-status", "R8", "sync", conference(lambda e: e.__setitem__("status", "Maybe")), "status"),
    Case("conference-end-before-start", "R9", "sync", conference(lambda e: e.__setitem__("end_date", "2026-01-01")), "end_date"),
    Case("conference-attended-status", "R10", "sync", conference(lambda e: e.update(section="attended", status="Registered")), "attended"),
    Case("conference-upcoming-attended", "R11", "sync", conference(lambda e: e.update(section="upcoming", status="Attended")), "attended"),
    Case("conference-http-url", "R12", "sync", conference(lambda e: e.__setitem__("conference_url", "http://example.org")), "https"),
    Case("conference-travel-field", "R13", "sync", conference(lambda e: e.__setitem__("hotel", "Hotel Example")), "hotel"),
    # research network (network.ts, evaluated during build)
    Case("network-duplicate-id", "R14", "build", edit("research_network.yaml", lambda d: d.setdefault("people", []).append({"id": d["center"]["id"], "name": "Duplicate"})), "duplicate"),
    Case("network-missing-center-image", "R15", "build", edit("research_network.yaml", lambda d: d["center"].__setitem__("image_asset", "does-not-exist.png")), "image_asset"),
    Case("network-missing-person-image", "R16", "build", edit("research_network.yaml", lambda d: d["people"][0].__setitem__("image", "/images/does-not-exist.png")), "image"),
    Case("network-unknown-target", "R17", "build", edit("research_network.yaml", lambda d: d["relationships"][0].__setitem__("target", "nobody")), "unknown"),
    Case("network-missing-label", "R18", "build", edit("research_network.yaml", lambda d: d["relationships"][0].__setitem__("label", "")), "label"),
    # cross-file integrity (integrity.ts, evaluated during build)
    Case("duplicate-slug", "R20", "build", edit("projects.yaml", lambda d: d[1].__setitem__("slug", d[0]["slug"])), "slug"),
    Case("duplicate-detail-url", "R21", "build", edit("projects.yaml", lambda d: first(d, lambda p: not p.get("detail_url")).__setitem__("detail_url", first(d, lambda p: p.get("detail_url"))["detail_url"])), "detail_url"),
    Case("missing-detail-page", "R22", "build", edit("projects.yaml", lambda d: first(d, lambda p: p.get("detail_url")).__setitem__("detail_url", "/research/does-not-exist/")), "detail page"),
    Case("duplicate-canonical", "R23", "build", edit("outputs.yaml", lambda d: d[1].__setitem__("canonical", d[0]["canonical"])), "canonical"),
    Case("output-unknown-project", "R24", "build", edit("outputs.yaml", lambda d: d[0].__setitem__("project", "no-such-project")), "no-such-project"),
    Case("conference-output-unknown-conference", "R25", "build", edit("conference_outputs.yaml", lambda d: d["outputs"][0].__setitem__("conference", "no-such-conference")), "no-such-conference"),
    Case("conference-output-unknown-project", "N4", "build", edit("conference_outputs.yaml", lambda d: first(d["outputs"], lambda o: o.get("project")).__setitem__("project", "no-such-project-x")), "no-such-project-x"),
    # R26 since cutover: a missing `file` fails only for an output without a slide deck, so the case uses a poster (D-67)
    Case("conference-output-missing-file", "R26", "build", edit("conference_outputs.yaml", lambda d: first(d["outputs"], lambda o: o.get("type") != "Presentation").__setitem__("file", "does-not-exist.pdf")), "does-not-exist.pdf"),
    Case("blog-unknown-related-project", "R27", "build", blog_front_matter(lambda f: f.__setitem__("related_projects", ["no-such-project"])), "no-such-project"),
]


# ---------- runner ----------

def make_workspace(tmp: Path) -> Path:
    root = tmp / "repo"
    root.mkdir()
    shutil.copytree(REPO / "data", root / "data")
    if (REPO / "config").exists():
        shutil.copytree(REPO / "config", root / "config")
    for name in ("static", "assets"):
        if (REPO / name).exists():
            (root / name).symlink_to(REPO / name, target_is_directory=True)
    site_src = REPO / "site"

    def ignore(directory: str, names: list[str]) -> set[str]:
        here = Path(directory)
        skipped = set()
        if here == site_src:
            skipped |= {"node_modules", "dist", ".astro"} & set(names)
        if here == site_src / "public":
            # large folders (gallery photos, decks, blog media, files; tracked since cutover step 2): linked below, not copied
            skipped |= {"files", "images", "presentations", "blog"} & set(names)
        return skipped

    shutil.copytree(site_src, root / "site", ignore=ignore)
    (root / "site" / "node_modules").symlink_to(REPO / "site" / "node_modules", target_is_directory=True)
    # the large public/ folders are linked, not copied: decks (/presentations/ requires a deck per talk, D-67), gallery
    # photos and other images, blog media and files (moved there from Hugo's static/ and assets/ at cutover step 2)
    for name in ("presentations", "images", "blog", "files"):
        if (site_src / "public" / name).is_dir():
            (root / "site" / "public" / name).symlink_to(site_src / "public" / name, target_is_directory=True)
    return root


def run_stage(root: Path, stage: str) -> tuple[int, str]:
    cmd = ["npx", "astro", "sync"] if stage == "sync" else ["npx", "astro", "build"]
    proc = subprocess.run(cmd, cwd=root / "site", capture_output=True, text=True, timeout=900)
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep temp workspaces for debugging")
    args = ap.parse_args()

    if args.list:
        for c in CASES:
            print(f"{c.id:40} {c.rule:4} {c.stage:5} expect: {c.expect}")
        return 0
    if not (REPO / "site" / "node_modules").is_dir():
        raise SystemExit("site/node_modules missing — run `npm ci` in site/ first")

    selected = [c for c in CASES if not args.only or c.id in args.only]
    unknown = set(args.only or []) - {c.id for c in CASES}
    if unknown:
        raise SystemExit(f"unknown case ids: {sorted(unknown)}")

    # 1. clean baseline must pass
    with tempfile.TemporaryDirectory(prefix="vp-clean-") as tmp:
        root = make_workspace(Path(tmp))
        code, out = run_stage(root, "build")
        if code != 0:
            print(out[-4000:])
            print("\nBASELINE FAILED: the unmutated site does not build, so the cases cannot be judged.")
            return 2
    print("baseline-clean                           PASS (unmutated copy builds)")

    results: list[tuple[Case, str, str]] = []
    for case in selected:
        tmp = tempfile.mkdtemp(prefix=f"vp-{case.id}-")
        try:
            root = make_workspace(Path(tmp))
            try:
                case.mutate(root)
            except LookupError as exc:
                results.append((case, "SKIP", str(exc)))
                print(f"{case.id:40} SKIP  ({exc})")
                continue
            code, out = run_stage(root, case.stage)
            if code == 0:
                verdict, note = "FAIL", "build succeeded but should have failed"
            elif case.expect.lower() in out.lower():
                verdict, note = "PASS", f"failed with '{case.expect}'"
            else:
                tail = " | ".join(line.strip() for line in out.strip().splitlines()[-6:])
                verdict, note = "FAIL", f"failed, but message lacks '{case.expect}': {tail[:300]}"
            results.append((case, verdict, note))
            print(f"{case.id:40} {verdict}  {note}")
        finally:
            if args.keep:
                print(f"  kept: {tmp}")
            else:
                shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for _, v, _ in results if v == "PASS")
    failed = [c.id for c, v, _ in results if v == "FAIL"]
    skipped = [c.id for c, v, _ in results if v == "SKIP"]
    print(f"\n{passed} PASS · {len(failed)} FAIL · {len(skipped)} SKIP (of {len(results)})")
    if failed:
        print("FAILED: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
