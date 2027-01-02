#!/usr/bin/env python3
"""Current-evidence and durable-work gate; never fetches sites or grants access.

init RUN_DIR freezes IDs/queues and creates an UNREVIEWED execution-review.json.
preview RUN_DIR --receipt RECEIPT checks work saved so far without finalizing.
check RUN_DIR --receipt RECEIPT validates decisions; --queue-out PATH persists the
validated unresolved handoff. PASS validates the accounting, not medical truth.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from seo.catalog_selection import current_public

REGIONS = {"USA", "Canada", "UK", "continental Europe", "Latin America Caribbean",
           "Australia New Zealand", "East Asia", "South Asia", "Southeast Asia",
           "Middle East", "North Africa", "sub-Saharan Africa"}
PASSES = {"current_undated", "recent_seven_days"}
LEAD_STATES = {"ADDED", "VERIFIED_EXISTING", "DUPLICATE", "CLOSED_CONFIRMED",
               "NOT_TREATMENT", "PENDING_EVIDENCE", "BLOCKED", "SOURCE_INDEX_REVIEWED"}
RESOLVED_STATES = {"RESOLVED", "POLICY_RESOLVED"}
ISSUE_STATES = RESOLVED_STATES | {"OPEN_AVAILABLE", "BLOCKED", "DEFERRED", "OWNER_DECISION"}
ISSUE_KINDS = {"full_protocol", "independent_selection", "protocol_identity"}



def discovery_work_priority(leads):
    """Ordering hint only; never settles a lead or changes gate accounting.

    Only explicitly inherited, still-unreviewed candidates are put in the
    backlog bucket. An explicit new/recheck signal takes precedence. All
    current search results must be screened, including exact repeat URLs.
    """
    current, inherited = [], []
    for lead in leads:
        if lead.get("disposition") != "PENDING_EVIDENCE":
            continue
        entry = {"url": lead.get("url"), "next_steps": lead.get("unperformed_steps", [])}
        if (str(lead.get("reason", "")).startswith("Inherited unresolved candidate;")
                and not lead.get("history_recheck_reason")):
            inherited.append(entry)
        else:
            current.append(entry)
    return {
        "current_or_uncategorized": current,
        "inherited_unreviewed": inherited,
        "current_count": len(current), "inherited_count": len(inherited),
        "ordering_only": True,
        "instruction": ("Screen all current search signals first, including inherited URLs. "
                        "Promote changed/new/ambiguous evidence immediately; do not use "
                        "this grouping to skip mandatory official routes, dates, due reviews, "
                        "or unresolved leads. No visit or disposition is inferred."),
    }

def shared_discovery_work(leads, routes_by_source, sources, root, start, end):
    """One evidence-acquisition plan, independent clinical decisions.

    Exact URL only; neither a shared host, search hit, redirect nor older
    request qualifies. The gate still accounts for every original obligation.
    """
    owners = defaultdict(set)
    for sid, routes in routes_by_source.items():
        for url in routes:
            owners[url].add(sid)
    observed = defaultdict(list)
    for sid, source in sources.items():
        for attempt in source.get("attempted_urls", []):
            url = attempt.get("url")
            evidence = attempt.get("evidence_file")
            if (url in owners and actual_request(attempt) and recorded_result(attempt)
                    and in_window(attempt, start, end) and evidence
                    and artifact_exists(root / evidence)):
                observed[url].append({"source_id": sid, "evidence_file": evidence,
                                      "completed_at": attempt["completed_at"],
                                      "method": attempt["method"]})
    shared, secondary = [], []
    for lead in leads:
        if lead.get("disposition") != "PENDING_EVIDENCE":
            continue
        url = lead.get("url")
        if url in owners:
            shared.append({"url": url, "source_ids": sorted(owners[url]),
                           "lead_next_steps": lead.get("unperformed_steps", []),
                           "saved_current_attempts": observed[url]})
        try:
            host = urlsplit(url if isinstance(url, str) else "").hostname or ""
        except ValueError:
            host = ""
        if host in {"vettrialfinder.com", "www.vettrialfinder.com"}:
            secondary.append({"url": url, "hint": "own_site_follow_original_primary"})
        elif host in {"pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov"}:
            secondary.append({"url": url, "hint": "screen_publication_for_new_access_signal"})
    return {"ordering_only": True, "shared_exact_route_count": len(shared),
            "shared_exact_routes": shared, "secondary_screening": secondary,
            "instruction": ("Review a shared exact route once per needed evidence acquisition, "
                            "subject to access restrictions. Reconcile its actual evidence against "
                            "both source and lead independently; do not infer a roster or close a "
                            "lead from the URL alone. A failed or inadequate attempt is not sufficient. "
                            "Screen secondary results for new access signals; retain unfinished work.")}


def ledger_hashes(baseline_path, review_path, receipt_path):
    """Bind the saved gate/preview to the exact bytes used for validation."""
    return {name: hashlib.sha256(Path(path).read_bytes()).hexdigest()
            for name, path in (("execution-baseline.json", baseline_path),
                               ("execution-review.json", review_path), ("receipt", receipt_path))}


def compact_accounting(summary):
    """Authoritative count view for reports; no guess when a gate is invalid."""
    def count(name):
        value = summary.get(name)
        return len(value) if isinstance(value, (list, dict)) else None
    priority = summary.get("discovery_work_priority", {})
    return {"gate_status": summary.get("status"),
            "execution": summary.get("execution", "NOT_FINALIZED"),
            "available_remaining": count("available_remaining"),
            "deadline_available_remaining": count("deadline_available_remaining"),
            "missing_official_route_sources": count("missing_official_routes"),
            "missing_official_routes": (sum(map(len, summary["missing_official_routes"].values()))
                                        if isinstance(summary.get("missing_official_routes"), dict) else None),
            "source_sufficient": summary.get("source_sufficient"),
            "source_total": summary.get("source_total"),
            "current_pending_leads": priority.get("current_count"),
            "inherited_pending_leads": priority.get("inherited_count"),
            "historical_discovery_reused": summary.get("historical_discovery_reused"),
            "shared_exact_routes": summary.get("shared_discovery_work", {}).get("shared_exact_route_count"),
            "issues_remaining": summary.get("issues_remaining"),
            "error_count": len(summary.get("errors", []))}

def policy_resolution_valid(item, previous, root):
    """Owner-approved status/date decisions are not five-fact clinical reviews."""
    resolution = item.get("policy_resolution", {})
    policy_path = root / "data/audit_owner_policy.json"
    catalog_path = root / "data/trials_base.json"
    if (not policy_path.is_file() or not catalog_path.is_file()
            or not exists_refs(resolution.get("evidence_refs"), root)
            or not resolution.get("identity_comparison")
            or item.get("full_protocol_review_complete") is not False):
        return False
    policy = read(policy_path).get("rules", {})
    trial = next((t for t in read(catalog_path) if t.get("id") == item.get("trial_id")), {})
    rule = resolution.get("rule")
    if not policy.get(rule, {}).get("enabled") or not trial:
        return False
    if trial.get("verified") != item.get("previous_verified"):
        return False  # Policy application cannot manufacture a clinical-review date.
    if rule == "avma_closed":
        status = "".join(c for c in str(resolution.get("registry_status", "")).lower() if c.isalnum())
        return bool(trial.get("available_for_matching") is False
                    and status in {"completed", "completedwithresults", "closed", "terminated", "withdrawn"}
                    and trial.get("registry_status") == resolution.get("registry_status")
                    and trial.get("avma_vct_code") == resolution.get("avma_vct_code")
                    and resolution.get("avma_vct_code")
                    and item.get("resolved_scope") == "current_access")
    if rule == "study_end_as_recruitment_end":
        try:
            adopted = date.fromisoformat(resolution.get("published_study_end", ""))
        except (ValueError, TypeError):
            return False
        basis = trial.get("recruitment_end_basis", {})
        return bool(previous and previous.get("state") == "OWNER_DECISION"
                    and item.get("kind") == "full_protocol"
                    and item.get("resolved_scope") == "deadline_interpretation"
                    and trial.get("recruitment_end") == adopted.isoformat()
                    and basis.get("rule") == rule and basis.get("primary_url")
                    and basis.get("published_study_end") == adopted.isoformat()
                    and exists_refs(basis.get("evidence_refs"), root))
    return False


from audit_workspace import artifact_bytes, artifact_exists
from audit_source_routes import actual_request, configured_routes, route_coverage, attempt_errors, recorded_result, in_window
from audit_discovery_history import (REUSED, archive_candidate, freeze_history, load_history,
                                     protected_routes, validate_reuse)

def read(path):
    return json.loads(artifact_bytes(path))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    # A crash before replacement must leave the previous valid handoff readable.
    payload = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def timestamp(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result if result.tzinfo else None
    except (TypeError, ValueError, AttributeError):
        return None


def exists_refs(refs, root):
    """Saved local evidence only; a URL or nonempty prose is not an artifact."""
    if not isinstance(refs, list) or not refs:
        return False
    for ref in refs:
        if not isinstance(ref, str):
            return False
        path = root / ref
        if not artifact_exists(path):
            return False
    return True


def current_source_sufficient(source, review, root, start, end):
    """No previous status, old fingerprint or any(equal) completion shortcut."""
    at = timestamp(review.get("reviewed_at"))
    if not at or not start <= at <= end:
        return False
    actual = {a.get("evidence_file") for a in source.get("attempted_urls", [])
              if usable_roster_response(a)
              and timestamp(a.get("completed_at"))
              and start <= timestamp(a["completed_at"]) <= end}
    roster_refs = review.get("roster_evidence_refs", [])
    changed = [(c.get("current_evidence"), c.get("document"))
               for c in source.get("current_content_comparison", [])
               if c.get("whole_text_equal") is False]
    examined = {(c.get("current_evidence"), c.get("document")) for c in review.get("change_reviews", [])
                if c.get("finding") and c.get("catalog_impact")}
    return bool(review.get("current_official_content") is True
                and review.get("roster_complete") is True
                and isinstance(review.get("protocols"), list)
                and review.get("finding") and review.get("catalog_comparison")
                and exists_refs(roster_refs, root) and set(roster_refs) <= actual
                and all(ref for ref, _ in changed)
                and len(set(changed)) == len(changed) and set(changed) <= examined)


def usable_roster_response(attempt):
    digest = attempt.get("sha256")
    if (attempt.get("error") or attempt.get("barrier")
            or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or not actual_request(attempt)):
        return False
    status = attempt.get("http_status", attempt.get("status"))
    successful = type(status) is int and 200 <= status < 300
    if attempt.get("method") in {"web_open", "direct_public_web_open"}:
        return attempt.get("web_result") == "usable_primary_content" and (status is None or successful)
    return successful


def seed_queue(root, catalog, public, now):
    """Preserve prior issue identity; add actual due/missing work, never close it."""
    queue_path = root / "data/audit_execution_queue.json"
    queue = read(queue_path) if queue_path.exists() else {"schema_version": 1, "issues": []}
    previous = {x["issue_id"]: dict(x) for x in queue["issues"]}
    issues = {iid: item for iid, item in previous.items() if item.get("state") not in RESOLVED_STATES}
    state = read(root / "data/audit_state.json").get("protocol_selection_review", {})
    prior_path = root / state.get("progress_receipt", "__missing__")
    if artifact_exists(prior_path):
        prior_decisions = read(prior_path)
        if isinstance(prior_decisions, dict):
            prior_decisions = prior_decisions.get("rows", [])
        decisions = {}
        for row in prior_decisions:
            trial_id = row.get("trial_id") or row.get("record_id")
            if not trial_id or (row.get("trial_id") and row.get("record_id") and row["trial_id"] != row["record_id"]):
                raise ValueError(f"invalid trial identity in protocol review receipt: {prior_path}")
            if trial_id in decisions:
                raise ValueError(f"duplicate trial identity in protocol review receipt: {trial_id}")
            decisions[trial_id] = row
    else:
        decisions = {}
    cases = {x["trial_id"] for x in read(root / "data/protocol_selection_cases.json")["reviews"]}
    pending = {tid for tid, row in decisions.items()
               if row.get("status") == "current_full_protocol_not_verified"
               or (row.get("record_id") and row.get("status") != "FULL_CURRENT_REVIEW")}
    # Also preserve the latest public full-review ledger, including inherited files.
    receipt_path = root / "data/audit_source_coverage.json"
    previous_run = read(receipt_path).get("run_id") if receipt_path.exists() else None
    if previous_run:
        directory = root / "research/audit-runs" / previous_run
        for name in ("trial-review-queue.json", "inherited-trial-review-queue.json"):
            path = directory / name
            if artifact_exists(path):
                pending.update(read(path).get("old_pending_remaining", []))
    for trial in public:
        tid = trial["id"]
        old_date = str(trial.get("verified") or "")[:10]
        try:
            due = date.fromisoformat(old_date) + timedelta(days=28) <= now.date()
        except ValueError:
            due = True
        kinds = (["full_protocol"] if tid in pending or due else [])
        if tid not in cases:
            kinds.append("independent_selection")
        for kind in kinds:
            iid = f"{kind}:{tid}"
            if kind == "full_protocol" and previous.get(iid, {}).get("state") in RESOLVED_STATES and not due:
                continue  # An obsolete historical pending list cannot reopen completed work.
            if iid not in issues:
                reviewed_before = previous.get(iid, {}).get("state") in RESOLVED_STATES
                issues[iid] = {"issue_id": iid, "trial_id": tid, "kind": kind,
                    "state": "UNTRIAGED", "primary_url": trial.get("url"),
                    "previous_verified": trial.get("verified"),
                    "question": (None if reviewed_before else decisions.get(tid, {}).get("remaining_fact")) or
                                "Read the full primary protocol and reconcile current published facts.",
                    "due_reason": "28_day_review" if reviewed_before and due else "retained_pending" if tid in pending else
                                  "missing_independent_cases" if kind == "independent_selection" else "28_day_review"}
    # Inactive/removal is not an automatic resolution of an inherited question.
    return {"schema_version": 1, "issues": list(issues.values()),
            "resolved_history": [x for x in previous.values() if x.get("state") in RESOLVED_STATES]}


def issue_policy(root):
    path = root / "data/audit_owner_policy.json"
    return read(path).get("triage", {}) if path.is_file() else {}


def triage_issues(baseline, rows, root):
    """Route explicit evidence gaps without inferring consent or clinical resolution."""
    policy = baseline.get("issue_triage")
    if policy is None:  # A pre-policy checkpoint retains its original validation contract.
        return rows, []
    errors, result = [], []
    if (not isinstance(policy, dict) or policy.get("version") != 1 or not policy.get("gap_types")
            or not policy.get("rules") or not isinstance(policy.get("decisions"), dict)):
        return rows, ["invalid frozen issue triage policy"]
    previous = {r["issue_id"]: r for r in baseline["issues"]}
    catalog = root / "data/trials_base.json"
    trials = {t["id"]: t for t in read(catalog)} if catalog.is_file() else {}
    for source in rows:
        item = dict(source)
        result.append(item)
        state = item.get("state")
        if state not in {"OWNER_DECISION", "BLOCKED"}:
            continue
        iid = item.get("issue_id")
        gap = item.get("gap_type")
        decision = policy["decisions"].get(iid, {})
        if decision:
            item.setdefault("topic", decision["topic"])
        trial = trials.get(item.get("trial_id"), {})
        if trial.get("available_for_matching") is True:
            if item.get("topic") == "suspension" or trial.get("registry_status") == "Suspended":
                errors.append(f"{iid}: suspended cohort still matchable")
            if item.get("topic") == "access_conflict":
                hold = item.get("hold", decision.get("hold", {}))
                species = trial.get("species", [])
                species = species if isinstance(species, list) else str(species).split("/")
                sites = {s.get("name") for s in trial.get("sites", [])}
                if not (isinstance(hold, dict) and (
                        (hold.get("species") in ("Dog", "Cat") and hold["species"] not in species)
                        or (hold.get("site") and sites and hold["site"] not in sites))):
                    errors.append(f"{iid}: disputed access still matchable or missing scoped hold")
        if gap not in policy["gap_types"]:
            errors.append(f"{iid}: missing or unknown gap_type")
        if state == "BLOCKED":
            continue  # validate() still checks evidence, question and next action.
        topic = item.get("topic")
        choice = item.get("owner_choice")
        saved = decision
        # Old snapshots keep their original fee-display exception.
        standing = (isinstance(topic, str) and gap in policy["gap_types"]
                    and policy.get("standing_conflicts", {}).get(topic) == gap)
        covered = (isinstance(topic, str) and topic in policy["rules"]
                   and (standing or topic not in {"fee_display", "weight_boundary_conflict"}))
        if not choice:
            # A factual question can never be counted as a human decision.
            # Fail on incomplete inputs rather than synthesizing an external blocker.
            if (covered and gap != "editorial"
                    and item.get("remaining_available_steps") == []
                    and exists_refs(item.get("restriction_or_unpublished_evidence_refs"), root)):
                item["state"] = "BLOCKED"
                item["routed_by"] = topic
            else:
                errors.append(f"{iid}: evidence gap needs proof or OPEN_AVAILABLE, owner choice missing")
            continue
        if not isinstance(choice, dict) or not isinstance(topic, str) or not topic.strip():
            errors.append(f"{iid}: invalid owner choice or topic")
            continue
        alternatives = choice.get("options")
        if (choice.get("kind") not in ("medical", "editorial", "status", "duplicate")
                or not isinstance(alternatives, list)
                or len({x.strip().casefold() for x in alternatives if isinstance(x, str) and x.strip()}) < 2
                or not all(isinstance(choice.get(k), str) and choice[k].strip()
                           for k in ("impact", "why_policy_insufficient"))):
            errors.append(f"{iid}: exact alternatives, impact and policy exception required")
        if saved or covered:
            # Distinct questions about the same trial must state their independent scope.
            separate = choice.get("distinct_scope")
            if (saved and topic != saved["topic"] and topic not in policy["rules"]
                    and isinstance(separate, str) and separate.strip()):
                continue
            refs = choice.get("new_evidence_refs")
            change = choice.get("material_change")
            prior_refs = previous.get(iid, {}).get("evidence_refs", [])
            if (not isinstance(change, str) or not change.strip() or not exists_refs(refs, root)
                    or not set(refs) <= set(item.get("evidence_refs") or [])
                    or not set(refs).difference(prior_refs)):
                errors.append(f"{iid}: settled question requires a material change and new evidence")
    for item in result:
        if item.get("state") != "BLOCKED":
            continue
        iid = item.get("issue_id")
        if item.get("remaining_available_steps") != []:
            errors.append(f"{iid}: confirm no remaining permitted steps before BLOCKED")
        prior = previous.get(iid, {})
        after = timestamp(prior.get("recheck_after"))
        at = timestamp(item.get("reviewed_at"))
        # Routine daily checks must not slide the deeper review window forward.
        if at:
            due = after is None or after <= at or item.get("deadline_crossed") or item.get("new_primary_signal")
            if item.get("deep_review_refs"):
                refs = item["deep_review_refs"]
                if (not exists_refs(refs, root) or not set(refs) <= set(item.get("evidence_refs") or [])
                        or not set(refs).difference(prior.get("evidence_refs", []))):
                    errors.append(f"{iid}: deep recheck needs new saved evidence")
                after = at + timedelta(days=7)
            elif due:
                errors.append(f"{iid}: due recheck needs deep_review_refs or OPEN_AVAILABLE")
            proposed = timestamp(item.get("recheck_after"))
            if after:
                item["recheck_after"] = min(after, proposed if proposed and proposed > at else after).isoformat()
    return result, errors


def initialize(directory, root, now, scheduled=False, *, claim_deadline=None, finalization_deadline=None):
    baseline_path = directory / "execution-baseline.json"
    if baseline_path.exists() or (directory / "execution-review.json").exists():
        raise ValueError("refusing to overwrite an existing execution snapshot")
    catalog = read(root / "data/trials_base.json")
    public = current_public(catalog)
    inventory = read(root / "data/source_inventory.json")["sources"]
    queue = seed_queue(root, catalog, public, now)
    if scheduled:
        deadline = now.replace(hour=6, minute=0, second=0, microsecond=0)
    else:
        deadline = (now.astimezone(timezone.utc) + timedelta(minutes=180)).astimezone(now.tzinfo)
    if claim_deadline is not None:
        deadline = timestamp(claim_deadline)
    if deadline <= now:
        raise ValueError("initialization must precede the actual research deadline")
    baseline = {"schema_version": 1, "run_id": directory.name, "started_at": now.isoformat(),
        "execution_deadline": deadline.isoformat(), "scheduled": scheduled,
        "source_ids": [s["id"] for s in inventory],
        "source_routes_at_start": {s["id"]: configured_routes(s) for s in inventory}, "catalog_ids": [t["id"] for t in catalog],
        "source_dates_at_start": {s["id"]: {key: s.get(key) for key in ("last_checked", "last_checked_at")}
                                  for s in inventory},
        "public_ids": [t["id"] for t in public], "issues": queue["issues"],
        "resolved_history": queue["resolved_history"],
        "input_hashes": {name: hashlib.sha256((root / "data" / name).read_bytes()).hexdigest()
                         for name in ["trials_base.json", "source_inventory.json", "audit_state.json",
                                      "protocol_selection_cases.json"]}}
    if finalization_deadline is not None:
        baseline["finalization_deadline"] = finalization_deadline
    baseline["discovery_history"] = freeze_history(root, now, directory.name)
    policy = issue_policy(root)
    if policy:
        baseline["issue_triage"] = policy
    write(baseline_path, baseline)
    write(directory / "execution-review.json", {"schema_version": 1, "run_id": directory.name,
        "ended_at": None, "source_reviews": [], "issue_updates": [],
        "discovery_queries": [], "discovered_urls": [], "leads": [], "deadline_review_ref": None,
        "stop": {"reason": None, "detail": None, "evidence_refs": []}})
    return baseline


def validate(baseline, review, receipt, root, *, checkpoint_at=None):
    errors = []
    interim = checkpoint_at is not None
    pending = {}
    start = timestamp(baseline.get("started_at"))
    end = timestamp(checkpoint_at.isoformat() if interim else review.get("ended_at"))
    if not start or not end or end < start:
        return ["valid timezone-aware start/end required"], {"status": "FAIL"}, []
    if not interim and end > datetime.now(timezone.utc):
        return ["execution end is later than the current time"], {"status": "FAIL"}, []
    actual_end = end
    if baseline.get("finalization_deadline"):
        planned = timestamp(baseline.get("execution_deadline"))
        publication = timestamp(baseline["finalization_deadline"])
        if not planned or not publication or publication <= planned or actual_end > publication:
            return ["invalid research/finalization window"], {"status": "FAIL"}, []
        # New attempts cannot count any request or review after research cutoff,
        # even while validation and publication continue under the lease.
        end = min(end, planned)
    if baseline.get("run_id") != review.get("run_id") or receipt.get("run_id") != baseline.get("run_id"):
        errors.append("run IDs must match")
    def keyed(rows, key, label):
        ids = [r.get(key) for r in rows]
        if None in ids or len(ids) != len(set(ids)):
            errors.append(f"{label}: duplicate/missing IDs")
        return {r.get(key): r for r in rows}
    sources = keyed(receipt.get("sources", []), "source_id", "receipt")
    source_reviews = keyed(review.get("source_reviews", []), "source_id", "source reviews")
    added_sources = review.get("added_source_ids", [])
    if (not isinstance(added_sources, list)
            or len(added_sources) != len(set(added_sources))
            or set(added_sources) & set(baseline["source_ids"])):
        errors.append("added sources must be distinct new identities")
        added_sources = []
    if added_sources:
        inventory_path = root / "data/source_inventory.json"
        current_sources = {s["id"] for s in read(inventory_path)["sources"]} if inventory_path.is_file() else set()
        if not set(added_sources) <= current_sources:
            errors.append("added source identities must exist in the actual current inventory")
    expected_sources = set(baseline["source_ids"]) | set(added_sources)
    missing_source_reviews = set(sources) - set(source_reviews)
    if (set(sources) != expected_sources or set(source_reviews) - set(sources)
            or (missing_source_reviews and not interim)):
        errors.append("every frozen source needs one current decision")
    if interim:
        pending["source_decisions"] = sorted(missing_source_reviews)
    frozen_dates = baseline.get("source_dates_at_start")
    if frozen_dates is not None and (not isinstance(frozen_dates, dict)
                                     or set(frozen_dates) != set(baseline["source_ids"])
                                     or any(not isinstance(value, dict) for value in frozen_dates.values())):
        errors.append("start-of-run source date snapshot must cover exactly the frozen inventory")
        frozen_dates = None
    frozen_routes = baseline.get("source_routes_at_start")
    strict_routes = frozen_routes is not None
    if strict_routes and (not isinstance(frozen_routes, dict)
                          or set(frozen_routes) != set(baseline["source_ids"])
                          or any(not isinstance(v, list) for v in frozen_routes.values())):
        errors.append("invalid frozen source-route snapshot")
        frozen_routes = {}
    inventory_path = root / "data/source_inventory.json"
    inventory = {s["id"]: s for s in read(inventory_path)["sources"]} if inventory_path.is_file() else {}
    restrictions_path = root / "data/source_access_restrictions.json"
    restrictions = read(restrictions_path).get("routes", []) if restrictions_path.is_file() else []
    gap_rows = {}
    gap_ref = review.get("gap_review_ref")
    if gap_ref:
        from validate_audit_gap_review import validate as validate_gap
        if not exists_refs([gap_ref], root):
            errors.append("missing linked source gap review")
        else:
            gap = read(root / gap_ref)
            gap_errors, _ = validate_gap(gap, receipt, root)
            errors.extend(gap_errors)
            gap_rows = {r["source_id"]: r for r in gap["rows"]}
    sufficient = 0
    available = []
    missing_routes = {}
    routes_by_source = {}
    for sid, source in sources.items():
        decision = source_reviews.get(sid, {})
        if frozen_dates is not None:
            dates = frozen_dates.get(sid, {})
            for field in ("last_checked", "last_checked_at"):
                previous_key = "previous_" + field
                if previous_key not in source or source[previous_key] != dates.get(field):
                    errors.append(f"{sid}: {previous_key} differs from the frozen start-of-run value")
        derived = current_source_sufficient(source, decision, root, start, end)
        sufficient += derived
        errors.extend(f"{sid}: {e}" for e in attempt_errors(
            source, start, end, root, strict=strict_routes))
        routes = list(dict.fromkeys([*(frozen_routes or {}).get(sid, []),
                                    *configured_routes(inventory.get(sid, {}))]))
        routes_by_source[sid] = routes
        if not derived and routes:
            missing = route_coverage(routes, source, restrictions, root, start, end)
            if missing:
                missing_routes[sid] = missing
                available.extend(f"{sid}: unaccounted official route {url}" for url in missing)
                if source.get("processing_complete"):
                    errors.append(f"{sid}: processing complete with unaccounted official routes")
        if strict_routes and not derived and source.get("processing_complete"):
            gap_row = gap_rows.get(sid, {})
            if (gap_row.get("processing_assessment") != "external_blocker"
                    or set(gap_row.get("evidence", {}).get("attempted_urls", [])) !=
                    {a.get("url") for a in source.get("attempted_urls", []) if actual_request(a)}):
                errors.append(f"{sid}: completed insufficient source requires linked, individually validated external gap")
        if source.get("content_sufficient") is not derived:
            errors.append(f"{sid}: content_sufficient differs from current evidence")
        if interim and sid in missing_source_reviews:
            if source.get("processing_complete"):
                errors.append(f"{sid}: processing completion unsupported")
            continue
        at = timestamp(decision.get("reviewed_at"))
        if not at or not start <= at <= end or not decision.get("finding"):
            errors.append(f"{sid}: missing current individual review")
        if not exists_refs(decision.get("evidence_refs"), root):
            errors.append(f"{sid}: missing saved decision evidence")
        steps = decision.get("remaining_available_steps")
        if not isinstance(steps, list):
            errors.append(f"{sid}: remaining_available_steps must be explicit")
        available.extend(f"{sid}: {s}" for s in steps or [])
        if source.get("processing_complete") and (steps or not decision.get("completion_basis")):
            errors.append(f"{sid}: processing completion unsupported")
    if receipt.get("content_sufficient_total") != sufficient:
        errors.append("source sufficient total must be derived from current decisions")

    old = keyed(baseline.get("issues", []), "issue_id", "baseline issues")
    rows, triage_errors = triage_issues(baseline, review.get("issue_updates", []), root)
    errors.extend(triage_errors)
    updates = keyed(rows, "issue_id", "issue updates")
    known_catalog_ids = set(baseline["catalog_ids"]) | set(review.get("added_catalog_ids", []))
    if review.get("added_catalog_ids"):
        current_ids = {x["id"] for x in read(root / "data/trials_base.json")}
        if not set(review["added_catalog_ids"]) <= current_ids:
            errors.append("added catalog identities must exist in the actual current canonical catalog")
    missing_issues = sorted(set(old) - set(updates))
    if interim:
        pending["inherited_issue_decisions"] = missing_issues
    elif missing_issues:
        errors.append("inherited issues omitted: " + ", ".join(missing_issues))
    next_queue = []
    for iid, item in updates.items():
        previous = old.get(iid)
        if previous and any(item.get(k) != previous.get(k) for k in ("trial_id", "kind")):
            errors.append(f"{iid}: issue identity changed")
        if item.get("trial_id") not in known_catalog_ids:
            errors.append(f"{iid}: unknown trial identity")
        if item.get("kind") not in ISSUE_KINDS:
            errors.append(f"{iid}: unknown issue kind")
        state = item.get("state")
        at = timestamp(item.get("reviewed_at"))
        if state not in ISSUE_STATES or not at or not start <= at <= end:
            errors.append(f"{iid}: explicit current issue disposition required")
        if not item.get("finding") or not exists_refs(item.get("evidence_refs"), root):
            errors.append(f"{iid}: missing actual issue review evidence")
        if state == "POLICY_RESOLVED":
            if not policy_resolution_valid(item, previous, root):
                errors.append(f"{iid}: unsupported owner-policy resolution; not a clinical review")
        elif state == "RESOLVED":
            needed = {"identity", "recruitment_sites", "eligibility", "funding", "contacts"}
            if item.get("kind") == "full_protocol" and not needed <= set(item.get("facts_checked", [])):
                errors.append(f"{iid}: incomplete full protocol review")
            if item.get("kind") == "independent_selection" and not {"positive", "negative", "unknown"} <= set(item.get("cases_checked", [])):
                errors.append(f"{iid}: independent source-derived cases missing")
            if item.get("kind") == "protocol_identity":
                identity = item.get("identity_review", {})
                ids = identity.get("canonical_ids", [])
                if (not ids or item.get("trial_id") not in ids or not set(ids) <= known_catalog_ids
                        or not identity.get("comparison") or not identity.get("decision")
                        or not exists_refs(identity.get("primary_evidence_refs"), root)):
                    errors.append(f"{iid}: exact primary protocol identity comparison required")
        else:
            if not item.get("question") or not item.get("next_action"):
                errors.append(f"{iid}: concrete remaining question/action required")
            if state == "BLOCKED" and not exists_refs(item.get("restriction_or_unpublished_evidence_refs"), root):
                errors.append(f"{iid}: blocker must reference exact restriction or published evidence gap")
            if baseline.get("issue_triage") and state == "OWNER_DECISION" and item.get("remaining_available_steps") != []:
                errors.append(f"{iid}: permitted work must remain OPEN_AVAILABLE")
            if state == "DEFERRED":
                after = timestamp(item.get("recheck_after"))
                if not after or after <= end or not item.get("deferral_basis"):
                    errors.append(f"{iid}: deferral requires a future date and reason")
                if item.get("deadline_crossed") or item.get("new_primary_signal"):
                    errors.append(f"{iid}: due signal cannot be deferred")
            if state == "OPEN_AVAILABLE":
                available.append(iid)
            next_queue.append({**(previous or {}), **item})

    queries = review.get("discovery_queries", [])
    coverage = {(q.get("region"), q.get("pass")) for q in queries
                if q.get("country") and q.get("language") and q.get("query")
                and exists_refs(q.get("evidence_refs"), root)}
    missing_passes = {(r, p) for r in REGIONS for p in PASSES} - coverage
    if interim:
        pending["discovery_region_passes"] = sorted(missing_passes)
    elif missing_passes:
        errors.append("discovery missing country/language-specific saved queries in required region/pass")
    lead_ids = []
    reused = [lead for lead in review.get("leads", []) if lead.get("disposition") == REUSED]
    history = {}
    protected = set()
    valid_reuse = 0
    if baseline.get("discovery_history") and review.get("leads"):
        try:
            history = load_history(root, baseline["discovery_history"],
                                   {lead.get("url") for lead in review["leads"]})
            protected = protected_routes(root, baseline)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            errors.append(f"historical discovery evidence unavailable: {exc}")
    for lead in review.get("leads", []):
        lead_ids.append(lead.get("url"))
        state = lead.get("disposition")
        if state == REUSED:
            if not baseline.get("discovery_history"):
                errors.append(f"lead {lead.get('url')}: historical reuse not enabled in frozen baseline")
                continue
            try:
                error = validate_reuse(lead, history, baseline, review, root, protected)
            except (ValueError, OSError, KeyError, TypeError) as exc:
                error = str(exc)
            if error:
                errors.append(f"lead {lead.get('url')}: {error}")
            else:
                valid_reuse += 1
            continue
        # A completed repeat decision must say why it was actually worth
        # opening again. Unfinished pending rows remain visible and are not
        # silently resolved by a historic classification.
        candidate, _ = archive_candidate(history.get(lead.get("url"), []))
        if (candidate and state != "PENDING_EVIDENCE"
                and not (isinstance(lead.get("history_recheck_reason"), str)
                         and lead["history_recheck_reason"].strip())):
            errors.append(f"lead {lead.get('url')}: prior settled discovery decision; explain current recheck or use validated archival reuse")
        if state not in LEAD_STATES or not lead.get("reason") or not exists_refs(lead.get("evidence_refs"), root):
            errors.append(f"lead {lead.get('url')}: missing decision/evidence; known source is not a protocol identity")
        if state in {"ADDED", "VERIFIED_EXISTING", "DUPLICATE"}:
            ids = lead.get("canonical_ids", [])
            if not ids or not set(ids) <= set(baseline["catalog_ids"]) | set(review.get("added_catalog_ids", [])) or not lead.get("identity_comparison"):
                errors.append(f"lead {lead.get('url')}: exact canonical identity comparison required")
        if state not in {"NOT_TREATMENT", "SOURCE_INDEX_REVIEWED"} and not lead.get("primary_url") and not (
                state in {"PENDING_EVIDENCE", "BLOCKED"} and lead.get("missing_primary_reason")):
            errors.append(f"lead {lead.get('url')}: primary protocol URL or explicit unknown required")
        if state == "SOURCE_INDEX_REVIEWED" and not lead.get("protocol_links_examined"):
            errors.append(f"lead {lead.get('url')}: index requires actual protocol-link reconciliation")
        if lead.get("unperformed_steps"):
            available.extend(lead["unperformed_steps"])
    expected_leads = review.get("discovered_urls")
    if not isinstance(expected_leads, list) or set(expected_leads) != set(lead_ids) or len(lead_ids) != len(set(lead_ids)):
        errors.append("all discovered URLs must receive one disposition")
    ref = review.get("deadline_review_ref")
    deadline_remaining = []
    if interim and not ref:
        pending["deadline_ledger"] = True
    elif not ref or not exists_refs([ref], root):
        errors.append("daily deadline ledger missing")
    else:
        ledger = read(root / ref)
        ids = [r.get("record_id") for r in ledger.get("rows", [])]
        if len(ids) != len(set(ids)) or set(ids) != set(baseline["catalog_ids"]):
            errors.append("deadline ledger must cover every frozen canonical ID")
        for row in ledger.get("rows", []):
            study = row.get("study") or {}
            # A structurally present row can still explicitly record that
            # the daily evidence check was not done. Do not count external
            # blockers or disputed dates as actionable from their label alone.
            if (study.get("evidence_status") != "no_canonical_date_current_check_incomplete"
                    and row.get("processing_assessment") != "executor_unfinished"):
                continue
            steps = row.get("unperformed_steps") or [
                "Complete today's protocol-level deadline review or document the exact remaining blocker."
            ]
            deadline_remaining.append({"record_id": row.get("record_id"), "next_steps": steps})

    outstanding_ids = {x.get("trial_id") for x in next_queue}
    outstanding_ids.update(old[iid].get("trial_id") for iid in missing_issues)
    routing = {
        "issues_remaining": len(next_queue) + len(missing_issues),
        "trials_with_open_issues": len(outstanding_ids - {None}),
        "issue_states": dict(Counter(x.get("state") for x in updates.values())),
        "blocked_by_gap": dict(Counter(x.get("gap_type", "unclassified") for x in updates.values()
                                       if x.get("state") == "BLOCKED")),
        "historical_discovery_reused": valid_reuse,
        "owner_questions": [{"issue_id": x["issue_id"], "question": x.get("question"),
                             "choice": x.get("owner_choice")} for x in updates.values()
                            if x.get("state") == "OWNER_DECISION"],
    }
    discovery_plan = {
        "discovery_work_priority": discovery_work_priority(review.get("leads", [])),
        "shared_discovery_work": shared_discovery_work(
            review.get("leads", []), routes_by_source, sources, root, start, end),
    }
    if interim:
        return errors, {**routing, **discovery_plan, "status": "FAIL" if errors else "CHECKPOINT_INCOMPLETE",
                        "finalized": False, "queue_updated": False, "checked_at": end.isoformat(),
                        "source_sufficient": sufficient, "source_total": len(sources),
                        "issues_before": len(old), "current_issue_decisions": len(updates),
                        "pending": pending, "available_remaining": available,
                        "missing_official_routes": missing_routes,
                        "deadline_available_remaining": deadline_remaining}, []

    stop = review.get("stop", {})
    reason = stop.get("reason")
    if reason not in {"completed_available_work", "time_limit", "runtime_failure"} or not stop.get("detail"):
        errors.append("explicit stop reason/detail required")
    unfinished_sources = sorted(
        sid for sid, row in sources.items() if not row.get("processing_complete")
    )
    if reason == "completed_available_work" and (available or unfinished_sources or deadline_remaining):
        errors.append("cannot finish available work while permitted tasks remain")
    if reason == "time_limit":
        limit = timestamp(stop.get("deadline"))
        planned = timestamp(baseline.get("execution_deadline"))
        if not limit or not planned or limit != planned or actual_end < planned:
            errors.append("time limit not reached")
    if reason == "runtime_failure" and not exists_refs(stop.get("evidence_refs"), root):
        errors.append("runtime failure needs saved error evidence")
    summary = {"status": "FAIL" if errors else "PASS", "source_sufficient": sufficient,
        "source_total": len(sources), "baseline_source_total": len(baseline["source_ids"]),
        "sources_added": len(added_sources), "issues_before": len(old),
        "issues_resolved": sum(x.get("state") in RESOLVED_STATES for x in updates.values()),
        "policy_questions_resolved": sum(x.get("state") == "POLICY_RESOLVED" for x in updates.values()),
        **routing, **discovery_plan, "available_remaining": available,
        "missing_official_routes": missing_routes,
        "deadline_available_remaining": deadline_remaining,
        "stop_reason": reason,
        "unfinished_sources": unfinished_sources,
        "execution": ("PASS" if reason == "completed_available_work" and not errors
                      else "INCOMPLETE"),
        "clinical_reconciliation": "INCOMPLETE" if next_queue else "PASS",
        "discovery": "INCOMPLETE" if any(x.get("disposition") in {"PENDING_EVIDENCE", "BLOCKED"}
                                            for x in review.get("leads", [])) else "PASS_WITH_COVERAGE_LIMITS",
        "scope": "Accounting/evidence gate; not independent medical verification or exhaustive global coverage."}
    history = {x["issue_id"]: x for x in baseline.get("resolved_history", [])}
    history.update(updates)
    return errors, summary, list(history.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "preview", "check"])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--queue-out", type=Path)
    parser.add_argument("--scheduled", action="store_true", help="freeze the morning 06:00 local boundary")
    parser.add_argument("--owner", help="own confirmed journal claim, for init only")
    parser.add_argument("--compact", action="store_true", help="print counts and artifact path, not the full ledger")
    args = parser.parse_args()
    if args.action == "init":
        now = datetime.now(ZoneInfo("America/New_York"))
        timing = {}
        if args.owner:
            from audit_recovery import active_attempt, read_journal, work_phase
            journal = read_journal(ROOT, now.date())
            attempt = active_attempt(journal, args.owner, now)
            if (args.run_dir.name != journal["run_id"] or journal["checkpoint"]
                    or args.scheduled != (attempt["role"] == "scheduled")
                    or work_phase(attempt, now) != "RESEARCH"):
                parser.error("init must match the owned fresh claim, not a resume")
            timing = {"claim_deadline": attempt["deadline"],
                      "finalization_deadline": attempt.get("finalization_deadline")}
        baseline = initialize(args.run_dir, ROOT, now, args.scheduled, **timing)
        print(json.dumps({"status": "INITIALIZED_NOT_REVIEWED", "issues": len(baseline["issues"])}))
        return
    if args.owner:
        parser.error("--owner is for init only")
    if not args.receipt:
        parser.error(f"{args.action} requires --receipt")
    interim = args.action == "preview"
    if interim and args.queue_out:
        parser.error("preview cannot replace the durable queue")
    checkpoint_at = datetime.now(ZoneInfo("America/New_York")) if interim else None
    baseline = read(args.run_dir / "execution-baseline.json")
    review = read(args.run_dir / "execution-review.json")
    errors, summary, queue = validate(baseline, review, read(args.receipt), ROOT,
                                     checkpoint_at=checkpoint_at)
    report = {**summary, "run_id": baseline["run_id"], "ended_at": review.get("ended_at"),
              "errors": errors,
              "input_sha256": ledger_hashes(args.run_dir / "execution-baseline.json",
                                             args.run_dir / "execution-review.json", args.receipt)}
    output = args.run_dir / ("execution-preview.json" if interim else "execution-validation.json")
    write(output, report)
    display = ({"artifact": str(output), **compact_accounting(report), "errors": errors}
               if args.compact else report)
    if args.queue_out:
        if errors:
            print(json.dumps(display, ensure_ascii=False, indent=2), flush=True)
            parser.error("invalid accounting cannot replace durable queue; save incomplete checkpoint separately")
        write(args.queue_out, {"schema_version": 1, "last_run_id": baseline["run_id"], "issues": queue})
    print(json.dumps(display, ensure_ascii=False, indent=2), flush=True)
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
