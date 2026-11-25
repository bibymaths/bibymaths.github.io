"""Reconciliation, freshness, privacy, validation, and deterministic exports."""
from __future__ import annotations

import copy
import json
import os
import re
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

import jsonschema
import yaml

from . import adapters as api
from .http import Client, SourceError

ROOT = Path(__file__).resolve().parents[2]
MAX_AGE_DAYS = 14
SOURCES = ("pypi", "zenodo", "ghcr", "github")
# Ordered by precedence; confirmed exclusions must never use stale fallback.
PUBLICATION_EXCLUSIONS = ("not_public", "identity_mismatch", "ambiguous_identity", "non_software_output")
SUMMARY = {"pypi_downloads_30d": "pypi", "zenodo_unique_downloads": "zenodo",
           "public_ghcr_packages": "ghcr"}


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def timestamp(value: str) -> datetime:
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("timestamp requires a timezone")
    return result


def registry(root: Path = ROOT) -> tuple[list[dict], list[dict]]:
    projects = yaml.safe_load((root / "data/projects.yaml").read_text())
    outputs = yaml.safe_load((root / "data/outputs.yaml").read_text())
    ids = [p["id"] for p in projects]
    if len(ids) != len(set(ids)) or any(not re.fullmatch(r"[a-z0-9-]+", i) for i in ids):
        raise ValueError("registry requires unique stable IDs")
    return projects, outputs


def private_names(root: Path = ROOT) -> set[str]:
    return {line.strip().lower() for line in (root / "config/private-repositories.txt").read_text().splitlines()
            if line.strip() and not line.startswith("#")}


def doi_mappings(projects: list[dict], outputs: list[dict]) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {}
    for p in projects:
        if value := api.doi(p.get("doi")):
            result.setdefault(value, set()).add(p["id"])
    ids = {p["id"] for p in projects}
    for output in outputs:
        # Publication/thesis DOIs are not software-distribution mappings.
        if output.get("schema_type") != "SoftwareSourceCode" and "model" not in output.get("type", "").lower():
            continue
        if output.get("project") in ids and (value := api.doi(output.get("doi"))):
            result.setdefault(value, set()).add(output["project"])
    return result


def reconcile(record: dict, projects: list[dict], outputs: list[dict]) -> tuple[list[str], list[str]]:
    """No title matching. Every association has exact identifier evidence."""
    matches: set[str] = set()
    reasons: set[str] = set()
    mappings = doi_mappings(projects, outputs)
    for value in (record["doi"], record["concept_doi"]):
        if value in mappings:
            matches.update(mappings[value]); reasons.add("exact_curated_doi")
    repos = set(record.get("repositories", []))
    for p in projects:
        if p["repo_visibility"] == "public" and api.repository(p.get("repo")) in repos:
            matches.add(p["id"]); reasons.add("exact_public_repository_relationship")
    return sorted(matches), sorted(reasons)


def state(payload: dict | None, now: str, code: str | None = None, previous: dict | None = None) -> dict:
    if code in PUBLICATION_EXCLUSIONS:
        payload, previous = None, None
    if payload is not None:
        return {**payload, "available": True, "status": "current", "collected_at": now,
                "last_attempt_at": now}
    if previous and previous.get("available"):
        return {**copy.deepcopy(previous), "status": "stale", "last_attempt_at": now,
                "error": code or "not_collected"}
    return {"available": False, "status": "missing" if code == "not_found" else "unavailable",
            "last_attempt_at": now, "error": code or "not_collected"}


def expire(entry: dict, now: str) -> None:
    if not entry.get("available"):
        return
    age = timestamp(now) - timestamp(entry["collected_at"])
    if age > timedelta(days=MAX_AGE_DAYS):
        entry.update(status="stale", error="expired")


def summarize(projects: dict[str, dict]) -> dict:
    summary = {}
    for key, source in SUMMARY.items():
        entries = [p[source] for p in projects.values() if source in p]
        values: list[int] = []
        times: list[str] = []
        for entry in entries:
            if entry["status"] != "current":
                continue
            if source == "pypi":
                value = entry["downloads_30d"]
            elif source == "zenodo":
                if any("unique_downloads_all_versions" not in r for r in entry["records"]):
                    continue
                value = sum(r["unique_downloads_all_versions"] for r in entry["records"])
            else:
                value = len(entry["packages"])
            values.append(value); times.append(entry["collected_at"])
        summary[key] = {"value": sum(values) if values else None, "included_projects": len(values),
                        "eligible_projects": len(entries),
                        "status": ("current" if entries and len(values) == len(entries)
                                   else "partial" if values else "unavailable"),
                        "oldest_collected_at": min(times) if times else None}
    return summary


