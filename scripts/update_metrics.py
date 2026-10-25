#!/usr/bin/env python3
"""Collect approved research metrics. Failed sources retain validated stale values."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener

import jsonschema

from metrics.core import (ROOT, atomic_write, collect, json_text, latex, private_names,
                          registry, timestamp, validate)
from metrics.http import Client, NoRedirect

DEPLOYED_SNAPSHOT = "https://bibymaths.github.io/metrics/software.json"


def main(argv: list[str] | None = None, *, client: Client | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--github", action="store_true", help="include public GitHub repository/release metadata")
    parser.add_argument("--history", action="store_true", help="retain available PyPI daily history (at most 180 days)")
    parser.add_argument("--previous", type=Path, help="additional prior validated snapshot, e.g. Actions cache")
    parser.add_argument("--deployed-snapshot", action="store_true", help="also load latest deployed public snapshot")
    parser.add_argument("--output-root", type=Path, default=ROOT, help="output tree; registry always comes from this checkout")
    parser.add_argument("--live-smoke", action="store_true", help="return nonzero unless every requested source is current")
    args = parser.parse_args(argv)
    projects, outputs = registry()
    out = args.output_root
    candidates = []
    for path in [out / "data/metrics.json", args.previous]:
        if path and path.exists():
            try:
                value = json.loads(path.read_text())
                validate(value, projects, outputs)
                candidates.append(value)
            except (ValueError, OSError, KeyError, TypeError, jsonschema.ValidationError):
                print("Prior snapshot rejected by validation; it will not be published.", file=sys.stderr)
    if args.deployed_snapshot:
        try:
            opener = build_opener(NoRedirect)
            with opener.open(Request(DEPLOYED_SNAPSHOT, headers={"User-Agent": "bibymaths-research-metrics/1.0"}), timeout=20) as response:
                raw = response.read(16 * 1024 * 1024 + 1)
            if len(raw) > 16 * 1024 * 1024:
                raise ValueError("snapshot too large")
            value = json.loads(raw)
            validate(value, projects, outputs)
            candidates.append(value)
        except (HTTPError, URLError, OSError, ValueError, KeyError, TypeError, jsonschema.ValidationError):
            print("Deployed snapshot unavailable or invalid; using newest validated local/cache snapshot if present.", file=sys.stderr)
    previous = max(candidates, key=lambda d: timestamp(d["generated_at"]), default=None)
    client = client or Client(os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GHCR_READ_TOKEN", ""))
    data, report = collect(client, projects, outputs, previous, github=args.github, history=args.history,
                           denied=private_names())
    validate(data, projects, outputs)
    # Validate everything before replacing any published output. Each file is atomic;
    # workflow failure prevents deployment if any write fails.
    serialized, tex = json_text(data), latex(data)
    atomic_write(out / "data/metrics.json", serialized)
    atomic_write(out / "static/metrics/software.json", serialized)
    atomic_write(out / "generated/stats.tex", tex)
    atomic_write(out / "generated/discovery-candidates.json", json_text(report))
    # Portable last-known-good fallback: contains partial/stale statuses explicitly.
    atomic_write(out / "generated/previous-metrics.json", serialized)
    for source, status in data["sources"].items():
        errors = sorted({p[source]["error"] for p in data["projects"].values()
                         if source in p and "error" in p[source]})
        suffix = f" ({', '.join(errors)})" if errors else ""
        print(f"{source}: {status['status']}{suffix}")
    for key, entry in data["summary"].items():
        print(f"{key}: {entry['value'] if entry['value'] is not None else 'unavailable'} "
              f"({entry['included_projects']}/{entry['eligible_projects']} eligible projects)")
    print("Validated JSON, discovery report, public snapshot, and LaTeX export written.")
    requested = ["pypi", "zenodo", "ghcr"] + (["github"] if args.github else [])
    return int(args.live_smoke and any(data["sources"][s]["status"] != "current" for s in requested))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, jsonschema.ValidationError) as exc:
        # Avoid echoing arbitrary validation payloads or API bodies into CI logs.
        print(f"Metrics update aborted: {type(exc).__name__}; outputs were not approved for deployment.", file=sys.stderr)
        raise SystemExit(1)
