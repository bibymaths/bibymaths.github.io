"""Adapters normalize documented platform statistics without cross-platform totals."""
from __future__ import annotations

import re
from datetime import date, timedelta
from urllib.parse import quote, urlsplit

from .http import Client, SourceError

ACCOUNT = "bibymaths"
ORCID = "0009-0005-3179-7408"
ARTIFACT_TYPES = {"software", "dataset", "model", "workflow"}


def count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise SourceError("invalid_count")
    return value


def package_name(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value).lower()


def repository(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    url = urlsplit(value)
    if url.scheme != "https" or url.hostname != "github.com" or url.username or url.password or url.port:
        return None
    parts = url.path.strip("/").split("/")
    if len(parts) != 2 or not all(re.fullmatch(r"[\w.-]+", p) for p in parts):
        return None
    return "https://github.com/" + "/".join(parts).removesuffix(".git").lower()


def doi(value: object) -> str:
    if not isinstance(value, str):
        return ""
    value = value.lower().removeprefix("https://doi.org/").strip()
    return value if re.fullmatch(r"10\.\d{4,9}/[a-z0-9._;()/:+-]+", value) else ""


def pypi(client: Client, name: str, *, history: bool = False) -> dict:
    name = package_name(name)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise SourceError("invalid_package")
    metadata = client.get(f"https://pypi.org/pypi/{name}/json")
    if package_name(metadata["info"]["name"]) != name:
        raise SourceError("identity_mismatch")
    endpoint = f"https://pypistats.org/api/packages/{name}/recent?period=month"
    response = client.get(endpoint)
    if package_name(response["package"]) != name or response["type"] != "recent_downloads":
        raise SourceError("identity_mismatch")
    # The daily series is sparse (zero-download days may be absent). Use the
    # provider's authoritative last_month aggregate, never manufacture daily zeros.
    # /recent does not expose exact boundary dates; record that limitation.
    result = {"package": name, "url": f"https://pypi.org/project/{name}/",
              "api_url": endpoint, "downloads_30d": count(response["data"]["last_month"]),
              "period": {"kind": "provider_last_month", "days": 30,
                         "bounds": "not_reported_by_api", "mirrors": "excluded"}}
    if history:
        try:
            response = client.get(f"https://pypistats.org/api/packages/{name}/overall?mirrors=false")
            if package_name(response["package"]) != name or response["type"] != "overall_downloads":
                raise SourceError("identity_mismatch")
            daily: dict[date, int] = {}
            for row in response["data"]:
                if row["category"] != "without_mirrors":
                    continue
                day = date.fromisoformat(row["date"])
                if day in daily or day >= date.today():
                    raise SourceError("invalid_period")
                daily[day] = count(row["downloads"])
            end = max(daily) if daily else date.today() - timedelta(days=1)
            result["history"] = [{"date": day.isoformat(), "downloads": daily[day]}
                                 for day in sorted(daily) if end - timedelta(days=179) <= day <= end]
            result["history_status"] = "current"
        except (SourceError, KeyError, TypeError, ValueError):
            result["history_status"] = "unavailable"
    return result


def zenodo_discover(client: Client) -> list[dict]:
    records = client.pages("https://zenodo.org/api/records", {
        "q": f'creators.orcid:"{ORCID}" OR contributors.orcid:"{ORCID}"',
        "all_versions": "true", "sort": "mostrecent"}, zenodo=True)
    return [r for r in records if any(
        str(person.get("orcid", "")).removeprefix("https://orcid.org/") == ORCID
        for field in ("creators", "contributors") for person in r.get("metadata", {}).get(field, []))]


def zenodo_record(client: Client, identifier: str) -> dict:
    match = re.fullmatch(r"10\.5281/zenodo\.(\d+)", doi(identifier))
    if not match:
        raise SourceError("unsupported_doi")
    try:
        record = client.get(f"https://zenodo.org/api/records/{match[1]}")
        identity = zenodo_reference(record)
        if doi(identifier) not in (identity["doi"], identity["concept_doi"]):
            raise SourceError("identity_mismatch")
        if error := zenodo_exclusion(record):
            raise SourceError(error)
        zenodo_identity(record)
        return record
    except SourceError as exc:
        if exc.code not in ("not_found", "http_301", "http_302", "http_303", "http_307", "http_308"):
            raise
    # A concept DOI may not itself be a version record. Resolve it via exact
    # identifier search rather than following an arbitrary redirect.
    records = client.pages("https://zenodo.org/api/records", {
        "q": f'doi:"{identifier}" OR conceptdoi:"{identifier}"', "all_versions": "true"}, zenodo=True)
    matches = [r for r in records if doi(identifier) in
               (doi(r.get("doi") or r.get("metadata", {}).get("doi")), doi(r.get("conceptdoi")))]
    if not matches:
        raise SourceError("not_found")
    record = max(matches, key=lambda r: int(r["id"]))
    if error := zenodo_exclusion(record):
        raise SourceError(error)
    zenodo_identity(record)
    return record


def zenodo_record_by_id(client: Client, record_id: str) -> dict:
    """Refresh a previously approved version even if discovery no longer finds it."""
    if not record_id.isdigit():
        raise SourceError("invalid_record")
    record = client.get(f"https://zenodo.org/api/records/{record_id}")
    if zenodo_reference(record)["record_id"] != record_id:
        raise SourceError("identity_mismatch")
    # Return raw metadata so the collector can correlate exclusions with the
    # prior identity without requiring titles, dates, DOI, or current repo links.
    return record


def zenodo_exclusion(record: dict) -> str | None:
    """Confirmed ineligibility is independent of presentation/metric completeness."""
    metadata = record.get("metadata", {})
    if metadata.get("access_right") in ("embargoed", "restricted", "closed"):
        return "not_public"
    resource = metadata.get("resource_type") or {}
    if not isinstance(resource, dict):
        return None
    resource_type = resource.get("type")
    if isinstance(resource_type, str) and resource_type and resource_type not in ARTIFACT_TYPES:
        return "non_software_output"
    return None


def zenodo_reference(record: dict) -> dict:
    """Minimal correlation evidence; never sufficient for publication alone."""
    metadata = record["metadata"]
    record_id = str(record["id"])
    concept_id = str(record.get("conceptrecid") or record_id)
    if not record_id.isdigit() or not concept_id.isdigit():
        raise SourceError("invalid_record")
    identity = doi(record.get("doi") or metadata.get("doi"))
    concept_doi = doi(record.get("conceptdoi"))
    related = metadata.get("related_identifiers") or []
    repos = set()
    if isinstance(related, list):
        for item in related:
            if not isinstance(item, dict) or item.get("relation") not in ("isSupplementTo", "isIdenticalTo", "isVersionOf"):
                continue
            try:
                repo = repository(item.get("identifier"))
            except ValueError:
                continue
            if repo:
                repos.add(repo)
    return {"record_id": record_id, "concept_id": concept_id, "doi": identity,
            "concept_doi": concept_doi, "repositories": sorted(repos)}


def zenodo_identity(record: dict) -> dict:
    """Complete public identity for discovery reports and metric collection."""
    reference = zenodo_reference(record)
    metadata = record["metadata"]
    if metadata.get("access_right") not in ("open", "embargoed", "restricted", "closed"):
        raise SourceError("unknown_visibility")
    if metadata["access_right"] != "open":
        raise SourceError("not_public")
    if not reference["doi"]:
        raise SourceError("missing_doi")
    resource = metadata.get("resource_type")
    if (not isinstance(resource, dict) or not isinstance(resource.get("type"), str)
            or not resource["type"] or any(not isinstance(metadata.get(field), str)
                                           or not metadata[field].strip() for field in ("title", "publication_date"))):
        raise SourceError("malformed_response")
    return {**reference, "title": metadata["title"],
            "resource_type": resource["type"],
            "publication_date": metadata["publication_date"],
            "url": f'https://zenodo.org/records/{reference["record_id"]}',
            "api_url": f'https://zenodo.org/api/records/{reference["record_id"]}'}


def zenodo_metrics(record: dict) -> dict:
    if error := zenodo_exclusion(record):
        raise SourceError(error)
    result = zenodo_identity(record)
    stats = record.get("stats", {})
    # Zenodo's build_record_stats maps version_* to *-all-versions queries.
    # Unprefixed fields are ONE record, despite the counterintuitive names.
    # Never sum the two views. Accept explicit nested all_versions as well.
    all_versions = stats.get("all_versions", {})
    values = {}
    for field in ("downloads", "unique_downloads", "views", "unique_views"):
        if field in stats:
            values[field + "_record"] = count(stats[field])
        if field in all_versions or "version_" + field in stats:
            values[field + "_all_versions"] = count(all_versions.get(field, stats.get("version_" + field)))
    if not values:
        raise SourceError("missing_metric")
    result.update(values)
    result["period"] = {"kind": "all_time_all_versions"}
    result.pop("repositories")
    return result


def ghcr(client: Client) -> list[dict]:
    packages = client.pages(f"https://api.github.com/users/{ACCOUNT}/packages",
                            {"package_type": "container", "visibility": "public"})
    result = []
    identities: dict[str, str | None] = {}
    for item in packages:
        if item.get("visibility") != "public" or item.get("package_type") != "container":
            continue
        owner = item.get("owner", {}).get("login", "")
        if owner.lower() != ACCOUNT:
            raise SourceError("identity_mismatch")
        name = item["name"]
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9._/-]+", name):
            raise SourceError("invalid_package")
        repo = item.get("repository") or {}
        # Public image linked to a private repo must never reveal that association.
        associated = repository(repo.get("html_url")) if repo.get("private") is False else None
        if name in identities:
            if identities[name] != associated:
                raise SourceError("ambiguous_identity")
            continue
        identities[name] = associated
        endpoint = f"https://api.github.com/users/{ACCOUNT}/packages/container/{quote(name, safe='')}/versions"
        versions = client.pages(endpoint)
        normalized = []
        for version in versions:
            tags = version["metadata"]["container"]["tags"]
            if not isinstance(tags, list) or any(not isinstance(t, str) for t in tags):
                raise SourceError("malformed_response")
            normalized.append({"id": str(version["id"]), "tags": sorted(set(tags)),
                               "created_at": version["created_at"], "updated_at": version["updated_at"]})
        result.append({"name": name, "url": f"https://github.com/users/{ACCOUNT}/packages/container/package/{quote(name, safe='')}",
                       "image": f"ghcr.io/{ACCOUNT}/{name}", "repository": associated,
                       "updated_at": item["updated_at"], "versions": sorted(normalized, key=lambda v: v["id"]),
                       "api_url": endpoint})
    return sorted(result, key=lambda p: p["name"])


def github(client: Client, repo: str) -> dict:
    canonical = repository(repo)
    if not canonical:
        raise SourceError("invalid_repository")
    endpoint = "https://api.github.com/repos/" + canonical.split("github.com/")[1]
    info = client.get(endpoint)
    if info.get("private") is not False or repository(info.get("html_url")) != canonical:
        raise SourceError("not_public")
    releases = client.pages(endpoint + "/releases")
    releases = list({r["id"]: r for r in releases if r.get("draft") is False}.values())
    # Non-draft prereleases are included in the release/asset totals.
    assets = {a["id"]: count(a["download_count"]) for r in releases for a in r["assets"]}
    downloads = sum(assets.values())
    stable = [r for r in releases if r.get("prerelease") is False]
    latest = max(stable, key=lambda r: r["published_at"], default=None)
    return {"repository": canonical, "url": canonical, "api_url": endpoint,
            "stars": count(info["stargazers_count"]), "forks": count(info["forks_count"]),
            "release_count": len(releases), "release_asset_downloads": downloads,
            "latest_release": ({"tag": latest["tag_name"], "published_at": latest["published_at"]}
                               if latest else None),
            "period": {"kind": "snapshot_public_releases"}}
