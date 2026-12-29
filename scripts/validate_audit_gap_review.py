#!/usr/bin/env python3
"""Validate per-source gap diagnosis without changing the strict coverage result."""
import argparse
from collections import Counter
import json
from pathlib import Path
from audit_source_routes import actual_request
from audit_workspace import artifact_exists

CATEGORIES = {
    "source_unavailable", "roster_unestablished", "freshness_uncertain",
    "discovery_source_not_trial_roster", "protocol_uncertainty",
}
ASSESSMENTS = {"external_blocker", "executor_unfinished", "not_established"}


def documented_undated_hold(entry, sid, root):
    """Only the ledger can establish an inherited prohibition with unknown original time."""
    ledger = root / "data/source_access_restrictions.json"
    if entry.get("observed_at") is not None or not ledger.is_file():
        return False
    for rule in json.loads(ledger.read_text(encoding="utf-8")).get("routes", []):
        scope = rule.get("confirmed_historical_exact_scope_ref")
        historical = rule.get("historical_scope")
        owner = rule.get("source_id", historical.get("source_id") if isinstance(historical, dict) else None)
        if (sid and rule.get("do_not_retry") is True and owner == sid
                and rule.get("url") == entry["url"] == entry["restriction_url"]
                and rule.get("origin") == entry["origin"]
                and rule.get("observed_at") is None and rule.get("observed_at_note")
                and scope and artifact_exists(root / rule["origin"]) and artifact_exists(root / scope)):
            return True
    return False


def validate(review, receipt, root=Path(__file__).resolve().parents[1]):
    errors = []
    gaps = {r["source_id"]: r for r in receipt["sources"] if not r.get("content_sufficient")}
    rows = review.get("rows", [])
    ids = [r.get("source_id") for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != set(gaps):
        errors.append("review must cover each insufficient source exactly once")
    if review.get("original_run_id") != receipt.get("run_id"):
        errors.append("review and receipt run IDs differ")
    external_rows = [r for r in rows if r.get("processing_assessment") == "external_blocker"]
    completion_text_counts = Counter(
        str((r.get("completion_decision") or {}).get("available_reconciliation_done_evidence", "")).strip()
        for r in external_rows
    )
    for row in rows:
        sid = row.get("source_id")
        if row.get("category") not in CATEGORIES:
            errors.append(f"{sid}: unknown gap category")
        assessment = row.get("processing_assessment")
        if assessment not in ASSESSMENTS:
            errors.append(f"{sid}: missing processing assessment")
        for key in ("question", "reason", "next_action"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                errors.append(f"{sid}: missing {key}")
        evidence = row.get("evidence", {})
        source = gaps.get(sid, {})
        recorded = {a.get("url") for a in source.get("attempted_urls", [])
                    if a.get("url") and (not a.get("method") or actual_request(a))}
        urls = evidence.get("attempted_urls")
        withheld = {a.get("url") for a in source.get("withheld_routes", [])
                    if a.get("url") and a.get("origin") and a.get("restriction_url")
                    and (a.get("observed_at") or documented_undated_hold(a, sid, root))}
        withheld_urls = evidence.get("withheld_urls", [])
        # Exact restrictions are separately verified against the persisted ledger by
        # the execution gate; this review must not call them direct visits.
        explicit_withheld = (isinstance(withheld_urls, list) and bool(withheld_urls)
                             and set(withheld_urls) <= withheld and urls == []
                             and source.get("opened_this_run") is False and not recorded)
        # An interruption before a request must stay distinguishable from an
        # external blocker or a source with actual attempt evidence.
        explicitly_unvisited = (
            source.get("opened_this_run") is False and not source.get("processing_complete")
            and not recorded and urls == []
            and assessment in {"executor_unfinished", "not_established"}
        )
        actual_attempts = isinstance(urls, list) and bool(urls) and set(urls) <= recorded
        if evidence.get("source_id") != sid or not (explicitly_unvisited or actual_attempts or explicit_withheld):
            errors.append(f"{sid}: evidence must reference actual receipt attempts or document an unvisited gap")
        if assessment == "external_blocker":
            if source.get("withheld_routes") and set(withheld_urls) != withheld:
                errors.append(f"{sid}: external blocker must identify every withheld route")
            # A partial label alone is never evidence that all available work finished.
            decision = row.get("completion_decision", {})
            for key in ("remaining_fact", "routes_exhausted_evidence", "available_reconciliation_done_evidence"):
                if not decision.get(key):
                    errors.append(f"{sid}: external blocker lacks {key}")
            completion = str(decision.get("available_reconciliation_done_evidence", "")).strip()
            if completion and completion_text_counts[completion] > 1:
                errors.append(f"{sid}: repeated blanket reconciliation text is not source-specific completion proof")
            if "All configured master/fallback routes were attempted today or withheld only" in completion:
                errors.append(f"{sid}: route-attempt coverage is not proof of available reconciliation")
            if row.get("unperformed_steps"):
                errors.append(f"{sid}: external blocker still has unperformed executor steps")
        if assessment in ("not_established", "executor_unfinished") and gaps.get(sid, {}).get("processing_complete") is True:
            errors.append(f"{sid}: incomplete or unconfirmed processing cannot be marked complete")
        if assessment == "executor_unfinished" and not row.get("unperformed_steps"):
            errors.append(f"{sid}: executor unfinished lacks specific steps")
    summary = {
        "gap_total": len(gaps),
        "categories": dict(Counter(r.get("category") for r in rows)),
        "processing_assessments": dict(Counter(r.get("processing_assessment") for r in rows)),
        "processing_completion": "NOT_VERIFIED" if any(r.get("processing_assessment") == "not_established" for r in rows)
        else "INCOMPLETE" if any(r.get("processing_assessment") == "executor_unfinished" for r in rows)
        else "EXTERNAL_GAPS_ONLY",
        "strict_coverage_status": "INCOMPLETE" if gaps else "PASS",
    }
    return errors, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    errors, summary = validate(json.loads(args.review.read_text()), json.loads(args.receipt.read_text()))
    print(json.dumps({"review_validation": "FAIL" if errors else "PASS", "errors": errors, **summary}, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
