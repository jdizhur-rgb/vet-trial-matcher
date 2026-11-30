#!/usr/bin/env python3
"""Validate owner-facing study links in the effective active catalog.

Checks both the direct study URL (`url`) and the optional Veterinary Clinical
Trials Registry URL (`registry_url`). Hard-dead links (malformed, 404, 410)
fail the check. Bot-blocked/rate-limited/transient responses are reported as
uncertain so they can be reviewed without creating false dead-link failures.
Routes already recorded as no-retry are not requested. This validator uses
the same active-treatment semantics as the Finder.
"""
from __future__ import annotations

import json
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT))
from seo.catalog_selection import current_public  # noqa: E402
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)
TIMEOUT = 20
MAX_WORKERS = 12


def load_effective() -> list[dict]:
    rows = json.loads((DATA / "trials_base.json").read_text(encoding="utf-8"))
    return current_public(rows)


def exact_route(url: str) -> str:
    try:
        parsed = urllib.parse.urlsplit(url.strip())
    except ValueError:
        return url.strip()
    return urllib.parse.urlunsplit(
        (parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"), parsed.query, "")
    )


def restricted_routes(data: object) -> frozenset[str]:
    if isinstance(data, dict):
        own = (
            {exact_route(data["url"])}
            if data.get("do_not_retry") is True and isinstance(data.get("url"), str)
            else set()
        )
        return frozenset(own).union(*(restricted_routes(value) for value in data.values()))
    if isinstance(data, list):
        return frozenset().union(*(restricted_routes(value) for value in data))
    return frozenset()


class RestrictedRoute(Exception):
    pass


class RestrictionAwareRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, restricted: frozenset[str]):
        self.restricted = restricted

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if exact_route(newurl) in self.restricted:
            raise RestrictedRoute(f"redirect target withheld by exact no-retry rule: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_url(url: str, restricted: frozenset[str]) -> tuple[str, str]:
    if exact_route(url) in restricted:
        return "restricted", "no request: exact route marked do_not_retry"
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError:
        return "dead", "malformed URL"
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return "dead", "malformed URL"

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
        method="GET",
    )
    try:
        opener = urllib.request.build_opener(RestrictionAwareRedirect(restricted))
        with opener.open(req, timeout=TIMEOUT) as resp:
            status = getattr(resp, "status", 200) or 200
            final_url = resp.geturl()
            if 200 <= status < 400:
                return "ok", f"HTTP {status} -> {final_url}"
            return "uncertain", f"HTTP {status}"
    except RestrictedRoute as exc:
        return "restricted", str(exc)
    except urllib.error.HTTPError as exc:
        if exc.code in {404, 410}:
            return "dead", f"HTTP {exc.code}"
        if exc.code in {401, 403, 405, 429}:
            return "uncertain", f"HTTP {exc.code} (site may block automated checks)"
        if 400 <= exc.code < 500:
            return "dead", f"HTTP {exc.code}"
        return "uncertain", f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, socket.timeout) as exc:
        return "uncertain", f"network error: {exc}"
    except Exception as exc:
        return "uncertain", f"unexpected error: {exc}"


def main() -> int:
    rows = load_effective()
    restrictions = restricted_routes(
        json.loads((DATA / "source_access_restrictions.json").read_text(encoding="utf-8"))
    )
    targets: list[tuple[str, str, str]] = []
    missing_direct = []

    for row in rows:
        rid = str(row.get("id") or "?")
        title = str(row.get("title") or "")
        direct = str(row.get("url") or "").strip()
        registry = str(row.get("registry_url") or "").strip()

        if not direct and not registry:
            missing_direct.append((rid, title))
            continue

        for field, url in (("registry_url", registry), ("url", direct)):
            if not url:
                continue
            targets.append((rid, field, url))

    # Network latency must not make this audit take one timeout per link.
    # A bounded pool keeps the run fast without flooding source sites.
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = executor.map(lambda target: check_url(target[2], restrictions), targets)
        checks = [
            (state, rid, field, url, detail)
            for (rid, field, url), (state, detail) in zip(targets, results)
        ]

    dead = [x for x in checks if x[0] == "dead"]
    uncertain = [x for x in checks if x[0] == "uncertain"]
    restricted = [x for x in checks if x[0] == "restricted"]
    ok = [x for x in checks if x[0] == "ok"]

    print(f"ACTIVE_RECORDS {len(rows)}")
    print(f"LINKS_OK {len(ok)}")
    print(f"LINKS_UNCERTAIN {len(uncertain)}")
    print(f"LINKS_DEAD {len(dead)}")
    print(f"LINKS_RESTRICTED_NOT_REQUESTED {len(restricted)}")
    print(f"ACTIVE_RECORDS_WITHOUT_ANY_LINK {len(missing_direct)}")

    for state, rid, field, url, detail in checks:
        print(f"{state.upper()}\t{rid}\t{field}\t{detail}\t{url}")
    for rid, title in missing_direct:
        print(f"MISSING\t{rid}\tno owner-facing study link\t{title}")

    if dead or missing_direct:
        print("TRIAL_LINK_VALIDATION_FAILED", file=sys.stderr)
        return 1
    print("TRIAL_LINK_VALIDATION_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
