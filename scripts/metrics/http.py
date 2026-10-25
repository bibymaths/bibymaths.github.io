"""Bounded, origin-scoped HTTP access; errors never include response bodies or tokens."""
from __future__ import annotations

import json
import re
import socket
import time
from collections.abc import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ALLOWED_HOSTS = {"pypi.org", "pypistats.org", "zenodo.org", "api.github.com"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SourceError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


class Client:
    def __init__(self, github_token: str = "", packages_token: str = "", *,
                 attempts: int = 3, timeout: float = 20,
                 opener: Callable | None = None, sleep: Callable = time.sleep):
        self.github_token = github_token
        self.packages_token = packages_token
        self.attempts = attempts
        self.timeout = timeout
        self.opener = opener or build_opener(NoRedirect).open
        self.sleep = sleep
        self.last_stats_request = 0.0
        self.page_links: dict[str, bool | None] = {}

    def get(self, url: str) -> dict | list:
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS
                or parsed.username or parsed.password or parsed.port):
            raise SourceError("unsafe_endpoint")
        headers = {"Accept": "application/json", "User-Agent": "bibymaths-research-metrics/1.0"}
        if parsed.hostname == "api.github.com":
            headers.update({"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
            token = self.packages_token if "/packages" in parsed.path else self.github_token
            if token:
                headers["Authorization"] = f"Bearer {token}"
        for attempt in range(self.attempts):
            if parsed.hostname == "pypistats.org":
                self.sleep(max(0.0, 1.1 - (time.monotonic() - self.last_stats_request)))
                self.last_stats_request = time.monotonic()
            try:
                with self.opener(Request(url, headers=headers), timeout=self.timeout) as response:
                    # Do not permit credentials to be forwarded via API redirects.
                    if urlsplit(response.geturl()).netloc != parsed.netloc:
                        raise SourceError("redirected_endpoint")
                    body = response.read(16 * 1024 * 1024 + 1)
                    if len(body) > 16 * 1024 * 1024:
                        raise SourceError("response_too_large")
                    result = json.loads(body)
                    if not isinstance(result, (dict, list)):
                        raise SourceError("malformed_response")
                    link = getattr(response, "headers", {}).get("Link")
                    self.page_links[url] = bool(re.search(r';\s*rel="next"', link)) if link is not None else None
                    return result
            except HTTPError as exc:
                status = exc.code
                limited = status == 429 or (status == 403 and (
                    exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")))
                if status == 404:
                    raise SourceError("not_found") from None
                if status in (401, 403) and not limited:
                    raise SourceError("access_denied") from None
                if not limited and status < 500:
                    raise SourceError(f"http_{status}") from None
                code = "rate_limited" if limited else "upstream_error"
                try:
                    wait = max(float(exc.headers.get("Retry-After", 0)),
                               float(exc.headers.get("X-RateLimit-Reset", 0)) - time.time())
                except (TypeError, ValueError):
                    wait = 0
                if wait > 30:
                    raise SourceError(code) from None
            except (URLError, TimeoutError, socket.timeout, ConnectionError, OSError):
                code, wait = "network_error", 0
            except (ValueError, UnicodeError):
                raise SourceError("malformed_response") from None
            if attempt + 1 == self.attempts:
                raise SourceError(code)
            self.sleep(max(2 ** attempt, wait))
        raise SourceError("retry_exhausted")

    def pages(self, base: str, params: dict | None = None, *, zenodo: bool = False) -> list[dict]:
        """Explicit page iteration avoids trusting remote pagination URLs."""
        params = dict(params or {})
        size = 25 if zenodo else 100
        records: list[dict] = []
        for page in range(1, 101):
            query = {**params, "page": page, "size" if zenodo else "per_page": size}
            url = base + "?" + urlencode(query)
            result = self.get(url)
            if zenodo:
                try:
                    hits = result["hits"]
                    batch = hits["hits"]
                    total = hits["total"]
                    if isinstance(total, dict):
                        if total.get("relation") != "eq":
                            raise SourceError("incomplete_pagination")
                        total = total["value"]
                    if type(total) is not int or total < 0:
                        raise SourceError("malformed_response")
                except (TypeError, KeyError):
                    raise SourceError("malformed_response") from None
            else:
                batch = result
            if not isinstance(batch, list) or any(not isinstance(row, dict) for row in batch):
                raise SourceError("malformed_response")
            records.extend(batch)
            if zenodo and len(records) >= total:
                return records
            next_link = self.page_links.get(url)
            if not zenodo and (next_link is False or (next_link is None and len(batch) < size)):
                return records
            if not batch:
                raise SourceError("incomplete_pagination")
        raise SourceError("pagination_limit")