def collect(client: Client, projects: list[dict], outputs: list[dict], previous: dict | None = None,
            *, now: str | None = None, github: bool = False, history: bool = False,
            denied: set[str] | None = None, reuse_daily_cache: bool = True) -> tuple[dict, dict]:
    now = now or utcnow()
    denied = denied or set()
    previous = previous or {"projects": {}}
    data = {"schema_version": "1.0", "generated_at": now, "projects": {}, "sources": {}}
    report = {"schema_version": "1.0", "generated_at": now, "candidates": [], "sources": {}}
    old_projects = previous["projects"]

    def prior(pid: str, source: str) -> dict | None:
        return old_projects.get(pid, {}).get(source)

    def run(source: str, action):
        try:
            return action(), None
        except SourceError as exc:
            return None, exc.code
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
            return None, "malformed_response"

    def put(pid: str, source: str, payload, error):
        entry = state(payload, now, error, prior(pid, source))
        expire(entry, now)
        data["projects"].setdefault(pid, {})[source] = entry

    # PyPI names are authoritative explicit mappings, not inferred author search.
    for p in projects:
        if p.get("pypi"):
            old = prior(p["id"], "pypi")
            if old and old.get("package") != api.package_name(p["pypi"]):
                old_projects = copy.deepcopy(old_projects)
                old_projects.get(p["id"], {}).pop("pypi", None)
                old = None
            if (reuse_daily_cache and old and old.get("status") == "current"
                    and timestamp(old["collected_at"]).date() == timestamp(now).date()
                    and (not history or old.get("history_status") == "current")):
                # PyPI Stats refreshes daily; push-triggered runs must not refetch
                # an already validated observation from the same UTC day.
                data["projects"].setdefault(p["id"], {})["pypi"] = copy.deepcopy(old)
            else:
                payload, error = run("pypi", lambda: api.pypi(client, p["pypi"], history=history))
                put(p["id"], "pypi", payload, error)
        if github and p["repo_visibility"] == "public" and p.get("repo"):
            payload, error = run("github", lambda: api.github(client, p["repo"]))
            put(p["id"], "github", payload, error)

    discovered, discovery_error = run("zenodo", lambda: api.zenodo_discover(client))
    records = list(discovered or [])
    mapped = doi_mappings(projects, outputs)
    errors_by_doi = {}
    prior_records = {p["id"]: (prior(p["id"], "zenodo") or {}).get("records", []) for p in projects}

    def prior_projects(reference: dict) -> set[str]:
        return {pid for pid, observations in prior_records.items()
                if any(r["concept_id"] == reference["concept_id"] or
                       r["record_id"] == reference["record_id"] for r in observations)}

    for identifier in sorted(mapped):
        if not identifier.startswith("10.5281/zenodo."):
            continue
        record, error = run("zenodo", lambda: api.zenodo_record(client, identifier))
        if record is not None:
            records.append(record)
        else:
            errors_by_doi[identifier] = error
    groups: dict[str, list[tuple[dict, dict, list[str], list[str]]]] = {}
    concept_errors: dict[str, dict[str, set[str]]] = {}

    def note_concept_error(pid: str, concept: str, error: str) -> None:
        concept_errors.setdefault(pid, {}).setdefault(concept, set()).add(error)

    # A prior repository-only discovery must not disappear from verification when
    # ORCID metadata or search results change. Refresh its known version directly.
    observed_ids = {str(r.get("id")) for r in records}
    for pid, observations in prior_records.items():
        for observation in observations:
            record_id = observation["record_id"]
            if record_id in observed_ids or observation["doi"] in errors_by_doi:
                continue
            raw, error = run("zenodo", lambda: api.zenodo_record_by_id(client, record_id))
            if raw is None:
                note_concept_error(pid, observation["concept_id"], error)
            else:
                records.append(raw)
                observed_ids.add(record_id)
    for raw in records:
        reference, _ = run("zenodo", lambda: api.zenodo_reference(raw))
        exclusion, _ = run("zenodo", lambda: api.zenodo_exclusion(raw))
        associations = set(reconcile(reference, projects, outputs)[0]) | prior_projects(reference) if reference else set()
        if exclusion:
            for pid in associations:
                note_concept_error(pid, reference["concept_id"], exclusion)
            if exclusion == "not_public":
                # Restricted metadata is correlation evidence only, never a
                # discovery candidate or a publishable observation.
                continue
        identity, error = run("zenodo", lambda: api.zenodo_identity(raw))
        if not identity:
            for pid in associations:
                note_concept_error(pid, reference["concept_id"], error)
            continue
        matches, reasons = reconcile(identity, projects, outputs)
        groups.setdefault(identity["concept_id"], []).append((raw, identity, matches, reasons))
    by_project: dict[str, list[dict]] = {}
    quarantined: set[str] = set()
    for concept, versions in sorted(groups.items()):
        associations = sorted({pid for _, _, ids, _ in versions for pid in ids})
        reasons = sorted({reason for _, _, _, rr in versions for reason in rr})
        raw, identity, _, _ = max(versions, key=lambda row: int(row[1]["record_id"]))
        # Conflicting classifications inside one concept are quarantined too.
        artifact = all(row[1]["resource_type"] in api.ARTIFACT_TYPES for row in versions)
        previous_associations = set().union(*(prior_projects(row[1]) for row in versions))
        identity_conflict = bool(associations) and bool(previous_associations - set(associations))
        verified = len(associations) == 1 and artifact and not identity_conflict
        matched_outputs = sorted({o["id"] for o in outputs
                                  if api.doi(o.get("doi")) in {d for _, ident, _, _ in versions
                                                             for d in (ident["doi"], ident["concept_doi"])}})
        report["candidates"].append({"source": "zenodo", "identity": identity,
            "proposed_projects": associations, "matched_outputs": matched_outputs,
            "verified": verified, "reason": reasons if verified else
            ["identity_mismatch" if identity_conflict else "ambiguous_identity" if len(associations) > 1
             else "non_software_output" if not artifact else "no_exact_mapping"]})
        if identity_conflict:
            for pid in set(associations) | previous_associations:
                note_concept_error(pid, concept, "identity_mismatch")
        if len(associations) > 1:
            quarantined.update(associations)
        if not artifact:
            excluded_projects = set(associations)
            # A confirmed reclassification also revokes prior repository-only
            # matches when the current record no longer links that repository.
            for p in projects:
                old_records = (prior(p["id"], "zenodo") or {}).get("records", [])
                if any(r["concept_id"] == concept for r in old_records):
                    excluded_projects.add(p["id"])
            for pid in excluded_projects:
                note_concept_error(pid, concept, "non_software_output")
        if verified:
            value, error = run("zenodo", lambda: api.zenodo_metrics(raw))
            if value:
                pid = associations[0]
                evidence = sorted(d for _, ident, _, _ in versions
                                  for d in (ident["doi"], ident["concept_doi"])
                                  if pid in doi_mappings(projects, outputs).get(d, set()))
                value["identity_evidence"] = ({"kind": "curated_doi", "identifier": evidence[0]} if evidence else
                    {"kind": "public_repository", "identifier": next(api.repository(p["repo"]) for p in projects if p["id"] == pid)})
                by_project.setdefault(associations[0], []).append(value)
            else:
                note_concept_error(associations[0], concept, error or "missing_metric")
    zenodo_ids = {pid for d, ids in mapped.items() if d.startswith("10.5281/zenodo.") for pid in ids}
    # Prior relationships may only survive while still reproducible from curated
    # identifiers or the previously verified exact public repository relationship.
    zenodo_ids.update(by_project)
    zenodo_ids.update(concept_errors)
    zenodo_ids.update(p["id"] for p in projects if prior(p["id"], "zenodo"))
    for pid in sorted(zenodo_ids):
        found = by_project.get(pid, [])
        old_records = (prior(pid, "zenodo") or {}).get("records", [])
        found_concepts = {r["concept_id"] for r in found}
        errors = {error for codes in concept_errors.get(pid, {}).values() for error in codes}
        errors.update(error for d, error in errors_by_doi.items() if pid in mapped[d])
        if pid in quarantined:
            errors.add("ambiguous_identity")
        unresolved_old = any(r["concept_id"] not in found_concepts for r in old_records)
        if found and not errors and not unresolved_old:
            put(pid, "zenodo", {"records": sorted(found, key=lambda r: r["concept_id"])}, None)
        else:
            # Conservative per-project fallback avoids publishing incomplete concept totals.
            # Explicit exclusions outrank transient errors so put() cannot retain
            # an observation whose publication eligibility has been revoked.
            error = next((code for code in PUBLICATION_EXCLUSIONS
                          if code in errors), None)
            put(pid, "zenodo", None, error or next(iter(sorted(errors)), None) or
                discovery_error or "unresolved_record")

    packages, package_error = run("ghcr", lambda: api.ghcr(client))
    for p in projects:
        if p["repo_visibility"] != "public" or not p.get("repo"):
            continue
        matched = []
        if packages is not None:
            for package in packages:
                if package["repository"] == api.repository(p["repo"]):
                    if any(name in package["name"].lower() for name in denied):
                        continue
                    matched.append(package)
        put(p["id"], "ghcr", {"packages": matched, "period": {"kind": "public_package_inventory"}}
            if packages is not None else None, package_error)
    if packages is not None:
        public_repos = {api.repository(p.get("repo")): p["id"] for p in projects
                        if p["repo_visibility"] == "public" and p.get("repo")}
        for package in packages:
            if any(name in package["name"].lower() for name in denied):
                continue
            pid = public_repos.get(package["repository"])
            report["candidates"].append({"source": "ghcr", "identity": package,
                "proposed_projects": [pid] if pid else [], "verified": bool(pid),
                "reason": ["exact_public_repository" if pid else "no_public_repository_mapping"]})
    for source in SOURCES:
        entries = [p[source] for p in data["projects"].values() if source in p]
        data["sources"][source] = {"checked_at": now,
            "status": "current" if entries and all(e["status"] == "current" for e in entries) else
                      "partial" if any(e["available"] for e in entries) else "unavailable"}
    report["sources"] = {"zenodo_discovery": {"status": "unavailable" if discovery_error else "current",
                                              "error": discovery_error},
                         "ghcr_discovery": {"status": "unavailable" if package_error else "current",
                                            "error": package_error}}
    data["summary"] = summarize(data["projects"])
    return data, report


