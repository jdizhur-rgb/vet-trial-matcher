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
    if raw.resolve() != raw or not raw.is_file():
        raise ValueError(f"expected a regular run artifact, not a link: {name}")
    return raw.read_bytes()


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
                any(a.get("method") != "restriction_review_no_request"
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


def save(run, segment, stage, report, artifacts=(), receipt=None, *, now=None):
    run = run.resolve()
    if (not re.fullmatch(r"segment-[A-Za-z0-9][A-Za-z0-9_-]*", segment)
            or stage not in STAGES):
        raise ValueError("expected a unique segment-* name and a known audit phase")
    final = run / segment
    if final.exists() or final.is_symlink():
        raise ValueError("checkpoint already exists; choose a new segment")
    if set(artifacts) & {"checkpoint.json", "report.md"} or receipt in {"checkpoint.json", "report.md"}:
        raise ValueError("reserved checkpoint filename")
    names = dict.fromkeys([*REQUIRED, *artifacts, *([receipt] if receipt else [])])
    data = {name: read_input(run, name) for name in names}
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
    data["report.md"] = (report + "\n").encode()
    manifest["files"] = {name: digest(payload) for name, payload in data.items()}
    temp = Path(tempfile.mkdtemp(prefix=".audit-checkpoint-", dir=run))
    try:
        for name, payload in data.items():
            target = temp / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        (temp / "checkpoint.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        temp.rename(final)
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
    if not set((*REQUIRED, "report.md")) <= files.keys():
        raise ValueError("checkpoint is missing required artifacts")
    for name, expected in files.items():
        if digest(read_input(directory, name)) != expected:
            raise ValueError(f"checkpoint digest mismatch: {name}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("save")
    capture.add_argument("run", type=Path)
    capture.add_argument("segment")
    capture.add_argument("--stage", required=True, choices=STAGES)
    capture.add_argument("--report", type=Path, required=True)
    capture.add_argument("--receipt")
    capture.add_argument("--artifact", action="append", default=[])
    check = sub.add_parser("verify")
    check.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "save":
            result = save(args.run, args.segment, args.stage,
                          args.report.read_text(), args.artifact, args.receipt)
        else:
            result = verify(args.directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"checkpoint error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
