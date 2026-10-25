#!/usr/bin/env python3
"""Validate JSON schema, registry identities, freshness, privacy, and summary totals."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import jsonschema
from metrics.core import ROOT, registry, validate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=ROOT / "data/metrics.json")
    args = parser.parse_args()
    projects, outputs = registry()
    try:
        validate(json.loads(args.path.read_text()), projects, outputs)
    except (OSError, ValueError, KeyError, TypeError, jsonschema.ValidationError) as exc:
        print(f"Metrics validation failed ({type(exc).__name__}).")
        return 1
    print("Metrics schema, identities, periods, totals, and privacy validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
