#!/usr/bin/env python3
"""Indexed handoff of exact prior discovery decisions, not current clinical evidence.

The per-day remote journal and immutable checkpoint ledgers are the persistent
store. Freeze their references at initialization; never reclassify a URL based
only on its age, hostname, or a search snippet. Old runs are not rewritten.
"""
from __future__ import annotations

import argparse
import copy
from collections import defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

from audit_workspace import artifact_bytes, artifact_exists
from audit_route_preflight import route_key

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_STATES = {"NOT_TREATMENT", "CLOSED_CONFIRMED", "DUPLICATE", "VERIFIED_EXISTING"}
ARCHIVE_KINDS = {"published_paper", "dated_news", "past_event",
                 "conference_abstract", "fixed_results_report"}
REUSED = "HISTORICAL_REUSED"


def read(path):
    return json.loads(artifact_bytes(path))


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def stamp(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt if dt.utcoffset() is not None else None
    except (AttributeError, TypeError, ValueError):
        return None


def safe_ref(value):
    return (isinstance(value, str)
            and value.startswith("research/audit-runs/")
            and not Path(value).is_absolute()
            and all(p not in ("", ".", "..") for p in value.split("/")))


def freeze_history(root, now, run_id):
    """Freeze only journal-selected, digest-verified review ledgers.

    Incomplete earlier audits can contain individual valid decisions; this
    does not certify the whole earlier audit. Unreadable history is visible
    and cannot authorize reuse. Do not check out historical run directories.
    """
    ledgers, gaps = [], []
    for journal in sorted((root / "research/audit-control").glob("????-??-??.json")):
        if journal.stem >= now.date().isoformat():
            continue
        path = None
        try:
            record = read(journal)
            path = record.get("checkpoint")
            if not path:
                continue
            if not safe_ref(path):
                raise ValueError("unsafe checkpoint path")
            manifest = read(root / path)
            checkpoint = Path(path)
            if (checkpoint.name != "checkpoint.json"
                    or checkpoint.parent.parent.name != record.get("run_id")
                    or manifest.get("run_id") != record.get("run_id")
                    or manifest.get("segment") != checkpoint.parent.name
                    or manifest.get("status") != "INCOMPLETE"
                    or manifest.get("accounting") != "CHECKPOINT_ONLY"
                    or manifest.get("queue_updated") is not False):
                raise ValueError("checkpoint identity/accounting mismatch")
            captured = stamp(manifest.get("captured_at"))
            if not captured or captured >= now or record.get("run_id") == run_id:
                raise ValueError("not an earlier captured review")
            ref = str(checkpoint.parent / "execution-review.json")
            raw = artifact_bytes(root / ref)
            expected = manifest.get("files", {}).get("execution-review.json")
            if sha(raw) != expected:
                raise ValueError("review ledger digest mismatch")
            review = json.loads(raw)
            if review.get("run_id") != record["run_id"] or not isinstance(review.get("leads"), list):
                raise ValueError("review ledger identity/shape mismatch")
            ledgers.append({"review_ref": ref, "sha256": expected,
                            "run_id": record["run_id"], "captured_at": captured.isoformat()})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            gaps.append({"journal": journal.name, "checkpoint": path, "reason": str(exc)})
    frozen = {"version": 1, "ledgers": ledgers, "unavailable": gaps}
    index = root / "data/audit_discovery_manual_history.json"
    if index.is_file():
        try:
            manual = read(index)
            if manual.get("version") != 1 or not isinstance(manual.get("reviews"), list):
                raise ValueError("invalid manual archival index")
            verified = []
            seen = set()
            for item in manual["reviews"]:
                try:
                    captured = stamp(item.get("captured_at"))
                    if not captured or captured >= now:
                        continue
                    if item["review_ref"] in seen:
                        raise ValueError("duplicate manual archive review")
                    read_manual_triage(root, item)
                    verified.append(item)
                    seen.add(item["review_ref"])
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    gaps.append({"manual_review": item.get("review_ref"), "reason": str(exc)})
            frozen["manual_reviews"] = verified
        except (OSError, ValueError, KeyError, TypeError) as exc:
            gaps.append({"manual_index": str(index.relative_to(root)), "reason": str(exc)})
    return frozen


def read_manual_triage(root, item):
    """Read a digest-bound documentary comparison, never a new clinical ledger."""
    ref = item["review_ref"]
    if (not safe_ref(ref) or not re.fullmatch(r"manual-archive-triage-[0-9A-Za-z-]+", item["run_id"])
            or ref != f"research/audit-runs/{item['run_id']}/archive-review.json"):
        raise ValueError("unsafe manual archive reference")
    raw = artifact_bytes(root / ref)
    if sha(raw) != item["sha256"]:
        raise ValueError("manual archive review digest mismatch")
    obj = json.loads(raw)
    if (obj.get("version") != 1 or obj.get("scope") != "historical_document_only"
            or obj.get("run_id") != item["run_id"] or obj.get("captured_at") != item["captured_at"]
            or not isinstance(obj.get("rows"), list)):
        raise ValueError("invalid manual archival review identity")
    source = obj.get("source_review_ref")
    checkpoint = obj.get("source_checkpoint")
    if (not safe_ref(source) or not safe_ref(checkpoint)
            or Path(checkpoint).name != "checkpoint.json"
            or source != str(Path(checkpoint).parent / "execution-review.json")):
        raise ValueError("invalid manual source checkpoint")
    source_digest = sha(artifact_bytes(root / source))
    manifest = read(root / checkpoint)
    if (source_digest != obj["source_review_sha256"]
            or source_digest != manifest.get("files", {}).get("execution-review.json")):
        raise ValueError("manual source review digest mismatch")
    urls = set()
    for row in obj["rows"]:
        url = row.get("url")
        if not isinstance(url, str) or url in urls:
            raise ValueError("invalid/duplicate manual archival URL")
        urls.add(url)
        if row.get("triage") == "ARCHIVE_PRECHECKED":
            spec = row.get("historical_reuse", {})
            if (row.get("source_review_ref") != source or row.get("source_review_sha256") != source_digest
                    or spec.get("document_kind") not in ARCHIVE_KINDS
                    or spec.get("scope") != "historical_document_only"
                    or spec.get("current_visit") is not False or spec.get("new_primary_signal") is not False):
                raise ValueError("invalid prechecked archival comparison")
    return obj


def manual_triage_hints(root, frozen):
    hints = {}
    for item in sorted(frozen.get("manual_reviews", []), key=lambda x: stamp(x["captured_at"])):
        obj = read_manual_triage(root, item)
        for row in obj["rows"]:
            hints[row["url"]] = {**row, "manual_review_ref": item["review_ref"],
                                 "manual_compared_at": item["captured_at"]}
    return hints


def prepare_manual_reuse(lead, hint, history, baseline, review, root, protected):
    """Construct a ready-to-use row only if the next *current* hit passes the gate.

    Manual comparisons never enter clinical history, change a date, or supersede
    new decisions. Unseen intervening history forces explicit review.
    """
    if hint.get("triage") != "ARCHIVE_PRECHECKED" or lead.get("title") != hint.get("title"):
        return None
    if lead.get("disposition") not in (None, "PENDING_EVIDENCE"):
        return None
    selected, later = archive_candidate(history.get(lead["url"], []))
    spec = copy.deepcopy(hint["historical_reuse"])
    if not selected or selected["review_ref"] != spec["prior_review_ref"]:
        return None
    refs = [item["review_ref"] for item in later]
    known = spec.get("intervening_review_refs", []) + [hint["source_review_ref"]]
    if refs != known:
        return None
    if later[-1]["decision"].get("reason") != hint["source_row_reason"]:
        return None
    spec["intervening_review_refs"] = refs
    spec["intervening_comparison"] = (spec.get("intervening_comparison", "") +
        " Manual archival review compared the source checkpoint's pending row: " +
        hint["source_row_reason"] + " No new document/cohort established by that exact hit.")
    spec["comparison"] += (" Next saved query returns the same exact URL and title; "
                           "manual documentary comparison: " + hint["manual_review_ref"])
    prepared = {**lead, "disposition": REUSED, "reason": spec["comparison"],
                "historical_reuse": spec, "unperformed_steps": []}
    if validate_reuse(prepared, history, baseline, review, root, protected) is None:
        return prepared
    return None


def load_history(root, frozen, urls=None):
    """Read verified ledgers; collect actual prior decisions in date order.

    A historical replay is not a fresh decision and cannot refresh its date.
    Exact URL matching intentionally preserves query, fragment and cohort
    distinctions. A normalized hostname is never study identity.
    """
    if (not isinstance(frozen, dict) or frozen.get("version") != 1
            or not isinstance(frozen.get("ledgers"), list)):
        raise ValueError("invalid frozen discovery history")
    result, seen = defaultdict(list), set()
    for item in sorted(frozen["ledgers"], key=lambda x: stamp(x["captured_at"])):
        ref = item["review_ref"]
        if not safe_ref(ref) or ref in seen:
            raise ValueError("invalid/duplicate historical review reference")
        seen.add(ref)
        raw = artifact_bytes(root / ref)
        if sha(raw) != item.get("sha256"):
            raise ValueError(f"historical review changed: {ref}")
        review = json.loads(raw)
        if review.get("run_id") != item["run_id"]:
            raise ValueError(f"historical review run mismatch: {ref}")
        rows = review["leads"]
        counts = defaultdict(int)
        for row in rows:
            counts[row.get("url")] += 1
        for row in rows:
            url = row.get("url")
            if not url or counts[url] != 1 or (urls is not None and url not in urls):
                continue
            if row.get("disposition") == REUSED:
                continue
            result[url].append({"review_ref": ref, "run_id": item["run_id"],
                                "captured_at": item["captured_at"], "decision": row})
    return dict(result)


def current_hit_refs(review, lead):
    """Only saved current discovery responses may establish a repeated hit."""
    refs = {r for q in review.get("discovery_queries", []) for r in q.get("evidence_refs", [])}
    return sorted(set(lead.get("evidence_refs", [])) & refs)


def contains_url(root, ref, url):
    # Search responses are retained raw. The exact URL must occur in those bytes
    # (or in their JSON escaped representation); a search ref is not a visit.
    raw = artifact_bytes(root / ref)
    quoted = json.dumps(url, ensure_ascii=True)[1:-1].encode()
    boundary = rb"(?=$|[\s\"'<>),;\]])"
    return any(re.search(re.escape(value) + boundary, raw) for value in (url.encode(), quoted))


def protected_routes(root, baseline):
    """An active/inventory route must still receive today's required checks."""
    paths = {route_key(url) for routes in baseline.get("source_routes_at_start", {}).values()
             for url in routes if url}
    catalog = root / "data/trials_base.json"
    if catalog.is_file():
        public = set(baseline.get("public_ids", []))
        for trial in read(catalog):
            if trial.get("id") in public and trial.get("url"):
                paths.add(route_key(trial["url"]))
    return paths


def archive_candidate(items):
    """Return latest settled decision and later generic pending rows, if any.

    This surfaces a previously completed document requeued as pending. A
    subsequent blocked/current decision or explicit new signal is not bypassed.
    The executor must compare every such pending row and its evidence.
    """
    for i in range(len(items) - 1, -1, -1):
        row = items[i]["decision"]
        if row.get("new_primary_signal") or row.get("deadline_crossed"):
            break
        if row.get("disposition") in ARCHIVE_STATES:
            return items[i], items[i + 1:]
        if row.get("disposition") != "PENDING_EVIDENCE":
            break
    return None, []


def validate_reuse(lead, history, baseline, review, root, protected):
    """Reuse only a specific already-adjudicated archival document.

    The executor explicitly compares the current hit to the old evidence and
    checks for new signals. The gate prevents unfounded replay, different URLs,
    current master/protocol routes, and claimed current visits.
    """
    url = lead.get("url")
    spec = lead.get("historical_reuse", {})
    if not isinstance(spec, dict):
        return "missing historical reuse details"
    if (spec.get("document_kind") not in ARCHIVE_KINDS
            or not spec.get("document_identity")
            or not spec.get("comparison")
            or spec.get("new_primary_signal") is not False
            or spec.get("scope") != "historical_document_only"
            or spec.get("current_visit") is not False
            or lead.get("unperformed_steps") != []
            or lead.get("new_primary_signal") or lead.get("deadline_crossed")):
        return "reuse needs archival document identity, current comparison, no new signal/visit, and no unperformed step"
    if not isinstance(url, str) or route_key(url) in protected:
        return "mandatory or public protocol route cannot use archival reuse"
    # Exact URL only. A later actual decision supersedes a stale exclusion.
    prior = history.get(url, [])
    if not prior:
        return "no earlier verified checkpoint decision for this exact URL"
    last, intervening = archive_candidate(prior)
    if not last:
        return "no settled prior archival decision; later evidence must be reconciled"
    if intervening:
        expected = [item["review_ref"] for item in intervening]
        if (spec.get("intervening_review_refs") != expected
                or not spec.get("intervening_comparison")):
            return "later pending history must be explicitly reconciled, not erased"
        if not all(item["decision"].get("evidence_refs")
                   and all(safe_ref(r) and artifact_exists(root / r)
                           for r in item["decision"]["evidence_refs"])
                   for item in intervening):
            return "intervening pending evidence unavailable"
    row = last["decision"]
    if (last["review_ref"] != spec.get("prior_review_ref")
            or row.get("disposition") != spec.get("prior_disposition")
            or row.get("disposition") not in ARCHIVE_STATES
            or not row.get("reason") or row.get("unperformed_steps") != []
            or row.get("new_primary_signal") or row.get("deadline_crossed")):
        return "latest actual prior decision is not a settled archival candidate"
    if (row.get("disposition") in {"DUPLICATE", "VERIFIED_EXISTING"}
            and (not row.get("identity_comparison") or not row.get("canonical_ids")
                 or not set(row["canonical_ids"]) <= set(baseline["catalog_ids"]))):
        return "historical canonical identity missing or no longer present"
    if row.get("disposition") == "CLOSED_CONFIRMED" and not row.get("primary_url"):
        return "prior closure lacks exact primary URL"
    refs = row.get("evidence_refs", [])
    if (not isinstance(refs, list) or not refs
            or not all(safe_ref(r) and artifact_exists(root / r) for r in refs)):
        return "prior decision evidence unavailable"
    if spec.get("prior_captured_at") != last["captured_at"]:
        return "original checkpoint date must be preserved"
    if (not isinstance(lead.get("evidence_refs"), list)
            or not all(safe_ref(r) and artifact_exists(root / r) for r in lead["evidence_refs"])):
        return "current discovery evidence missing or invalid"
    current = [r for r in current_hit_refs(review, lead)
               if safe_ref(r) and r.startswith(f"research/audit-runs/{baseline['run_id']}/")
               and artifact_exists(root / r)]
    if not current or not any(contains_url(root, ref, url) for ref in current):
        return "no exact repeated URL in saved current search response"
    # A changed headline is a material uncertainty, not a safe silent match.
    old_title, new_title = row.get("title"), lead.get("title")
    if old_title and new_title and old_title.strip() != new_title.strip():
        return "changed search title requires fresh reconciliation"
    if lead.get("primary_url") and lead["primary_url"] != row.get("primary_url"):
        return "different primary URL requires fresh reconciliation"
    if (not isinstance(lead.get("reason"), str) or not lead["reason"].strip()):
        return "missing explicit documentary reuse reason"
    return None


def exact_source_matches(baseline, urls, root):
    """List exact route/lead links before a batch creates a work queue."""
    from audit_source_routes import configured_routes
    routes = defaultdict(set)
    for sid, links in baseline.get("source_routes_at_start", {}).items():
        for url in links:
            if url in urls:
                routes[url].add(sid)
    inventory = root / "data/source_inventory.json"
    if inventory.is_file():
        for source in read(inventory)["sources"]:
            for url in configured_routes(source):
                if url in urls:
                    routes[url].add(source["id"])
    return [{"url": url, "source_ids": sorted(ids)} for url, ids in sorted(routes.items())]



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--review", type=Path, help="current execution-review or JSON list of lead URLs/rows")
    parser.add_argument("--out", type=Path, help="write candidate comparison JSON for executor")
    args = parser.parse_args()
    baseline = read(args.run_dir / "execution-baseline.json")
    review = read(args.review or args.run_dir / "execution-review.json")
    rows = review if isinstance(review, list) else review.get("leads", [])
    urls = {r if isinstance(r, str) else r.get("url") for r in rows}
    history = load_history(ROOT, baseline["discovery_history"], urls)
    protected = protected_routes(ROOT, baseline)
    hints = manual_triage_hints(ROOT, baseline["discovery_history"])
    current_rows = {r.get("url"): r for r in rows if isinstance(r, dict)}
    comparisons = []
    for url in sorted(history):
        items = history[url]
        last = items[-1]
        candidate, intervening = archive_candidate(items)
        hint = hints.get(url, {})
        prepared = (prepare_manual_reuse(current_rows[url], hint, history, baseline, review, ROOT, protected)
                    if url in current_rows and isinstance(review, dict) else None)
        comparisons.append({"url": url, "latest": last,
                            "manual_archive_triage": hint or None,
                            "prepared_historical_reuse": prepared,
                            "settled_archive_candidate": candidate,
                            "later_pending_decisions": intervening,
                            "prior_decision_count": len(items),
                            "archival_reuse_candidate": candidate is not None
                            and route_key(url) not in protected,
                            "required_current_route": route_key(url) in protected})
    matches = exact_source_matches(baseline, urls, ROOT)
    report = {"run_id": baseline["run_id"], "selected_urls": len(urls),
              "shared_exact_route_count": len(matches), "shared_exact_routes": matches,
              "previously_seen": len(comparisons),
              "archive_candidates_requiring_comparison": sum(x["archival_reuse_candidate"] for x in comparisons),
              "manual_prechecked_documents": sum(x["manual_archive_triage"] is not None
                  and x["manual_archive_triage"]["triage"] == "ARCHIVE_PRECHECKED" for x in comparisons),
              "prepared_historical_reuse_rows": sum(x["prepared_historical_reuse"] is not None for x in comparisons),
              "unavailable_prior_ledgers": baseline["discovery_history"].get("unavailable", []),
              "comparisons": comparisons}
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(output)
        print(json.dumps({k: v for k, v in report.items() if k not in {"comparisons", "shared_exact_routes"}}, ensure_ascii=False, indent=2))
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
