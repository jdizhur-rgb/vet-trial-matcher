#!/usr/bin/env python3
"""Save and verify a recoverable daily-audit checkpoint without advancing the queue."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
from zoneinfo import ZoneInfo


from audit_execution_gate import PASSES, REGIONS, compact_accounting
from audit_workspace import artifact_bytes
from audit_snapshot_storage import deduplicate, restore as restore_reference, FORMAT, LEDGERS
from audit_workspace import raw_artifact_bytes
import subprocess
from audit_source_routes import actual_request, configured_routes, route_coverage
from validate_audit_gap_review import validate as validate_gap_review


STAGES = ("initialized", "sources", "discovery", "clinical", "validation", "publication")
NY = ZoneInfo("America/New_York")
REQUIRED = ("execution-baseline.json", "execution-review.json")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_json(data):
    value = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def timestamp(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.utcoffset() is None:
        raise ValueError("checkpoint inputs require timezone-aware times")
    return stamp


def read_input(root, name):
    rel = Path(name)
    if not rel.parts or rel.is_absolute() or any(x in (".", "..") for x in rel.parts):
        raise ValueError(f"expected a relative run artifact: {name}")
    raw = root / rel
    if raw.resolve() != raw:
        raise ValueError(f"expected a regular run artifact, not a link: {name}")
    return artifact_bytes(raw)


def statistics(baseline, review, receipt=None):
    def identities(rows, key):
        ids = [row[key] for row in rows]
        if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
            raise ValueError(f"missing or duplicate checkpoint identity: {key}")
        return set(ids)

    source_ids = set(baseline["source_ids"])
    allowed_sources = source_ids | set(review.get("added_source_ids", []))
    source_reviews = identities(review["source_reviews"], "source_id")
    issues = identities(review["issue_updates"], "issue_id")
    leads = identities(review["leads"], "url")
    if not source_reviews <= allowed_sources:
        raise ValueError("source decision is outside this run's inventory")
    if receipt is not None:
        rows = receipt["sources"]
        if not identities(rows, "source_id") <= allowed_sources:
            raise ValueError("receipt source is outside this run's inventory")
        reporting = {
            "sources_with_actual_request": sum(
                any(actual_request(a)
                    and a.get("completed_at") for a in row.get("attempted_urls", []))
                for row in rows
            ),
            "source_processing_claims": sum(row.get("processing_complete") is True for row in rows),
            "source_sufficiency_claims": sum(row.get("content_sufficient") is True for row in rows),
            "receipt_rows": len(rows),
        }
    else:
        reporting = dict.fromkeys(("sources_with_actual_request", "source_processing_claims",
                                    "source_sufficiency_claims", "receipt_rows"))
    return {
        "frozen_sources": len(source_ids),
        "source_decisions_recorded": len(source_reviews),
        "frozen_catalog": len(baseline["catalog_ids"]),
        "frozen_public": len(baseline["public_ids"]),
        "inherited_issues": len(baseline["issues"]),
        "issue_decisions_recorded": len(issues),
        "issue_states_recorded": dict(Counter(row["state"] for row in review["issue_updates"])),
        "discovery_queries_recorded": len(review["discovery_queries"]),
        "lead_decisions_recorded": len(leads),
        **reporting,
    }


def committed_predecessor(run):
    """Reuse only the journal's previous checkpoint from the current Git HEAD.

    The caller must still prove that HEAD is the remote CAS parent. When the
    shell cannot see that commit, checkpoint compression remains self-contained.
    """
    if not re.fullmatch(r"daily-(\d{8})T.*", run.name):
        return None
    root = run.parent.parent.parent
    day = datetime.strptime(run.name[6:14], "%Y%m%d").date()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)
    try:
        journal_name = f"research/audit-control/{day.isoformat()}.json"
        record = load_json(git("show", "HEAD:" + journal_name))
    except (OSError, subprocess.CalledProcessError):
        return None
    if record.get("run_id") != run.name or not record.get("checkpoint"):
        return None
    path = root / record["checkpoint"]
    if (path.name != "checkpoint.json" or path.parent.parent != run
            or not re.fullmatch(r"segment-[A-Za-z0-9][A-Za-z0-9_-]*", path.parent.name)):
        raise ValueError("invalid predecessor checkpoint path")
    committed = git("show", "HEAD:" + record["checkpoint"])
    if read_input(path.parent, path.name) != committed:
        raise ValueError("predecessor differs from committed manifest")
    previous = verify(path.parent)
    # Only reuse physical ledger bytes committed in the parent. Compare all
    # potential direct targets, including flattened references in the predecessor.
    for name in LEDGERS & previous["files"].keys():
        owner = previous.get("storage", {}).get("files", {}).get(name, {}).get(
            "segment", previous["segment"])
        source = run / owner / name
        rel = str(source.relative_to(root))
        expected = git("rev-parse", "HEAD:" + rel).decode().strip()
        local = subprocess.run(["git", "-C", str(root), "hash-object", "--stdin"],
                               input=raw_artifact_bytes(source), capture_output=True, check=True)
        if local.stdout.decode().strip() != expected:
            raise ValueError("predecessor ledger differs from committed blob")
    return previous


REPORT_MARKER = "## Автоматическая сверка checkpoint"


def checkpoint_accounting(data, receipt_name, metrics):
    """Only report counts derived from the same hashed snapshot as the gate."""
    baseline = load_json(data[REQUIRED[0]])
    if not baseline.get("finalization_deadline") or not receipt_name:
        return None   # Historical manifests and initialized checkpoints.
    gate_name = ("execution-validation.json" if "execution-validation.json" in data
                 else "execution-preview.json")
    if gate_name not in data:
        raise ValueError("new owned checkpoint with receipt requires current preview or final gate")
    gate = load_json(data[gate_name])
    expected = {name: digest(data[name]) for name in REQUIRED}
    expected["receipt"] = digest(data[receipt_name])
    if gate.get("run_id") != baseline["run_id"] or gate.get("input_sha256") != expected:
        raise ValueError("preview/gate was not computed from these exact checkpoint inputs")
    return {"artifact": gate_name, **compact_accounting(gate),
            "sources_with_actual_request": metrics["sources_with_actual_request"],
            "source_decisions_recorded": metrics["source_decisions_recorded"],
            "discovery_queries_recorded": metrics["discovery_queries_recorded"],
            "lead_decisions_recorded": metrics["lead_decisions_recorded"]}


def accounting_section(counts):
    labels = {
        "artifact": "Основание",
        "gate_status": "Статус проверки",
        "execution": "Выполнение",
        "available_remaining": "Невыполненные действия",
        "deadline_available_remaining": "Отдельные проверки сроков",
        "missing_official_route_sources": "Источники с неучтёнными обязательными маршрутами",
        "missing_official_routes": "Неучтённые обязательные маршруты",
        "source_sufficient": "Достаточно проверенные источники",
        "source_total": "Всего источников",
        "current_pending_leads": "Текущие/неясные непроверенные leads",
        "inherited_pending_leads": "Унаследованные непроверенные leads",
        "historical_discovery_reused": "Обоснованно использованные архивные решения",
        "shared_exact_routes": "Совпадающие URL источников и leads (не закрытые решения)",
        "issues_remaining": "Открытые вопросы",
        "error_count": "Ошибки проверки",
        "sources_with_actual_request": "Источники с фактическим запросом (по receipt)",
        "source_decisions_recorded": "Записанные решения по источникам",
        "discovery_queries_recorded": "Записанные поисковые запросы",
        "lead_decisions_recorded": "Записанные решения по leads",
    }
    return REPORT_MARKER + "\n\n" + "\n".join(
        f"- {labels[key]}: {value if value is not None else 'нет подтверждённого числа'}"
        for key, value in counts.items()) + "\n"



def save(run, segment, stage, report, artifacts=(), receipt=None, *, now=None, workdir=None,
         compact_payload=True):
    run = run.resolve()
    if (not re.fullmatch(r"segment-[A-Za-z0-9][A-Za-z0-9_-]*", segment)
            or stage not in STAGES):
        raise ValueError("expected a unique segment-* name and a known audit phase")
    final = run / segment
    if final.exists() or final.is_symlink():
        raise ValueError("checkpoint already exists; choose a new segment")
    if set(artifacts) & {"checkpoint.json", "report.md"} or receipt in {"checkpoint.json", "report.md"}:
        raise ValueError("reserved checkpoint filename")
    workdir = workdir.resolve() if workdir else run
    if workdir != run and (workdir.parent != run
                           or not re.fullmatch(r"attempt-[a-f0-9]{32}", workdir.name)):
        raise ValueError("checkpoint workspace must belong to the run")
    names = dict.fromkeys([*REQUIRED, *artifacts, *([receipt] if receipt else [])])
    data = {name: read_input(workdir, name) for name in names}
    baseline, review = (load_json(data[n]) for n in REQUIRED)
    record = load_json(data[receipt]) if receipt else None
    if any(obj["run_id"] != run.name for obj in (baseline, review, *([record] if record else []))):
        raise ValueError("run ID mismatch")
    now = now or datetime.now(NY)
    start = timestamp(baseline["started_at"])
    end = timestamp(baseline["execution_deadline"])
    if now.utcoffset() is None or now < start:
        raise ValueError("checkpoint precedes its real audit start")
    report = report.strip()
    if run.name not in report or "INCOMPLETE" not in report:
        raise ValueError("the user-visible report must identify this run and say INCOMPLETE")
    manifest = {
        "schema_version": 1, "run_id": run.name, "segment": segment, "phase": stage,
        "captured_at": now.isoformat(), "started_at": start.isoformat(),
        "deadline": end.isoformat(), "status": "INCOMPLETE",
        "accounting": "CHECKPOINT_ONLY", "queue_updated": False,
        "metrics": statistics(baseline, review, record),
    }
    if receipt:
        manifest["receipt"] = receipt
    counts = checkpoint_accounting(data, receipt, manifest["metrics"])
    if counts is not None:
        # Do not carry a stale auto-generated block forward from a prior report.
        report = report.split(REPORT_MARKER, 1)[0].strip()
        if run.name not in report or "INCOMPLETE" not in report:
            raise ValueError("checkpoint report must identify the audit")
        manifest["report_accounting"] = counts
        report += "\n\n" + accounting_section(counts).rstrip()
    data["report.md"] = (report + "\n").encode()
    manifest["files"] = {name: digest(payload) for name, payload in data.items()}
    # Keep terminal validation/report/receipts independently readable.
    use_compact = compact_payload and "execution-validation.json" not in data
    previous = committed_predecessor(run) if use_compact else None
    temp = Path(tempfile.mkdtemp(prefix=".audit-checkpoint-", dir=run))
    try:
        storage = deduplicate(segment, data, previous) if use_compact else None
        if storage:
            manifest["storage"] = storage
        for name, payload in data.items():
            if storage and name in storage["files"]:
                continue
            target = temp / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        (temp / "checkpoint.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        temp.rename(final)
        # Never report a saved checkpoint before reconstructing its original bytes.
        verify(final)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    return manifest


def verify(directory):
    directory = directory.resolve()
    manifest = load_json(read_input(directory, "checkpoint.json"))
    if (manifest.get("run_id") != directory.parent.name
            or manifest.get("segment") != directory.name
            or manifest.get("status") != "INCOMPLETE"
            or manifest.get("accounting") != "CHECKPOINT_ONLY"
            or manifest.get("queue_updated") is not False):
        raise ValueError("invalid checkpoint identity or accounting claim")
    files = manifest["files"]
    if manifest.get("receipt") and manifest["receipt"] not in files:
        raise ValueError("checkpoint receipt is missing from its digests")
    if not set((*REQUIRED, "report.md")) <= files.keys():
        raise ValueError("checkpoint is missing required artifacts")
    storage = manifest.get("storage")
    referenced = {}
    if storage is not None:
        referenced = storage.get("files")
        if (storage.get("format") != FORMAT or not isinstance(referenced, dict)
                or not referenced or not set(referenced) <= set(files) or "report.md" in referenced):
            raise ValueError("invalid deduplicated checkpoint storage index")
    accounting_inputs = {}
    needed = {*REQUIRED, "report.md", "execution-preview.json", "execution-validation.json",
              manifest.get("receipt")}
    for name, expected in files.items():
        # Even if someone materialized an extra logical ledger, verify the
        # immutable referenced representation independently before publication.
        if name in referenced:
            payload = restore_reference(directory / name, raw_artifact_bytes)
        else:
            payload = read_input(directory, name)
        if digest(payload) != expected:
            raise ValueError(f"checkpoint digest mismatch: {name}")
        if name in needed:
            accounting_inputs[name] = payload
    baseline, review = (load_json(accounting_inputs[n]) for n in REQUIRED)
    if baseline.get("finalization_deadline") and manifest.get("receipt"):
        receipt = load_json(accounting_inputs[manifest["receipt"]])
        metrics = statistics(baseline, review, receipt)
        counts = checkpoint_accounting(accounting_inputs, manifest["receipt"], metrics)
        if (manifest.get("metrics") != metrics or manifest.get("report_accounting") != counts
                or not accounting_inputs["report.md"].decode().endswith(accounting_section(counts))):
            raise ValueError("checkpoint report accounting differs from its verified inputs")
    return manifest


def publication_plan(directory, root, *, verified_manifest=None):
    """List exact physical blobs and committed file dependencies, not logical paths."""
    directory, root = directory.resolve(), root.resolve()
    manifest = verified_manifest if verified_manifest is not None else verify(directory)
    storage = manifest.get("storage", {}).get("files", {})
    physical = {"checkpoint.json", *(name for name in manifest["files"] if name not in storage)}
    def entry(path):
        body = raw_artifact_bytes(path)
        return {"path": str(path.relative_to(root)), "bytes": len(body), "sha256": digest(body),
                "git_blob": hashlib.sha1(f"blob {len(body)}\0".encode() + body).hexdigest()}
    return {"checkpoint": str((directory / "checkpoint.json").relative_to(root)),
            "publish": [entry(directory / name) for name in sorted(physical)],
            "parent_dependencies": [entry(directory.parent / ref["segment"] / name)
                                    for name, ref in sorted(storage.items())]}

def read_late_handoff(root, pointer, segment, manifest_name):
    name = pointer.get("actual_final_summary")
    if not name:
        return {}
    if (root / name).parent != segment.parent:
        raise ValueError("late handoff is outside the checkpoint run")
    handoff = load_json(read_input(root, name))
    if (handoff.get("run_id") != pointer["run_id"]
            or handoff.get("linked_remote_checkpoint", {}).get("path") != manifest_name):
        raise ValueError("late handoff belongs to another checkpoint")
    return {
        "path": name,
        "observations": handoff.get("after_remote_checkpoint", []),
    }


def continuation_plan(root):
    """Read the durable handoff without importing any prior audit decisions."""
    root = root.resolve()
    state = load_json(read_input(root, "data/audit_state.json"))
    pointer = state.get("last_incomplete_checkpoint")
    if not pointer:
        return {"status": "NO_CHECKPOINT"}

    runs = root / "research/audit-runs"
    manifest_name = pointer["manifest"]
    manifest_path = root / manifest_name
    read_input(root, manifest_name)
    segment = manifest_path.parent
    if segment.parent.parent != runs or manifest_path.name != "checkpoint.json":
        raise ValueError("invalid audit-state checkpoint path")
    manifest = verify(segment)
    if manifest["run_id"] != pointer["run_id"]:
        raise ValueError("audit-state checkpoint belongs to another run")

    baseline, review = (load_json(read_input(segment, name)) for name in REQUIRED)
    if any(item["run_id"] != manifest["run_id"] for item in (baseline, review)):
        raise ValueError("checkpoint ledger belongs to another run")
    receipt_name = pointer.get("receipt")
    receipt_rows = {}
    gap_rows = {}
    if receipt_name:
        receipt = Path(receipt_name)
        if receipt.parent != segment.relative_to(root) or receipt.name not in manifest["files"]:
            raise ValueError("audit-state receipt is outside the verified checkpoint")
        saved_receipt = load_json(read_input(segment, receipt.name))
        if saved_receipt["run_id"] != manifest["run_id"]:
            raise ValueError("checkpoint receipt belongs to another run")
        receipt_rows = {row["source_id"]: row for row in saved_receipt["sources"]}
        gap_files = {"gap-review.json", "gap-review-working.json"} & manifest["files"].keys()
        if len(gap_files) == 1:
            gap_review = load_json(read_input(segment, next(iter(gap_files))))
            errors, _ = validate_gap_review(gap_review, saved_receipt)
            if not errors:
                gap_rows = {row["source_id"]: row for row in gap_review["rows"]}

    source_ids = set(baseline["source_ids"]) | set(review.get("added_source_ids", []))
    source_reviews = {item["source_id"]: item for item in review["source_reviews"]}
    updates = {item["issue_id"]: item for item in review["issue_updates"]}
    leads = {item["url"]: item for item in review["leads"]}
    coverage = {(item["region"], item["pass"]) for item in review["discovery_queries"]}
    pending_sources = source_ids - source_reviews.keys()
    late_handoff = read_late_handoff(root, pointer, segment, manifest_name)
    late_source_ids = {item["source_id"] for item in late_handoff.get("observations", [])}
    earlier_priorities = []
    if "continuation-plan.json" in manifest["files"]:
        earlier = load_json(read_input(segment, "continuation-plan.json"))
        if earlier.get("status") == "HANDOFF_ONLY":
            earlier_priorities = [
                sid for sid in earlier.get("sources_without_decision", [])
                if sid in pending_sources - late_source_ids
            ]
    source_order = [
        *earlier_priorities,
        *sorted(pending_sources - late_source_ids - set(earlier_priorities)),
        *sorted(pending_sources & late_source_ids),
    ]
    inventory_path = root / "data/source_inventory.json"
    inventory = {s["id"]: s for s in load_json(read_input(root, "data/source_inventory.json"))["sources"]} if inventory_path.is_file() else {}
    restriction_path = root / "data/source_access_restrictions.json"
    restrictions = load_json(read_input(root, "data/source_access_restrictions.json")).get("routes", []) if restriction_path.is_file() else []
    frozen_routes = baseline.get("source_routes_at_start", {})
    source_reviews_to_finish = []
    previous_external_source_gaps = []
    for sid, item in sorted(source_reviews.items()):
        steps = item.get("remaining_available_steps") or []
        gap = gap_rows.get(sid, {})
        if not steps and gap.get("processing_assessment") == "external_blocker":
            routes = list(dict.fromkeys([*frozen_routes.get(sid, []),
                                        *configured_routes(inventory.get(sid, {}))]))
            missing = route_coverage(routes, receipt_rows.get(sid, {}), restrictions, root,
                                     timestamp(manifest["started_at"]), timestamp(manifest["captured_at"]))
            if missing:
                source_reviews_to_finish.append({"source_id": sid, "next_steps": [
                    f"Resolve recorded route accounting or run exact-route preflight: {url}"
                    for url in missing]})
                continue
            previous_external_source_gaps.append({
                "source_id": sid,
                "remaining_fact": gap["completion_decision"]["remaining_fact"],
                "recheck_action": gap["next_action"],
            })
            continue
        steps = steps or gap.get("unperformed_steps", [])
        if steps or not receipt_rows.get(sid, {}).get("processing_complete"):
            source_reviews_to_finish.append({"source_id": sid, "next_steps": steps})

    return {
        "status": "HANDOFF_ONLY",
        "prior_run_id": manifest["run_id"],
        "checkpoint": manifest_name,
        "captured_at": manifest["captured_at"],
        "report": str((segment / "report.md").relative_to(root)),
        "prior_metrics": manifest["metrics"],
        "previously_unreviewed_sources_first": earlier_priorities,
        "sources_without_decision": source_order,
        "late_handoff": late_handoff or None,
        "source_reviews_to_finish": source_reviews_to_finish,
        "previous_external_source_gaps": previous_external_source_gaps,
        "inherited_issues_without_decision": sorted(
            {item["issue_id"] for item in baseline["issues"]} - updates.keys()
        ),
        "available_issue_steps": [
            {"issue_id": iid, "next_action": item["next_action"]}
            for iid, item in sorted(updates.items()) if item["state"] == "OPEN_AVAILABLE"
        ],
        "undecided_leads": sorted(set(review.get("discovered_urls", [])) - leads.keys()),
        "available_lead_steps": [
            {"url": url, "next_steps": item["unperformed_steps"]}
            for url, item in sorted(leads.items()) if item.get("unperformed_steps")
        ],
        "missing_region_passes_in_snapshot": sorted(
            {(region, phase) for region in REGIONS for phase in PASSES} - coverage
        ),
        "prior_deadline_ledger": review.get("deadline_review_ref"),
        "prior_final_checks_pending": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("save")
    capture.add_argument("run", type=Path)
    capture.add_argument("segment")
    capture.add_argument("--stage", required=True, choices=STAGES)
    capture.add_argument("--report", type=Path, required=True)
    capture.add_argument("--receipt")
    capture.add_argument("--workdir", type=Path)
    capture.add_argument("--artifact", action="append", default=[])
    capture.add_argument("--raw", action="store_true", help="save self-contained files without deduplication")
    extract = sub.add_parser("extract")
    extract.add_argument("directory", type=Path)
    extract.add_argument("name")
    extract.add_argument("--output", type=Path, required=True)
    plan = sub.add_parser("publish-plan")
    plan.add_argument("directory", type=Path)
    plan.add_argument("--root", type=Path, default=Path.cwd())
    check = sub.add_parser("verify")
    check.add_argument("directory", type=Path)
    resume = sub.add_parser("plan")
    resume.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        if args.command == "save":
            result = save(args.run, args.segment, args.stage,
                          args.report.read_text(), args.artifact, args.receipt, workdir=args.workdir,
                          compact_payload=not args.raw)
        elif args.command == "extract":
            manifest = verify(args.directory)
            if args.name not in manifest["files"]:
                raise ValueError("artifact not listed in checkpoint")
            if args.output.exists() or args.output.is_symlink():
                raise ValueError("refusing to overwrite extraction target")
            if args.output.resolve().is_relative_to(args.directory.resolve()):
                raise ValueError("extract outside the immutable checkpoint directory")
            payload = read_input(args.directory.resolve(), args.name)
            with args.output.open("xb") as handle:
                handle.write(payload)
            result = {"extracted": str(args.output), "sha256": digest(payload)}
        elif args.command == "publish-plan":
            result = publication_plan(args.directory, args.root)
        elif args.command == "verify":
            result = verify(args.directory)
        else:
            result = continuation_plan(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"checkpoint error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
