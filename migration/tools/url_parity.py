#!/usr/bin/env python3
"""URL inventory and parity check between the Hugo baseline and the Astro build.

  inventory <site_dir> <out.txt>
      Walk a built site and write one URL path per line (sorted).
  compare <baseline.txt> <site_dir> [--redirects redirects.json] [--report path.md]
      Report baseline URLs missing from the new build. Exit 1 if any are missing,
      or if a redirect points to a path that does not exist in the build.

URLs the user approved dropping are listed in migration/urls/approved-drops.txt, one per line:
"<path>  <decision id> …" (the decision, e.g. D-21, must exist in docs/DECISIONS.md).
They are reported as "dropped (approved)", not as missing.

New URLs that did not exist in Hugo but must exist from now on are listed in
migration/urls/added.txt ("<path>  <decision id> …", same format). A listed URL that is not built
counts as missing. migration/urls/hugo.txt stays an exact inventory of the Hugo baseline.
"""
from __future__ import annotations

import argparse
import re
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT = REPO_ROOT / "migration" / "reports" / "url-parity.md"
APPROVED_DROPS = REPO_ROOT / "migration" / "urls" / "approved-drops.txt"
ADDED_URLS = REPO_ROOT / "migration" / "urls" / "added.txt"
DECISIONS = REPO_ROOT / "docs" / "DECISIONS.md"  # moved from docs/migration/ at cutover step 6

# Files that every static build produces in different forms; not meaningful for parity.
IGNORE_PREFIXES = ("/pagefind/", "/_astro/", "/.well-known/")
IGNORE_EXACT = {"/.nojekyll"}


def inventory(site_dir: Path) -> list[str]:
    if not site_dir.is_dir():
        raise SystemExit(f"site directory does not exist: {site_dir}")
    urls: set[str] = set()
    for path in site_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = "/" + path.relative_to(site_dir).as_posix()
        if rel.startswith(IGNORE_PREFIXES) or rel in IGNORE_EXACT:
            continue
        if rel.endswith("/index.html"):
            rel = rel[: -len("index.html")]
        urls.add(rel)
    return sorted(urls)


def classify(url: str) -> str:
    if url.endswith("/"):
        return "page"
    if url.endswith(".xml"):
        return "feed/sitemap"
    if url.endswith(".html"):
        return "html-file"
    return "file"


def cmd_inventory(args: argparse.Namespace) -> int:
    urls = inventory(Path(args.site_dir))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(urls) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for url in urls:
        counts[classify(url)] = counts.get(classify(url), 0) + 1
    print(f"Wrote {len(urls)} URLs to {out}")
    for kind, n in sorted(counts.items()):
        print(f"  {kind}: {n}")
    return 0


def load_approved_drops(file: Path = APPROVED_DROPS) -> dict[str, str]:
    """path -> decision text from an approved-drops/added list. Each line must cite an existing decision id."""
    if not file.exists():
        return {}
    decisions = DECISIONS.read_text(encoding="utf-8") if DECISIONS.exists() else ""
    drops: dict[str, str] = {}
    for n, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        line = line.split("#", 1)[0].strip() if line.lstrip().startswith("#") else line.strip()
        if not line:
            continue
        # "<path>  <decision id> <note>": two or more spaces end the path, which may contain single spaces
        # (Hugo's talk PDFs, D-67); lines with one space still work
        parts = re.split(r"\s{2,}", line, maxsplit=1)
        path, note = (parts[0], parts[1]) if len(parts) == 2 else (line.partition(" ")[0], line.partition(" ")[2])
        ids = [t for t in note.split() if t.startswith("D-")]
        if not ids or not all(f"## {i} " in decisions for i in ids):
            raise SystemExit(f"{file.name}:{n}: {path} must cite a decision id that exists in DECISIONS.md")
        drops[normalise(path)] = note.strip()
    return drops


def normalise(path: str) -> str:
    path = path.split("#", 1)[0]
    if not path.startswith("/"):
        path = "/" + path
    return path


def cmd_compare(args: argparse.Namespace) -> int:
    baseline = [line.strip() for line in Path(args.baseline).read_text(encoding="utf-8").splitlines() if line.strip()]
    built = set(inventory(Path(args.site_dir)))
    redirects: dict[str, str] = {}
    if args.redirects and Path(args.redirects).exists():
        redirects = {normalise(k): normalise(v) for k, v in json.loads(Path(args.redirects).read_text(encoding="utf-8")).items()}

    drops = load_approved_drops()
    present, redirected, missing, dropped = [], [], [], []
    for url in baseline:
        if url in built and url not in redirects:
            present.append(url)
        elif url in redirects:
            redirected.append(url)
        elif url in drops:
            dropped.append(url)
        else:
            missing.append(url)

    added = load_approved_drops(ADDED_URLS)
    for url in added:
        if url not in built and url not in redirects:
            missing.append(url)
    broken_redirects = [f"{src} -> {dst}" for src, dst in sorted(redirects.items()) if dst not in built and not dst.startswith("http")]
    new_urls = sorted(built - set(baseline) - set(redirects) - set(added))

    lines = [
        "# URL parity report",
        "",
        f"Baseline: `{args.baseline}` ({len(baseline)} URLs) · Build: `{args.site_dir}` ({len(built)} URLs)",
        "",
        f"- present: {len(present)}",
        f"- redirected: {len(redirected)}",
        f"- dropped (approved): {len(dropped)}",
        f"- **missing: {len(missing)}**",
        f"- broken redirect targets: {len(broken_redirects)}",
        f"- new URLs (not in baseline): {len(new_urls)}",
        "",
    ]
    def section(title: str, items: list[str]) -> None:
        lines.append(f"## {title} ({len(items)})")
        lines.append("")
        lines.extend(f"- `{item}` ({classify(item)})" if not "->" in item else f"- `{item}`" for item in items)
        lines.append("")
    section("Missing", missing)
    section("Broken redirect targets", broken_redirects)
    section("Redirected", [f"{u} -> {redirects[u]}" for u in redirected])
    section("Dropped (approved)", [f"{u} -> {drops[u]}" for u in dropped])
    section("Added (required new URLs)", [f"{u} -> {added[u]}" for u in sorted(added)])
    section("New URLs", new_urls)

    report = Path(args.report)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines), encoding="utf-8")

    print(f"present {len(present)} · redirected {len(redirected)} · dropped (approved) {len(dropped)} · missing {len(missing)} · "
          f"broken redirects {len(broken_redirects)} · new {len(new_urls)}")
    print(f"Report: {report}")
    for url in missing[:25]:
        print(f"  MISSING {url}")
    if len(missing) > 25:
        print(f"  … and {len(missing) - 25} more (see report)")
    for item in broken_redirects:
        print(f"  BROKEN REDIRECT {item}")
    return 1 if (missing or broken_redirects) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    inv = sub.add_parser("inventory")
    inv.add_argument("site_dir")
    inv.add_argument("out")
    inv.set_defaults(func=cmd_inventory)
    cmp_ = sub.add_parser("compare")
    cmp_.add_argument("baseline")
    cmp_.add_argument("site_dir")
    cmp_.add_argument("--redirects")
    cmp_.add_argument("--report", default=str(DEFAULT_REPORT))
    cmp_.set_defaults(func=cmd_compare)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
