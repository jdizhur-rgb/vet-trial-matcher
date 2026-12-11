#!/usr/bin/env python3
"""Check saved exact-route restrictions and detect captured denials; no network."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESTRICTIONS = ROOT / "data" / "source_access_restrictions.json"
UNRESERVED = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._~"


def detect_access_barrier(http_status, payload):
    """Identify a denial or challenge even if the server labels it 200."""
    if http_status in {401, 403, 407, 451}:
        return "explicit_http_denial"
    body = payload[:150_000].lower()
    if b'id="challenge-form"' in body or b'<title>just a moment' in body:
        return "interactive_challenge"
    if (b'id="cookie-required"' in body and b'id="cookie-domain"' in body
            and b'const challengeid' in body):
        return "cookie_challenge"
    if len(payload) < 2_000 and b'http-equiv="refresh"' in body and b'/.well-known/sgcaptcha/' in body:
        return "siteground_challenge"
    # An ordinary Imperva resource can coexist with real page content. An
    # incident message or minimal noindex bootstrap is a different response.
    if b'/_incapsula_resource?' in body and (
        b'incapsula incident id' in body
        or (len(payload) < 2_000 and b'noindex' in body and b'nofollow' in body)
    ):
        return "imperva_challenge"
    return None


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


def captured_response(http_status, payload, expected_sha256=None):
    """Do not classify a capture that no longer matches the attempt ledger."""
    sha256 = hashlib.sha256(payload).hexdigest()
    matches = None if expected_sha256 is None else sha256 == expected_sha256
    return {"http_status": http_status, "sha256": sha256, "sha256_matches": matches,
            "barrier": detect_access_barrier(http_status, payload) if matches is not False else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="*", help="one or more direct official URLs")
    parser.add_argument("--response-body", type=Path, help="captured response file, without fetching it")
    parser.add_argument("--http-status", type=int, help="final HTTP status for --response-body")
    parser.add_argument("--expected-sha256", help="recorded body digest for this particular attempt")
    args = parser.parse_args()
    if args.response_body is not None or args.http_status is not None or args.expected_sha256 is not None:
        if args.urls or args.response_body is None or args.http_status is None:
            parser.error("use --response-body FILE and --http-status NUMBER together, without URLs")
        if args.expected_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", args.expected_sha256):
            parser.error("--expected-sha256 must be a lowercase hexadecimal SHA-256 digest")
        result = captured_response(args.http_status, args.response_body.read_bytes(), args.expected_sha256)
        print(json.dumps(result))
        return int(result["barrier"] is not None or result["sha256_matches"] is False)
    if not args.urls:
        parser.error("provide at least one URL or a captured response")
    restrictions = json.loads(DEFAULT_RESTRICTIONS.read_text(encoding="utf-8"))["routes"]
    rows = decide(args.urls, restrictions)
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return int(any(row["decision"] != "no_saved_exact_restriction" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
