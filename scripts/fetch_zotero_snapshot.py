#!/usr/bin/env python3
"""Zotero research-areas snapshot for /about/ (P4.7; spec docs/migration/ZOTERO-SPEC.md, changed by D-57).

Areas come from OpenAlex topics (user decision D-57), not from Zotero tags or a title classifier:
each item's DOI is looked up on OpenAlex; its primary topic is mapped to a display label by `area_labels` in
data/zotero.yaml (OpenAlex topic, else subfield, else field name → label; "*" = every other classified item). The x axis is the quarter the item was added.

Privacy: no titles, abstracts, notes, non-area tags, Zotero item keys or URLs are written anywhere. The
Zotero key comes only from the environment (ZOTERO_API_KEY, read-only) and is never written or printed.
OpenAlex is queried without a key or e-mail (basic queries need neither; docs read 2026-11-25).

  python3 scripts/fetch_zotero_snapshot.py --propose   # fetch + OpenAlex, print the subfield/field counts, write nothing
  python3 scripts/fetch_zotero_snapshot.py             # write site/src/data/zotero-snapshot.json (needs area_labels)
  python3 scripts/fetch_zotero_snapshot.py --force     # same, even if the Zotero library version is unchanged
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

SITE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SITE_ROOT  # the Astro root is the repository root since cutover
CONFIG = REPO_ROOT / "data" / "zotero.yaml"
OUT = SITE_ROOT / "src" / "data" / "zotero-snapshot.json"
CACHE = SITE_ROOT / "src" / "data" / "openalex-cache.json"
ZOTERO = "https://api.zotero.org"
OPENALEX = "https://api.openalex.org/works"
UA = "bibymaths-site-zotero"
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
SKIP_TYPES = {"attachment", "note", "annotation"}


def http_json(url: str, headers: dict[str, str]) -> tuple[object, dict]:
    """GET with Zotero/OpenAlex etiquette: honours Backoff and 429 Retry-After; 304 returns (None, headers)."""
    for _ in range(8):
        req = urllib.request.Request(url, headers={"User-Agent": UA, **headers})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                hdr = dict(resp.headers)
                body = json.loads(resp.read() or b"null")
                if hdr.get("Backoff"):
                    time.sleep(int(hdr["Backoff"]))
                return body, hdr
        except urllib.error.HTTPError as exc:
            if exc.code == 304:
                return None, dict(exc.headers)
            if exc.code == 429:
                time.sleep(int(exc.headers.get("Retry-After", "5")))
                continue
            raise SystemExit(f"HTTP {exc.code} for {url.split('?')[0]}")
    raise SystemExit(f"Too many retries for {url.split('?')[0]}")


def zotero_items(cfg: dict, key: str, since_version: str | None) -> tuple[list[dict] | None, str | None]:
    headers = {"Zotero-API-Version": "3", "Zotero-API-Key": key}
    if since_version:
        headers["If-Modified-Since-Version"] = str(since_version)
    url = f"{ZOTERO}/users/{cfg['user_id']}/items/top?limit=100&format=json"
    items: list[dict] = []
    version = None
    while url:
        body, hdr = http_json(url, headers)
        if body is None:  # 304: library unchanged since the stored version
            return None, since_version
        items += body  # type: ignore[arg-type]
        version = version or hdr.get("Last-Modified-Version")
        m = re.search(r'<([^>]+)>;\s*rel="next"', hdr.get("Link", ""))
        url = m.group(1) if m else None
        headers.pop("If-Modified-Since-Version", None)
        time.sleep(0.3)  # sequential, gentle
    return items, version


def doi_of(data: dict) -> str | None:
    raw = data.get("DOI") or ""
    if not raw:
        m = re.search(r"^DOI:\s*(\S+)", data.get("extra", ""), re.M | re.I)
        raw = m.group(1) if m else ""
    raw = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", raw.strip(), flags=re.I).rstrip(".,;").lower()
    return raw if DOI_RE.match(raw) else None


def quarter(date_added: str) -> str:
    y, m = int(date_added[:4]), int(date_added[5:7])
    return f"{y}-Q{(m - 1) // 3 + 1}"


def openalex(dois: list[str]) -> dict[str, dict]:
    """DOI → {topic, subfield, field, domain, score, inst} from OpenAlex, cached by DOI (only these fields)."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    todo = [d for d in dois if d not in cache]
    for i in range(0, len(todo), 100):  # up to 100 OR-ed values per filter (OpenAlex docs)
        batch = todo[i:i + 100]
        q = urllib.parse.urlencode({"filter": "doi:" + "|".join(batch), "per_page": 100,
                                    "select": "doi,primary_topic,authorships"})
        body, _ = http_json(f"{OPENALEX}?{q}", {})
        found = {}
        for w in (body or {}).get("results", []):  # type: ignore[union-attr]
            d = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            t = w.get("primary_topic") or {}
            first = next((a for a in w.get("authorships") or [] if a.get("author_position") == "first"), None)
            insts = [x.get("display_name") for x in (first or {}).get("institutions") or [] if x.get("display_name")]
            found[d] = {
                "topic": t.get("display_name"),
                "subfield": (t.get("subfield") or {}).get("display_name"),
                "field": (t.get("field") or {}).get("display_name"),
                "domain": (t.get("domain") or {}).get("display_name"),
                "score": t.get("score"),
                "inst": insts[0] if insts else None,
            }
        for d in batch:
            cache[d] = found.get(d, {"topic": None, "subfield": None, "field": None, "domain": None, "score": None, "inst": None})
        time.sleep(0.5)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(dict(sorted(cache.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cache


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--propose", action="store_true", help="print OpenAlex subfield/field counts; write no snapshot")
    ap.add_argument("--force", action="store_true", help="refetch even if the library version is unchanged (after a change to this script)")
    args = ap.parse_args()
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    key = os.environ.get("ZOTERO_API_KEY")
    if not key:
        raise SystemExit("ZOTERO_API_KEY is not set (read-only personal library key). Nothing done.")

    previous = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    items, version = zotero_items(cfg, key, None if (args.propose or args.force) else (previous or {}).get("library_version"))
    if items is None:
        print(f"Zotero library unchanged (version {version}); {OUT.relative_to(REPO_ROOT)} left untouched.")
        return 0

    min_year = str(cfg.get("min_year", 2019))
    rows = []
    for it in items:
        d = it["data"]
        if d.get("itemType") in SKIP_TYPES or d.get("deleted") or d.get("dateAdded", "")[:4] < min_year:
            continue
        rows.append({"doi": doi_of(d), "added": d["dateAdded"], "author": (it.get("meta") or {}).get("creatorSummary"),
                     "zinst": d.get("university") or d.get("institution") or None})
    # count each work once: the same DOI saved twice (e.g. in two collections) keeps its earliest date added
    rows.sort(key=lambda r: r["added"])
    seen: set[str] = set()
    unique = []
    for r in rows:
        if r["doi"] and r["doi"] in seen:
            continue
        if r["doi"]:
            seen.add(r["doi"])
        unique.append(r)
    duplicates = len(rows) - len(unique)
    rows = unique
    oa = openalex(sorted({r["doi"] for r in rows if r["doi"]}))

    if args.propose:
        sub = collections.Counter((oa.get(r["doi"] or "", {}).get("field"), oa.get(r["doi"] or "", {}).get("subfield")) for r in rows)
        print(f"items since {min_year}: {len(rows)} | with DOI: {sum(bool(r['doi']) for r in rows)} | "
              f"with OpenAlex topic: {sum(bool(oa.get(r['doi'] or '', {}).get('subfield')) for r in rows)} | "
              f"with first-author institution (Zotero or OpenAlex): {sum(bool(r['zinst'] or oa.get(r['doi'] or '', {}).get('inst')) for r in rows)}")
        print("OpenAlex field / subfield → items:")
        for (f, s), n in sorted(sub.items(), key=lambda kv: (-kv[1], str(kv[0]))):
            print(f"  {n:4}  {f} / {s}")
        return 0

    labels: dict[str, str] = cfg.get("area_labels") or {}
    if not labels:
        raise SystemExit("data/zotero.yaml: area_labels is empty; run --propose and fill it after the user's approval.")
    out_items = []
    for r in rows:
        o = oa.get(r["doi"] or "", {})
        # most specific first: OpenAlex topic, then subfield, then field; else "Other topics" if mapped, else unassigned
        area = labels.get(o.get("topic") or "") or labels.get(o.get("subfield") or "") or labels.get(o.get("field") or "") \
            or (labels.get("*") if o.get("topic") else None)
        inst, src = (r["zinst"], "zotero") if r["zinst"] else ((o.get("inst"), "openalex") if o.get("inst") else (None, None))
        out_items.append({"area": area, "area_source": "openalex" if area else None, "topic": o.get("topic") if area else None,
                          "quarter": quarter(r["added"]), "author": r["author"], "institution": inst,
                          "institution_source": src, "doi": r["doi"]})
    assigned = [i for i in out_items if i["area"]]
    counts = collections.Counter((i["area"], i["quarter"]) for i in assigned)
    snapshot = {
        "schema_version": 1,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source": "Zotero Web API v3 (personal library) + OpenAlex topics and first-author institutions",
        "library_version": version,
        "area_method": "openalex_primary_topic_subfield",
        "counts": [{"area": a, "quarter": q, "n": n} for (a, q), n in sorted(counts.items())],
        "items": sorted(assigned, key=lambda i: (i["area"], i["quarter"], (i["author"] or "").lower(), i["doi"] or "")),
        "totals": {"items": len(out_items), "duplicates_merged": duplicates, "assigned": len(assigned), "unassigned": len(out_items) - len(assigned),
                   "with_doi": sum(bool(i["doi"]) for i in out_items),
                   "with_institution": sum(bool(i["institution"]) for i in assigned)},
    }
    if previous and {k: v for k, v in previous.items() if k != "generated_at"} == {k: v for k, v in snapshot.items() if k != "generated_at"}:
        print("No data changes; snapshot left untouched.")
        return 0
    OUT.write_text(json.dumps(snapshot, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(REPO_ROOT)}: {len(assigned)} items in {len(set(a for a, _ in counts))} areas, "
          f"{snapshot['totals']['unassigned']} unassigned.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
