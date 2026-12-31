#!/usr/bin/env python3
"""Decide, record and restore attempts of the same daily clinical audit."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

from audit_checkpoint import NY, REQUIRED, STAGES, load_json, read_input, timestamp, verify
from audit_execution_gate import write

LEASE = timedelta(minutes=35)
MAX_ATTEMPTS = 3
RUNS = Path("research/audit-runs")


def journal_path(day):
    return Path("research/audit-control") / f"{day.isoformat()}.json"


def read_journal(root, day):
    path = journal_path(day)
    if not (root / path).exists():
        return {"schema_version": 1, "day": day.isoformat(), "run_id": None,
                "checkpoint": None, "attempts": []}
    record = load_json(read_input(root, str(path)))
    if record["schema_version"] != 1 or record["day"] != day.isoformat():
        raise ValueError("audit journal version or date mismatch")
    return record


def decide(record, now):
    attempts = record["attempts"]
    if not attempts:
        return "START"
    last = attempts[-1]
    if last["status"] == "COMPLETE":
        return "COMPLETE"
    if last["status"] == "RUNNING" and now < timestamp(last["lease_until"]):
        return "ACTIVE"
    if len(attempts) >= MAX_ATTEMPTS:
        return "EXHAUSTED"
    return "RESUME" if record["checkpoint"] else "RESTART"


def owner_status(record, now, owner=None):
    """A monitoring check and a check by the running executor are different."""
    action = decide(record, now)
    if owner is None:
        return action
    if not re.fullmatch(r"[a-f0-9]{32}", owner):
        raise ValueError("supply the executor's own retained attempt UUID")
    if action == "ACTIVE" and record["attempts"][-1]["owner"] == owner:
        return "CONTINUE"
    # An existing executor must never use a monitor's RESUME/RESTART action
    # as permission to reclaim or publish after losing its own lease.
    return "LOST_OWNERSHIP"


def claim(record, owner, role, now):
    action = decide(record, now)
    if action in {"ACTIVE", "COMPLETE", "EXHAUSTED"}:
        return action
    if role == "scheduled" and action != "START":
        return "RECOVERY_REQUIRED"
    if not re.fullmatch(r"[a-f0-9]{32}", owner):
        raise ValueError("use a fresh UUID hex for the attempt owner")
    attempts = record["attempts"]
    if any(item["owner"] == owner for item in attempts):
        raise ValueError("attempt owner IDs cannot be reused")
    if attempts and attempts[-1]["status"] == "RUNNING":
        attempts[-1].update(status="INTERRUPTED", detected_at=now.isoformat(),
                            reason="lease expired without a terminal record")
    if not record["checkpoint"]:
        record["run_id"] = f"daily-{now.astimezone(NY):%Y%m%dT%H%M%S%z}-{owner[:8]}"
    boundary = now.astimezone(NY).replace(hour=6, minute=0, second=0, microsecond=0)
    deadline = boundary if role == "scheduled" else now.astimezone(timezone.utc) + timedelta(hours=3)
    if deadline <= now:
        raise ValueError("the primary audit window has closed")
    attempts.append({"owner": owner, "role": role, "status": "RUNNING", "stage": "boot",
                     "started_at": now.isoformat(), "updated_at": now.isoformat(),
                     "lease_until": min(now + LEASE, deadline).isoformat(),
                     "deadline": deadline.isoformat(), "reason": None})
    return action


def active_attempt(record, owner, now):
    if decide(record, now) != "ACTIVE" or record["attempts"][-1]["owner"] != owner:
        raise ValueError("this attempt no longer owns the audit")
    return record["attempts"][-1]


def checked_checkpoint(root, record, relative):
    path = Path(relative)
    if (path.parent.parent != RUNS / record["run_id"] or path.name != "checkpoint.json"
            or not re.fullmatch(r"segment-[A-Za-z0-9][A-Za-z0-9_-]*", path.parent.name)):
        raise ValueError("checkpoint must belong to the active audit")
    read_input(root, relative)
    manifest = verify(root / path.parent)
    return root / path.parent, manifest


def check_attempt_report(root, record, owner, report, *, owner_directory_only=False):
    run = RUNS / record["run_id"]
    work = run / f"attempt-{owner}"
    allowed_parents = {work} if owner_directory_only else {run, work}
    if not report or Path(report).parent not in allowed_parents or Path(report).suffix != ".md":
        raise ValueError("report must belong to this audit attempt")
    report_body = read_input(root, report).decode()
    if record["run_id"] not in report_body or not report_body.strip():
        raise ValueError("report must identify this audit")


def record_progress(root, record, owner, now, stage, checkpoint, reason, report):
    attempts = record["attempts"]
    if (stage == "stopped" and attempts and attempts[-1]["owner"] == owner
            and attempts[-1]["status"] == "RUNNING"):
        attempt = attempts[-1]
    else:
        attempt = active_attempt(record, owner, now)
    if checkpoint:
        _, manifest = checked_checkpoint(root, record, checkpoint)
        if (manifest["phase"] not in ({"validation", "publication"} if stage == "complete" else {stage})) or not (
                timestamp(attempt["started_at"]) <= timestamp(manifest["captured_at"]) <= now):
            raise ValueError("checkpoint must match this attempt and stage")
        previous = record["checkpoint"]
        if previous and previous != checkpoint:
            _, previous_manifest = checked_checkpoint(root, record, previous)
            if timestamp(manifest["captured_at"]) <= timestamp(previous_manifest["captured_at"]):
                raise ValueError("checkpoint would move the audit backwards")
        record["checkpoint"] = checkpoint
    if stage == "complete":
        relative = record.get("checkpoint")
        if not relative:
            raise ValueError("completion requires a verified final checkpoint with execution gate and report")
        segment, manifest = checked_checkpoint(root, record, relative)
        if (manifest["phase"] not in {"validation", "publication"}
                or "execution-validation.json" not in manifest["files"]):
            raise ValueError("completion requires the final execution gate inside the verified checkpoint")
        validation = load_json(read_input(segment, "execution-validation.json"))
        if (validation.get("run_id") != record["run_id"] or validation.get("status") != "PASS"
                or validation.get("execution") != "PASS" or not validation.get("ended_at")
                or not timestamp(attempt["started_at"]) <= timestamp(validation["ended_at"]) <= now):
            raise ValueError("completion requires the final execution gate to pass")
        expected = str((segment / "report.md").relative_to(root))
        if report != expected or record["run_id"] not in read_input(segment, "report.md").decode():
            raise ValueError("terminal report must be the verified final checkpoint report")
        attempt.update(status="COMPLETE", report=report)
    elif stage == "stopped":
        if not reason or not reason.strip():
            raise ValueError("record the actual reason for stopping")
        if report is not None:
            check_attempt_report(root, record, owner, report, owner_directory_only=True)
            attempt["report"] = report
        attempt.update(status="STOPPED", reason=reason.strip())
    else:
        attempt["lease_until"] = min(now + LEASE, timestamp(attempt["deadline"])).isoformat()
    attempt.update(stage=stage, updated_at=now.isoformat())


def recovery_snapshot(root, record):
    """Read and validate the exact recoverable snapshot without claiming."""
    segment, manifest = checked_checkpoint(root, record, record["checkpoint"])
    recovered = {}
    for name in REQUIRED:
        recovered[name] = load_json(read_input(segment, name))
        if recovered[name]["run_id"] != record["run_id"]:
            raise ValueError("checkpoint input belongs to another audit")
    baseline, review = (recovered[name] for name in REQUIRED)
    if timestamp(baseline["started_at"]) != timestamp(manifest["started_at"]):
        raise ValueError("checkpoint has a different start time")
    if review.get("ended_at") or review.get("stop", {}).get("reason"):
        raise ValueError("restore an in-progress checkpoint, not a finalized review")
    receipt = None
    if manifest.get("receipt"):
        receipt = load_json(read_input(segment, manifest["receipt"]))
        if receipt["run_id"] != record["run_id"]:
            raise ValueError("receipt belongs to another audit")
    elif manifest["phase"] != "initialized":
        raise ValueError("working receipt missing from the checkpoint")
    return segment, manifest, recovered, receipt


def claim_ready(root, record, owner, role, now):
    # Fail before changing the journal or consuming an attempt when a
    # snapshot is unavailable, corrupt or cannot be restored.
    if role == "recovery" and decide(record, now) == "RESUME":
        recovery_snapshot(root, record)
    return claim(record, owner, role, now)


def restore(root, record, owner, now):
    attempt = active_attempt(record, owner, now)
    if attempt["role"] != "recovery" or not record["checkpoint"]:
        raise ValueError("restoration requires a claimed recovery and a verified checkpoint")
    segment, manifest, recovered, receipt = recovery_snapshot(root, record)
    run = segment.parent
    baseline = recovered[REQUIRED[0]]
    baseline.setdefault("original_execution_deadline", baseline["execution_deadline"])
    baseline["execution_deadline"] = attempt["deadline"]
    # Every destination is attempt-specific. An older executor cannot overwrite it.
    target = run / f"attempt-{owner}"
    if target.exists():
        raise ValueError("attempt workspace already exists")
    for name, value in recovered.items():
        write(target / name, value)
    if receipt is not None:
        write(target / "receipt-working.json", receipt)
    return {"workdir": str(target.relative_to(root)), "run_id": record["run_id"],
            "checkpoint": record["checkpoint"], "metrics": manifest["metrics"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status")
    status.add_argument("--owner", help="own locally retained attempt UUID; never obtain it from the journal")
    start = sub.add_parser("claim")
    start.add_argument("role", choices=("scheduled", "recovery"))
    start.add_argument("owner")
    progress = sub.add_parser("record")
    progress.add_argument("owner")
    progress.add_argument("stage", choices=("boot", *STAGES, "complete", "stopped"))
    progress.add_argument("--checkpoint")
    progress.add_argument("--reason")
    progress.add_argument("--report")
    recovery = sub.add_parser("restore")
    recovery.add_argument("owner")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        now = datetime.now(timezone.utc)
        day = now.astimezone(NY).date()
        path = journal_path(day)
        record = read_journal(root, day)
        result = {}
        if args.command == "status":
            result = {"action": owner_status(record, now, args.owner), **record}
        elif args.command == "claim":
            action = claim_ready(root, record, args.owner, args.role, now)
            if action in {"START", "RESUME", "RESTART"}:
                write(root / path, record)
            result = {"action": action, **record}
        elif args.command == "record":
            record_progress(root, record, args.owner, now, args.stage,
                            args.checkpoint, args.reason, args.report)
            write(root / path, record)
            result = record
        elif args.command == "restore":
            result = restore(root, record, args.owner, now)
        print(json.dumps({"journal": str(path), **result}, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"audit recovery error: {exc}\n")


if __name__ == "__main__":
    main()