def validate(data: dict, projects: list[dict], outputs: list[dict], *, root: Path = ROOT) -> None:
    schema = json.loads((root / "scripts/metrics/schema.json").read_text())
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(data)
    now = timestamp(data["generated_at"])
    if now > timestamp(utcnow()) + timedelta(minutes=5):
        raise ValueError("future dataset")
    index = {p["id"]: p for p in projects}
    public_repos = {api.repository(p.get("repo")) for p in projects if p["repo_visibility"] == "public" and p.get("repo")}
    seen = {"pypi": set(), "zenodo": set(), "ghcr": set()}
    denied = private_names(root)
    for pid, sources in data["projects"].items():
        if pid not in index:
            raise ValueError("unknown project ID")
        project = index[pid]
        for source, entry in sources.items():
            if entry.get("error") in PUBLICATION_EXCLUSIONS and entry["available"]:
                raise ValueError("excluded observation cannot remain available")
            if timestamp(entry["last_attempt_at"]) > now + timedelta(minutes=5):
                raise ValueError("future attempt")
            if not entry["available"]:
                continue
            observed = timestamp(entry["collected_at"])
            if observed > now + timedelta(minutes=5):
                raise ValueError("future collection")
            expired = copy.deepcopy(entry); expire(expired, data["generated_at"])
            if entry["status"] == "current" and expired["status"] != "current":
                raise ValueError("expired data marked current")
            if source == "pypi":
                if entry["package"] != api.package_name(project.get("pypi", "")):
                    raise ValueError("unapproved PyPI identity")
                if entry["url"] != f'https://pypi.org/project/{entry["package"]}/' or entry["api_url"] != f'https://pypistats.org/api/packages/{entry["package"]}/recent?period=month':
                    raise ValueError("incorrect PyPI provenance URL")
                if "history" in entry:
                    days = [row["date"] for row in entry["history"]]
                    if days != sorted(set(days)) or len(days) > 180 or any(datetime.fromisoformat(d).date() >= observed.date() for d in days):
                        raise ValueError("invalid PyPI history")
                identity = entry["package"]
                if identity in seen[source]: raise ValueError("duplicate PyPI artifact")
                seen[source].add(identity)
            if source == "zenodo":
                for record in entry["records"]:
                    concept = record["concept_id"]
                    if not concept.isdigit() or not record["record_id"].isdigit() or not api.doi(record["doi"]):
                        raise ValueError("invalid Zenodo identity")
                    if record["url"] != f'https://zenodo.org/records/{record["record_id"]}' or record["api_url"] != f'https://zenodo.org/api/records/{record["record_id"]}':
                        raise ValueError("incorrect Zenodo provenance URL")
                    if concept in seen[source]: raise ValueError("duplicate Zenodo concept")
                    seen[source].add(concept)
                    if record["resource_type"] not in api.ARTIFACT_TYPES:
                        raise ValueError("scholarly output in software metrics")
                    evidence = record["identity_evidence"]
                    if evidence["kind"] == "curated_doi":
                        if pid not in doi_mappings(projects, outputs).get(evidence["identifier"], set()):
                            raise ValueError("unapproved Zenodo DOI mapping")
                    elif project["repo_visibility"] != "public" or evidence["identifier"] != api.repository(project.get("repo")):
                        raise ValueError("unapproved Zenodo repository mapping")
            if source in ("ghcr", "github"):
                if project["repo_visibility"] != "public": raise ValueError("private repository enrichment")
                expected_repo = api.repository(project.get("repo"))
                items = entry["packages"] if source == "ghcr" else [entry]
                for item in items:
                    if item["repository"] != expected_repo or expected_repo not in public_repos:
                        raise ValueError("unapproved repository")
                    if source == "ghcr":
                        if item["name"] in seen[source]: raise ValueError("duplicate GHCR artifact")
                        seen[source].add(item["name"])
                        if any(n in item["name"].lower() for n in denied): raise ValueError("protected package")
                        if item["image"] != f'ghcr.io/{api.ACCOUNT}/{item["name"]}':
                            raise ValueError("incorrect GHCR image identity")
    if data["summary"] != summarize(data["projects"]):
        raise ValueError("incorrect summary")
    # All exported URLs use canonical public hosts; no authenticated/query tokens.
    def walk(value):
        if isinstance(value, dict):
            for v in value.values(): walk(v)
        elif isinstance(value, list):
            for v in value: walk(v)
        elif isinstance(value, str):
            if re.search(r"(?:ghp_|github_pat_)[a-zA-Z0-9_]{16,}|/workspace/|/home/|file://", value):
                raise ValueError("sensitive output")
            if value.startswith("https://"):
                u = urlsplit(value)
                if u.hostname not in {"github.com", "api.github.com", "pypi.org", "pypistats.org", "zenodo.org"} or u.username or u.password or u.port:
                    raise ValueError("unsafe URL")
                if re.search(r"token|authorization|password", u.query, re.I): raise ValueError("credential query")
                if u.hostname in ("github.com", "api.github.com"):
                    for name in denied:
                        if re.search(r"(?:/|%2f)" + re.escape(name) + r"(?:[/?.#]|$)", value, re.I):
                            raise ValueError("private repository URL")
    walk(data)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        temporary = Path(f.name)
        try:
            f.write(content); f.flush(); os.fsync(f.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True); raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def json_text(value: object) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"


