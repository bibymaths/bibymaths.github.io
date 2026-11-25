#!/usr/bin/env python3
"""Raw import of Hugo Markdown content into Astro content collections (Phase 1, P1.3).

- Bodies are copied byte-for-byte (shortcodes stay as literal text until Phase 3).
- Front matter is mapped per docs/migration/CONTENT-MODEL.md and the content-porting skill.
- Unknown keys are preserved under `hugo_extra` (nothing is silently lost).
- Page-bundle resources (non-Markdown files next to index.md) are copied alongside.
- Writes migration/reports/import.md.

Usage (from the repository root):
  python3 migration/tools/import_hugo_content.py --dry-run
  python3 migration/tools/import_hugo_content.py            # refuses to overwrite existing files
  python3 migration/tools/import_hugo_content.py --force    # overwrite
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
CONTENT = REPO / "content"
DEST = REPO / "site" / "src" / "content"
REPORT = REPO / "migration" / "reports" / "import.md"

COMMON_KEEP = {
    "title", "description", "date", "draft", "tags", "categories", "id", "project_id", "output_id",
    "schema_type", "related_projects", "related_publications", "related_conferences", "related_talks",
    "conference", "featured",
}
RENAME = {"lastmod": "updated"}
DROP = {"layout", "outputs", "showToc", "hideSummary", "ShowReadingTime", "UseHugoToc", "weight"}
SHORTCODE_RE = re.compile(r"\{\{[<%]\s*([a-zA-Z0-9_-]+)")
ASSET_REF_RE = re.compile(r"""(?:src|url)\s*=\s*["']([^"']+)["']""")


@dataclass
class Item:
    source: Path
    collection: str
    dest: Path
    path: str | None
    front: dict
    body: str
    dropped: list[str] = field(default_factory=list)
    extra: dict = field(default_factory=dict)
    shortcodes: list[str] = field(default_factory=list)
    asset_refs: list[tuple[str, str]] = field(default_factory=list)
    resources: list[Path] = field(default_factory=list)


def split_front_matter(text: str, source: Path) -> tuple[dict, str]:
    if text.startswith("+++"):
        raise SystemExit(f"{source}: TOML front matter is not supported by this importer; convert it by hand.")
    if not text.startswith("---"):
        return {}, text
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not match:
        raise SystemExit(f"{source}: unterminated YAML front matter")
    front = yaml.safe_load(match.group(1)) or {}
    return front, text[match.end():]


def hugo_path(rel: Path, front: dict) -> str:
    """Compute the URL Hugo would give this file (pretty URLs, no permalinks config)."""
    if front.get("url"):
        url = str(front["url"])
        return url if url.endswith("/") else url + "/"
    parts = list(rel.parts)
    name = parts[-1]
    if name in ("_index.md", "index.md"):
        parts = parts[:-1]
    else:
        parts[-1] = Path(name).stem
    return "/" + "/".join(parts) + ("/" if parts else "")


def plan(rel: Path, front: dict) -> tuple[str, Path, str | None]:
    """Return (collection, destination relative to DEST, explicit path or None)."""
    parts = rel.parts
    url = hugo_path(rel, front)
    top = parts[0] if len(parts) > 1 else None
    if top in ("research", "publications", "blog") and len(parts) == 3 and parts[2] == "index.md":
        return top, Path(top) / parts[1] / "index.md", None if top != "blog" else url
    if top == "posts" and len(parts) == 3 and parts[2] == "index.md":
        return "blog", Path("blog") / parts[1] / "index.md", url
    if rel.name == "_index.md":
        name = "home" if len(parts) == 1 else "-".join(parts[:-1])
        return "pages", Path("pages") / "sections" / f"{name}.md", url
    slug = url.strip("/").replace("/", "-") or "home"
    return "pages", Path("pages") / slug / "index.md", url


def map_front(item_front: dict, collection: str, path: str | None) -> tuple[dict, list[str], dict]:
    out: dict = {}
    dropped: list[str] = []
    extra: dict = {}
    for key, value in item_front.items():
        if key in COMMON_KEEP:
            out[key] = value
        elif key in RENAME:
            out[RENAME[key]] = value
        elif key == "images":
            images = value if isinstance(value, list) else [value]
            if images:
                out["image"] = images[0]
            if len(images) > 1:
                extra["images"] = images
        elif key == "url":
            pass  # becomes `path`
        elif key == "type":
            if collection == "blog":
                out["kind"] = value
            else:
                dropped.append(f"type={value!r}")
        elif key in ("source_url", "authors", "doi", "source_title") and collection == "blog":
            if value not in ("", [], None):
                out.setdefault("source", {})[{"source_url": "url", "source_title": "title"}.get(key, key)] = value
        elif key in DROP:
            dropped.append(key)
        else:
            extra[key] = value
    if path is not None:
        out["path"] = path
    if extra:
        out["hugo_extra"] = extra
    return out, dropped, extra


def collect() -> list[Item]:
    items: list[Item] = []
    for source in sorted(CONTENT.rglob("*.md")):
        rel = source.relative_to(CONTENT)
        front, body = split_front_matter(source.read_text(encoding="utf-8"), source)
        collection, dest_rel, path = plan(rel, front)
        mapped, dropped, extra = map_front(front, collection, path)
        mapped["hugo_source"] = f"content/{rel.as_posix()}"
        item = Item(source, collection, DEST / dest_rel, path, mapped, body, dropped, extra)
        item.shortcodes = sorted(set(SHORTCODE_RE.findall(body)))
        for ref in sorted(set(ASSET_REF_RE.findall(body))):
            if ref.startswith(("http://", "https://", "mailto:", "#")):
                continue
            where = "missing"
            for base, label in ((REPO / "static", "static/"), (REPO / "assets", "assets/"), (source.parent, "bundle")):
                if (base / ref.lstrip("/")).exists():
                    where = label
                    break
            item.asset_refs.append((ref, where))
        if source.name == "index.md":
            item.resources = [p for p in sorted(source.parent.iterdir()) if p.is_file() and p.suffix != ".md"]
        items.append(item)
    return items


def dump(item: Item) -> str:
    front = yaml.safe_dump(item.front, sort_keys=False, allow_unicode=True, width=1000).rstrip("\n")
    return f"---\n{front}\n---\n{item.body}"


def write_report(items: list[Item], dry_run: bool) -> None:
    lines = ["# Raw content import report", "", f"Mode: {'dry run' if dry_run else 'written'} · files: {len(items)}", ""]
    lines += ["| Hugo source | Collection | Destination | URL | Shortcodes (→ needs .mdx) | Dropped keys | Kept in hugo_extra |",
              "|---|---|---|---|---|---|---|"]
    for it in items:
        url = it.path or ("/" + it.collection + "/" + it.dest.parent.name + "/")
        lines.append(
            f"| `{it.source.relative_to(REPO)}` | {it.collection} | `{it.dest.relative_to(REPO)}` | `{url}` | "
            f"{', '.join(it.shortcodes) or '—'} | {', '.join(it.dropped) or '—'} | {', '.join(it.extra) or '—'} |"
        )
    lines += ["", "## Asset references in bodies", "", "| Page | Reference | Found in |", "|---|---|---|"]
    for it in items:
        for ref, where in it.asset_refs:
            lines.append(f"| `{it.source.relative_to(REPO)}` | `{ref}` | {where} |")
    lines += ["", "## Page-bundle resources copied", ""]
    for it in items:
        for res in it.resources:
            lines.append(f"- `{res.relative_to(REPO)}` → `{(it.dest.parent / res.name).relative_to(REPO)}`")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not CONTENT.is_dir():
        raise SystemExit("content/ not found — run from a checkout of the Hugo site")
    items = collect()

    dests = [it.dest for it in items]
    dupes = {d for d in dests if dests.count(d) > 1}
    if dupes:
        raise SystemExit("Two Hugo files map to the same destination:\n" + "\n".join(map(str, sorted(dupes))))
    paths = [it.path for it in items if it.path]
    dup_paths = {p for p in paths if paths.count(p) > 1}
    if dup_paths:
        raise SystemExit(f"Duplicate URL paths: {sorted(dup_paths)}")

    if not args.dry_run and not args.force:
        existing = [it.dest for it in items if it.dest.exists()]
        if existing:
            raise SystemExit("Refusing to overwrite (use --force):\n" + "\n".join(str(p) for p in existing))

    for it in items:
        print(f"{it.source.relative_to(REPO)} -> {it.dest.relative_to(REPO)}"
              f"{'  [' + ', '.join(it.shortcodes) + ']' if it.shortcodes else ''}")
        if args.dry_run:
            continue
        it.dest.parent.mkdir(parents=True, exist_ok=True)
        it.dest.write_text(dump(it), encoding="utf-8")
        for res in it.resources:
            shutil.copy2(res, it.dest.parent / res.name)

    write_report(items, args.dry_run)
    print(f"\n{len(items)} files {'planned' if args.dry_run else 'imported'}; report: {REPORT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
