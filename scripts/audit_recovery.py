#!/usr/bin/env python3
"""Decide, record and restore attempts of the same daily clinical audit."""

from __future__ import annotations

import argparse
import hashlib
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess

from audit_checkpoint import NY, REQUIRED, STAGES, load_json, read_input, timestamp, verify, publication_plan
from audit_execution_gate import write

LEASE = timedelta(minutes=35)
FINALIZATION_GRACE = timedelta(minutes=30)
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


def publication_deadline(attempt):
    # Old attempts retain their original boundary; only a new claim gains grace.
    return timestamp(attempt.get("finalization_deadline", attempt["deadline"]))


def work_phase(attempt, now):
    return "RESEARCH" if now < timestamp(attempt["deadline"]) else "FINALIZATION_ONLY"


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
    finalization_deadline = deadline.astimezone(timezone.utc) + FINALIZATION_GRACE
    attempts.append({"owner": owner, "role": role, "status": "RUNNING", "stage": "boot",
                     "started_at": now.isoformat(), "updated_at": now.isoformat(),
                     "lease_until": min(now + LEASE, finalization_deadline).isoformat(),
                     "deadline": deadline.isoformat(),
                     "finalization_deadline": finalization_deadline.isoformat(), "reason": None})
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


def record_progress(root, record, owner, now, stage, checkpoint, reason, report, failure_evidence=None):
    # Even STOPPED is a publication. Never permit a stale executor to write.
    attempt = active_attempt(record, owner, now)
    if work_phase(attempt, now) == "FINALIZATION_ONLY" and stage not in {
            "validation", "publication", "complete", "stopped"}:
        raise ValueError("research deadline reached; finalization only")
    if failure_evidence and stage != "stopped":
        raise ValueError("failure evidence is only for STOPPED")
    failure = None
    if stage == "stopped" and "finalization_deadline" in attempt:
        if work_phase(attempt, now) == "RESEARCH" and not failure_evidence:
            raise ValueError("early STOPPED requires saved actual runtime/validation failure evidence")
        if failure_evidence:
            path = Path(failure_evidence)
            work = RUNS / record["run_id"] / f"attempt-{owner}"
            if not path.is_relative_to(work):
                raise ValueError("failure evidence must belong to this attempt workspace")
            body = read_input(root, failure_evidence)
            if not body.strip():
                raise ValueError("failure evidence is empty")
            failure = {"path": failure_evidence, "sha256": hashlib.sha256(body).hexdigest()}
    # Apply changes transactionally: rejected terminal records must not move
    # the durable checkpoint pointer even in callers using this function.
    previous = record["checkpoint"]
    candidate = previous
    if checkpoint:
        _, manifest = checked_checkpoint(root, record, checkpoint)
        permitted_phases = ({"validation", "publication"} if stage == "complete" else
                            set(STAGES) if stage == "stopped" else {stage})
        if (manifest["phase"] not in permitted_phases) or not (
                timestamp(attempt["started_at"]) <= timestamp(manifest["captured_at"]) <= now):
            raise ValueError("checkpoint must match this attempt and stage")
        if previous and previous != checkpoint:
            _, previous_manifest = checked_checkpoint(root, record, previous)
            if timestamp(manifest["captured_at"]) <= timestamp(previous_manifest["captured_at"]):
                raise ValueError("checkpoint would move the audit backwards")
        if "finalization_deadline" in attempt and timestamp(manifest["deadline"]) != timestamp(attempt["deadline"]):
            raise ValueError("checkpoint deadline differs from the confirmed claim")
        if stage != "complete":
            # A terminal gate/review cannot become the sole resumable snapshot.
            saved_review = load_json(read_input(root / Path(checkpoint).parent, "execution-review.json"))
            if saved_review.get("ended_at") or saved_review.get("stop", {}).get("reason") or "execution-validation.json" in manifest["files"]:
                raise ValueError("only a resumable in-progress checkpoint may advance before COMPLETE")
        candidate = checkpoint
    if stage == "complete":
        relative = candidate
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
            if candidate and report == str(Path(candidate).parent / "report.md"):
                # Use the actual verified segment report rather than a duplicate
                # path that might never be uploaded. Also works for older attempts.
                segment, _ = checked_checkpoint(root, record, candidate)
                if record["run_id"] not in read_input(segment, "report.md").decode():
                    raise ValueError("report must identify this audit")
            elif candidate and "finalization_deadline" in attempt:
                raise ValueError("stopped report must be the verified resumable checkpoint report")
            else:
                check_attempt_report(root, record, owner, report, owner_directory_only=True)
            attempt["report"] = report
        elif candidate and "finalization_deadline" in attempt:
            checked_checkpoint(root, record, candidate)
            attempt["report"] = str(Path(candidate).parent / "report.md")
        attempt.update(status="STOPPED", reason=reason.strip())
        if failure:
            attempt["failure_evidence"] = failure
    else:
        attempt["lease_until"] = min(now + LEASE, publication_deadline(attempt)).isoformat()
    record["checkpoint"] = candidate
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
    if work_phase(attempt, now) != "RESEARCH":
        raise ValueError("research deadline reached; cannot restore for new clinical work")
    if attempt["role"] != "recovery" or not record["checkpoint"]:
        raise ValueError("restoration requires a claimed recovery and a verified checkpoint")
    segment, manifest, recovered, receipt = recovery_snapshot(root, record)
    run = segment.parent
    baseline = recovered[REQUIRED[0]]
    baseline.setdefault("original_execution_deadline", baseline["execution_deadline"])
    baseline["execution_deadline"] = attempt["deadline"]
    if "finalization_deadline" in attempt:
        baseline["finalization_deadline"] = attempt["finalization_deadline"]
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


