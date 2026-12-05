#!/usr/bin/env python3
"""Report saved exact-route restrictions before direct audit requests; no network."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESTRICTIONS = ROOT / "data" / "source_access_restrictions.json"
UNRESERVED = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~"


def route_key(url):
    parts = urlsplit(url.strip())
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
        raise ValueError("expected a public HTTP(S) URL without credentials")
    path = re.sub(
        r"%[0-9a-fA-F]{2}",
        lambda m: c if (c := chr(int(m[0][1:], 16))) in UNRESERVED else m[0].upper(),
        parts.path,
    ).rstrip("/") or "/"
    query = tuple(sorted(
        (name, value)
        for name, value in parse_qsl(parts.query, keep_blank_values=True)
        if not name.lower().startswith("utm_")
        and name.lower() not in {"fbclid", "gclid"}
        and (name.lower(), value) != ("ref", "gallery")
    ))
    port = parts.port if parts.port not in {80, 443} else None
    return (parts.hostname.rstrip(".").removeprefix("www."), port, path, query)


def decide(urls, restrictions):
    held = {route_key(row["url"]): row for row in restrictions if row.get("do_not_retry") is True}
    rows = []
    for url in urls:
        try:
            row = held.get(route_key(url))
        except ValueError as exc:
            rows.append({"url": url, "decision": "invalid_url", "reason": str(exc)})
            continue
        if row:
            rows.append({"url": url, "decision": "do_not_request", "original_url": row["url"],
                         "observed_at": row.get("observed_at"), "origin": row.get("origin")})
        else:
            rows.append({"url": url, "decision": "no_saved_exact_restriction"})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+", help="one or more direct official URLs")
    args = parser.parse_args()
    restrictions = json.loads(DEFAULT_RESTRICTIONS.read_text(encoding="utf-8"))["routes"]
    rows = decide(args.urls, restrictions)
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return int(any(row["decision"] != "no_saved_exact_restriction" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
