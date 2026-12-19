"""Shared direct-request and exact configured-route accounting."""
from datetime import datetime
from audit_route_preflight import route_key
from audit_workspace import artifact_exists

# Clinical receipt methods are explicit, not guessed from a search result's URL.
DIRECT_METHODS = {"shell_curl", "curl", "native_curl", "web_open", "direct_public_web_open",
                  "shell_requests", "requests", "urllib", "shell_urllib", "httpx", "shell_httpx"}


def actual_request(attempt):
    return attempt.get("method") in DIRECT_METHODS


def stamp(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result if result.tzinfo else None
    except (ValueError, AttributeError, TypeError):
        return None


def in_window(attempt, start, end):
    completed = stamp(attempt.get("completed_at"))
    begun = stamp(attempt["started_at"]) if "started_at" in attempt else completed
    return bool(completed and begun and start <= begun <= completed <= end)


def configured_routes(row):
    return list(dict.fromkeys(url for url in [
        row.get("master_url"), *(row.get("fallback_urls") or []),
        *(row.get("official_fallback_urls") or [])] if url))


def recorded_result(a):
    if a.get("error") or a.get("barrier"):
        return True
    if a.get("method") in {"web_open", "direct_public_web_open"}:
        return a.get("web_result") == "usable_primary_content"
    status = a.get("http_status", a.get("status"))
    return type(status) is int and 100 <= status <= 599


def attempt_errors(source, start, end, root, *, strict):
    errors = []
    actual = []
    for a in source.get("attempted_urls", []):
        method = a.get("method")
        if actual_request(a):
            actual.append(a)
            if not in_window(a, start, end):
                errors.append(f"request outside execution window: {a.get('url')}")
            if strict and not recorded_result(a):
                errors.append(f"direct request lacks an observed response or error: {a.get('url')}")
            if strict and (not a.get("url") or not a.get("evidence_file")
                           or not artifact_exists(root / a["evidence_file"])):
                errors.append(f"direct request lacks saved evidence: {a.get('url')}")
        elif method != "restriction_review_no_request" and (strict or method and "search" in method):
            errors.append(f"non-request method in attempted_urls: {method}")
        elif method == "restriction_review_no_request" and strict:
            errors.append("restriction dispositions belong in withheld_routes, not attempted_urls")
    if strict and source.get("opened_this_run") is not bool(actual):
        errors.append("opened_this_run must reflect actual direct requests")
    return errors


def route_coverage(routes, source, restrictions, root, start, end):
    attempted = set()
    for a in source.get("attempted_urls", []):
        if (actual_request(a) and recorded_result(a) and in_window(a, start, end)
                and a.get("url") and a.get("evidence_file")
                and artifact_exists(root / a["evidence_file"])):
            attempted.add(route_key(a["url"]))
    # A current explicit disposition must match an existing, evidenced exact
    # do-not-request rule. A search or a generic institution-level hold is not one.
    held = {route_key(r["url"]): r for r in restrictions if r.get("do_not_retry") is True}
    withheld = set()
    for a in source.get("withheld_routes", []):
        key = route_key(a["url"])
        restriction = held.get(key)
        if (restriction and a.get("restriction_url") == restriction["url"]
                and a.get("origin") == restriction.get("origin")
                and a.get("observed_at") == restriction.get("observed_at")
                and a.get("origin") and artifact_exists(root / a["origin"])):
            withheld.add(key)
    return [url for url in routes if route_key(url) not in attempted | withheld]
