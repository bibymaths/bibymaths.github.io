#!/usr/bin/env python3
"""Checks of the machine-readable outputs (D-76), run after every build (package.json postbuild).

- Atom /feeds/activity.xml: parses as XML; feed has id, title, updated, author; each entry has id, title, updated,
  link, summary and a category (post | news | publication); ids unique; at most 50; newest first.
- /calendar.ics: parses with icalendar; every VEVENT has UID, DTSTAMP, DTSTART, DTEND, SUMMARY, LOCATION, URL,
  DESCRIPTION; UIDs are unique and end in @bibymaths.github.io; all-day events (dates, not times).
- /bibtex.bib: parses with bibtexparser (no failed blocks); citekeys unique and of the form firstauthorYEARfirstword.
- /api/*.json: parse; {generated, count, items} with count == len(items); index.json lists every endpoint and each
  exists in dist/. index.json also has "source", cv.json "languages".
- /llms.txt: an H1, a "> " summary line and the sections About, Research, Software, Publications, Talks, Contact.
- Every absolute URL on this site in the outputs resolves to a file in dist/ (and a #fragment to an id on the page),
  except the projects' own documentation sites (the `docs` URLs in data/projects.yaml and data/outputs.yaml): they
  share the domain but are published from each project's repository.
The privacy scan (scripts/check_public_build.py) covers these files too.

  python3 scripts/check_machine_outputs.py [--site-dir dist]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = "https://bibymaths.github.io"
HOST = "bibymaths.github.io"
ATOM = "{http://www.w3.org/2005/Atom}"
OUTPUTS = ["feeds/activity.xml", "calendar.ics", "bibtex.bib", "llms.txt", "llms-full.txt"]
API = ["index", "publications", "software", "talks", "conferences", "posts", "cv"]


def check_atom(dist: Path, problems: list[str]) -> str:
    root = ET.parse(dist / "feeds/activity.xml").getroot()
    if root.tag != f"{ATOM}feed":
        problems.append("activity.xml: root is not an Atom <feed>")
        return "Atom: invalid"
    for tag in ("id", "title", "updated", "author"):
        if root.find(f"{ATOM}{tag}") is None:
            problems.append(f"activity.xml: feed has no <{tag}>")
    entries = root.findall(f"{ATOM}entry")
    ids, stamps, cats = [], [], {}
    for i, e in enumerate(entries):
        for tag in ("id", "title", "updated", "link", "summary", "category"):
            if e.find(f"{ATOM}{tag}") is None:
                problems.append(f"activity.xml: entry {i + 1} has no <{tag}>")
        ids.append(e.findtext(f"{ATOM}id"))
        stamp = e.findtext(f"{ATOM}updated") or ""
        try:
            datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            problems.append(f"activity.xml: entry {i + 1} updated is not RFC 3339: {stamp!r}")
        stamps.append(stamp)
        cat = e.find(f"{ATOM}category")
        term = cat.get("term") if cat is not None else None
        if term not in {"post", "news", "publication"}:
            problems.append(f"activity.xml: entry {i + 1} category {term!r}")
        cats[term] = cats.get(term, 0) + 1
    if len(ids) != len(set(ids)):
        problems.append("activity.xml: entry ids are not unique")
    if len(entries) > 50:
        problems.append(f"activity.xml: {len(entries)} entries (max 50)")
    if stamps != sorted(stamps, reverse=True):
        problems.append("activity.xml: entries are not newest first")
    return f"Atom: {len(entries)} entries ({', '.join(f'{k} {v}' for k, v in sorted(cats.items()))}), ids unique, newest first"


def check_ics(dist: Path, problems: list[str]) -> str:
    import icalendar

    cal = icalendar.Calendar.from_ical((dist / "calendar.ics").read_bytes())
    events = list(cal.walk("VEVENT"))
    uids = [str(ev.get("UID")) for ev in events]
    for ev in events:
        for field in ("UID", "DTSTAMP", "DTSTART", "DTEND", "SUMMARY", "LOCATION", "URL", "DESCRIPTION"):
            if ev.get(field) is None:
                problems.append(f"calendar.ics: {ev.get('UID')} has no {field}")
        start = ev.decoded("DTSTART")
        if isinstance(start, datetime) or not isinstance(start, date):
            problems.append(f"calendar.ics: {ev.get('UID')} is not an all-day event")
        if not str(ev.get("UID")).endswith(f"@{HOST}"):
            problems.append(f"calendar.ics: UID {ev.get('UID')} does not end in @{HOST}")
    if len(uids) != len(set(uids)):
        problems.append("calendar.ics: UIDs are not unique")
    return f"ICS: {len(events)} events, UIDs unique, all-day"


def check_bib(dist: Path, problems: list[str]) -> str:
    import bibtexparser

    lib = bibtexparser.parse_string((dist / "bibtex.bib").read_text(encoding="utf-8"))
    if lib.failed_blocks:
        problems.append(f"bibtex.bib: {len(lib.failed_blocks)} blocks failed to parse")
    keys = [e.key for e in lib.entries]
    if len(keys) != len(set(keys)):
        problems.append("bibtex.bib: citekeys are not unique")
    for k in keys:
        if not re.fullmatch(r"[a-z]+\d{4}[a-z0-9]*", k):
            problems.append(f"bibtex.bib: citekey {k!r} is not firstauthorYEARfirstword")
    types = sorted({e.entry_type for e in lib.entries})
    return f"BibTeX: {len(keys)} entries ({', '.join(types)}), citekeys unique"


def check_json(dist: Path, problems: list[str]) -> str:
    counts = []
    for name in API:
        data = json.loads((dist / "api" / f"{name}.json").read_text(encoding="utf-8"))
        expected = {"generated", "count", "items"} | {"index": {"source"}, "cv": {"languages"}}.get(name, set())
        if set(data) != expected:
            problems.append(f"api/{name}.json: keys {sorted(data)}")
            continue
        datetime.fromisoformat(data["generated"].replace("Z", "+00:00"))
        if data["count"] != len(data["items"]):
            problems.append(f"api/{name}.json: count {data['count']} != {len(data['items'])} items")
        counts.append(f"{name} {data['count']}")
        if name == "index":
            src = data.get("source", {})
            if not re.fullmatch(r"[0-9a-f]{40}", src.get("commit", "")) or not src.get("built_at"):
                problems.append("api/index.json: source has no full commit id or build time (D-81)")
            for item in data["items"]:
                path = urlsplit(item["url"]).path
                if not (dist / path.lstrip("/")).is_file():
                    problems.append(f"api/index.json: {path} is listed but not in dist/")
    return f"JSON: all parse, count = len(items) ({', '.join(counts)})"


def check_llms(dist: Path, problems: list[str]) -> str:
    text = (dist / "llms.txt").read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        problems.append("llms.txt: first line is not an H1")
    if not any(l.startswith("> ") for l in lines[:4]):
        problems.append("llms.txt: no '> ' summary line after the H1")
    for sec in ("About", "Research", "Software", "Publications", "Talks", "Contact"):
        if f"## {sec}" not in lines:
            problems.append(f"llms.txt: section '## {sec}' missing")
    return "llms.txt: H1, summary and the six sections present"


def project_doc_sites() -> set[str]:
    import yaml

    repo = Path(__file__).resolve().parents[1]
    docs = set()
    for name in ("projects.yaml", "outputs.yaml"):
        data = yaml.safe_load((repo / "data" / name).read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else next(iter(data.values()))
        docs |= {i["docs"] for i in items if isinstance(i, dict) and str(i.get("docs", "")).startswith(SITE)}
    return docs


def check_urls(dist: Path, problems: list[str]) -> str:
    files = [dist / p for p in OUTPUTS] + [dist / "api" / f"{n}.json" for n in API]
    urls = set()
    for f in files:
        urls |= set(re.findall(r"https://bibymaths\.github\.io/[^\s\"'<>)\]},]*", f.read_text(encoding="utf-8")))
    doc_sites = project_doc_sites()
    skipped = urls & doc_sites
    urls -= doc_sites
    html_ids: dict[Path, set[str]] = {}
    for url in sorted(urls):
        parts = urlsplit(url)
        path = unquote(parts.path)
        target = dist / path.lstrip("/")
        if path.endswith("/"):
            target = target / "index.html"
        if not target.is_file():
            problems.append(f"URL does not resolve in dist/: {url}")
            continue
        if parts.fragment and target.suffix == ".html":
            if target not in html_ids:
                html_ids[target] = set(re.findall(r'\sid="([^"]+)"', target.read_text(encoding="utf-8")))
            if parts.fragment not in html_ids[target]:
                problems.append(f"URL fragment has no target: {url}")
    return f"URLs: {len(urls)} absolute site URLs resolve in dist/ (fragments to ids); {len(skipped)} project documentation sites skipped"


def check_timestamps(dist: Path, problems: list[str]) -> str:
    """No sub-second timestamps: a decimal such as "12.3" in a build time can match a CV forbidden string by chance
    and fail the deploy's privacy scan (D-84). Timestamps are written to the second."""
    files = [dist / p for p in OUTPUTS] + [dist / "api" / f"{n}.json" for n in API]
    for f in files:
        if re.search(r"\d{2}:\d{2}:\d{2}\.\d+Z", f.read_text(encoding="utf-8")):
            problems.append(f"{f.relative_to(dist)}: a timestamp has fractions of a second (write it to the second, D-84)")
    return "timestamps to the second"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site-dir", default=str(Path(__file__).resolve().parents[1] / "dist"))
    dist = Path(ap.parse_args().site_dir)
    problems: list[str] = []
    notes = [f(dist, problems) for f in (check_atom, check_ics, check_bib, check_json, check_llms, check_urls, check_timestamps)]
    if problems:
        print("Machine-readable outputs: check failed:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print("Machine-readable outputs: " + " · ".join(notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