def verify_publication(root, record, owner, commit, parent):
    """Validate an actual CAS readback; no branch update or lease renewal."""
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    if git("rev-parse", "HEAD") != commit:
        raise ValueError("sync a clean readback checkout to the published commit first")
    parents = [line.split()[1] for line in git("cat-file", "-p", commit).splitlines()
               if line.startswith("parent ")]
    if parents != [parent]:
        raise ValueError("publication must have the exact fresh sole parent")
    journal = str(journal_path(datetime.fromisoformat(record["day"]).date()))
    if json.loads(git("show", f"{commit}:{journal}")) != record:
        raise ValueError("local journal differs from published journal")
    attempt = record["attempts"][-1]
    if attempt["owner"] != owner:
        raise ValueError("published journal does not contain this attempt")
    def check_blob(entry, revision):
        if git("rev-parse", f"{revision}:{entry['path']}") != entry["git_blob"]:
            raise ValueError(f"published blob differs: {entry['path']}")
    if record.get("checkpoint"):
        segment, manifest = checked_checkpoint(root, record, record["checkpoint"])
        plan = publication_plan(segment, root, verified_manifest=manifest)
        for entry in plan["publish"]:
            check_blob(entry, commit)
        # Every reference must already exist in the same exact CAS parent.
        for entry in plan["parent_dependencies"]:
            check_blob(entry, parent)
            check_blob(entry, commit)
        if attempt.get("report") == str(Path(record["checkpoint"]).parent / "report.md"):
            # Verified by publication_plan above.
            report = attempt["report"]
        else:
            report = attempt.get("report")
            if report:
                check_attempt_report(root, record, owner, report, owner_directory_only=True)
                if git("hash-object", "--no-filters", "--", report) != git("rev-parse", f"{commit}:{report}"):
                    raise ValueError("published report differs from local file")
    else:
        report = attempt.get("report")
        if report:
            check_attempt_report(root, record, owner, report, owner_directory_only=True)
            if git("hash-object", "--no-filters", "--", report) != git("rev-parse", f"{commit}:{report}"):
                raise ValueError("published report differs from local file")
    if attempt.get("failure_evidence"):
        failure = attempt["failure_evidence"]
        body = read_input(root, failure["path"])
        if (hashlib.sha256(body).hexdigest() != failure["sha256"]
                or git("rev-parse", f"{commit}:{failure['path']}") !=
                hashlib.sha1(f"blob {len(body)}\0".encode() + body).hexdigest()):
            raise ValueError("published failure evidence differs from the journal")
    if git("ls-remote", "origin", "refs/heads/main").split() != [commit, "refs/heads/main"]:
        raise ValueError("remote main moved or the publication is not confirmed")
    return {"status": "VERIFIED_REMOTE", "commit": commit, "parent": parent,
            "checkpoint": record.get("checkpoint"), "report": report,
            "attempt_status": attempt["status"]}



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
    progress.add_argument("--failure-evidence", help="required before research cutoff for a new STOPPED attempt")
    recovery = sub.add_parser("restore")
    recovery.add_argument("owner")
    published = sub.add_parser("verify-publication")
    published.add_argument("owner")
    published.add_argument("--commit", required=True)
    published.add_argument("--parent", required=True)
    published.add_argument("--day", help="journal day YYYY-MM-DD, if readback crosses midnight")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        now = datetime.now(timezone.utc)
        day = (datetime.fromisoformat(args.day).date()
               if args.command == "verify-publication" and args.day
               else now.astimezone(NY).date())
        path = journal_path(day)
        record = read_journal(root, day)
        result = {}
        if args.command == "status":
            action = owner_status(record, now, args.owner)
            result = {"action": action, **record}
            if action == "CONTINUE":
                attempt = record["attempts"][-1]
                result.update(work_phase=work_phase(attempt, now),
                              research_deadline=attempt["deadline"],
                              publication_deadline=publication_deadline(attempt).isoformat())
            elif action == "LOST_OWNERSHIP":
                result["instruction"] = ("Stop this executor; retire only its local owner token. "
                                         "A later independent invocation starts with ordinary status.")
        elif args.command == "claim":
            action = claim_ready(root, record, args.owner, args.role, now)
            if action in {"START", "RESUME", "RESTART"}:
                write(root / path, record)
            result = {"action": action, **record}
        elif args.command == "record":
            record_progress(root, record, args.owner, now, args.stage,
                            args.checkpoint, args.reason, args.report, args.failure_evidence)
            write(root / path, record)
            result = record
        elif args.command == "restore":
            result = restore(root, record, args.owner, now)
        elif args.command == "verify-publication":
            result = verify_publication(root, record, args.owner, args.commit, args.parent)
        print(json.dumps({"journal": str(path), **result}, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"audit recovery error: {exc}\n")


if __name__ == "__main__":
    main()