def tex_escape(text: str) -> str:
    replacements = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "&": r"\&", "%": r"\%",
                    "$": r"\$", "#": r"\#", "_": r"\_", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(c, c) for c in text)


def latex(data: dict) -> str:
    names = {"pypi_downloads_30d": "PyPIDownloadsThirtyDays", "zenodo_unique_downloads": "ZenodoUniqueDownloads",
             "public_ghcr_packages": "PublicGHCRPackages"}
    lines = ["% Generated from validated metrics.json. Missing data is N/A, never zero.",
             "% Totals include current eligible observations only; see coverage macros.",
             "% PyPI: provider last-month (30-day) counts, excluding mirrors; exact dates not reported.",
             "% Zenodo: all-version unique downloads per distinct approved concept.",
             "% GHCR: distinct public packages mapped to curated public repositories."]
    times = []
    for key, macro in names.items():
        entry = data["summary"][key]
        value = "N/A" if entry["value"] is None else f'{entry["value"]:,}'
        lines.append(f"\\newcommand{{\\{macro}}}{{{tex_escape(value)}}}")
        lines.append(f"\\newcommand{{\\{macro}Coverage}}{{{entry['included_projects']}/{entry['eligible_projects']}}}")
        if entry["oldest_collected_at"]: times.append(entry["oldest_collected_at"])
    asof = min(times)[:10] if times else "N/A"
    lines.append(f"\\newcommand{{\\MetricsAsOfDate}}{{{asof}}}")
    lines.append(f"\\newcommand{{\\MetricsGeneratedAt}}{{{tex_escape(data['generated_at'])}}}")
    return "\n".join(lines) + "\n"
