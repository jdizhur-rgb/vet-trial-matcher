#!/usr/bin/env python3
"""Read-only audit archive size, integrity and retention-review inventory.

No file is removed and no Git ref is rewritten. Retention eligibility is not
permission to delete; an independently readable archive and reference review
must precede any migration.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import hashlib
import io
import os
import tarfile
import tempfile
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

from audit_snapshot_storage import restore

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "research/audit-runs/"
CONTROL = "research/audit-control/"
NY = ZoneInfo("America/New_York")
RETENTION_DAYS = 14
RUN_ID = re.compile(rb"daily-\d{8}T[A-Za-z0-9_-]+")


def inventory(root, *, verify_all=False, now=None):
    root = root.resolve()
    now = now or datetime.now(NY)
    if now.tzinfo is None:
        raise ValueError("timezone-aware time required")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    head = git("rev-parse", "HEAD").decode().strip()
    tree = {}
    for item in git("ls-tree", "-r", "-l", "-z", head).split(b"\0"):
        if not item:
            continue
        meta, name = item.split(b"\t", 1)
        mode, kind, sha, size = meta.decode().split()
        if kind == "blob" and mode in {"100644", "100755"}:
            tree[name.decode()] = (sha, int(size))
    runs = defaultdict(lambda: {"bytes": 0, "files": 0, "segment_bytes": 0})
    unique = {}
    for path, (sha, size) in tree.items():
        if not path.startswith(PREFIX):
            continue
        parts = path[len(PREFIX):].split("/")
        run = runs[parts[0]]
        run["bytes"] += size
        run["files"] += 1
        if len(parts) >= 3 and parts[1].startswith("segment-"):
            run["segment_bytes"] += size
        unique[sha] = size

    proc = subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    hashes = {}
    def blob(path):
        sha, size = tree[path]
        proc.stdin.write(sha.encode() + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        if len(header) != 3 or header[0].decode() != sha or int(header[2]) != size:
            raise ValueError(f"unreadable committed blob: {path}")
        content = proc.stdout.read(size)
        if len(content) != size or proc.stdout.read(1) != b"\n":
            raise ValueError(f"truncated committed blob: {path}")
        return content
    def sha256(path):
        sha = tree[path][0]
        if sha not in hashes:
            hashes[sha] = hashlib.sha256(blob(path)).hexdigest()
        return hashes[sha]

    checked = 0
    invalid = defaultdict(list)
    verified = set()
    legacy = set()
    def check_checkpoint(path):
        nonlocal checked
        if path in verified:
            return True
        if path in legacy or path in invalid:
            return False
        checked += 1
        folder = path.rsplit("/", 1)[0]
        try:
            manifest = json.loads(blob(path))
            if ("files" not in manifest and manifest.get("schema_version") is None
                    and manifest.get("run_id") == folder.split("/")[-2]):
                legacy.add(path)
                return False
            expected = manifest["files"]
            if (manifest["run_id"] != folder.split("/")[-2]
                    or manifest["segment"] != folder.split("/")[-1]
                    or manifest.get("status") != "INCOMPLETE"
                    or manifest.get("accounting") != "CHECKPOINT_ONLY"
                    or manifest.get("queue_updated") is not False
                    or not isinstance(expected, dict)
                    or not {"execution-baseline.json", "execution-review.json", "report.md"} <= expected.keys()):
                raise ValueError("invalid checkpoint identity or required files")
            if manifest.get("receipt") and manifest["receipt"] not in expected:
                raise ValueError("receipt not included in manifest")
            storage = manifest.get("storage", {})
            packed = storage.get("files", {})
            if not isinstance(packed, dict) or not packed.keys() <= expected.keys():
                raise ValueError("invalid storage index")
            for name, digest in expected.items():
                if Path(name).is_absolute() or ".." in Path(name).parts:
                    invalid[path].append({"file": name, "reason": "invalid_relative_path"})
                    continue
                try:
                    if name in packed:
                        payload = restore(root / folder / name,
                                          lambda p: blob(str(p.relative_to(root))))
                        actual = hashlib.sha256(payload).hexdigest()
                    else:
                        target = f"{folder}/{name}"
                        actual = sha256(target)
                    if actual != digest:
                        invalid[path].append({"file": name, "reason": "digest_mismatch"})
                except (KeyError, OSError, ValueError, TypeError):
                    invalid[path].append({"file": name, "reason": "missing_or_unusable_payload"})
        except (KeyError, OSError, ValueError, TypeError):
            invalid[path].append({"file": "checkpoint.json", "reason": "invalid_manifest"})
        if path in invalid:
            return False
        verified.add(path)
        return True

    decisions = Counter()
    candidates = []
    try:
        # A live data reference is conservative protection, even if not used
        # by recovery today. Reports/evidence remain forever; migration needs
        # independent archive readback and a full cross-run dependency review.
        protected = set()
        for path in tree:
            if path.startswith("data/") and path.endswith((".json", ".md")):
                protected.update(x.decode() for x in RUN_ID.findall(blob(path)))
        manifests = [p for p in tree if p.startswith(PREFIX) and
                     re.search(r"/segment-[^/]+/checkpoint\.json$", p)]
        by_run = defaultdict(list)
        for p in manifests:
            by_run[p.split("/")[2]].append(p)
        if verify_all:
            for p in manifests:
                check_checkpoint(p)
        journals = {}
        for path in tree:
            if path.startswith(CONTROL) and path.endswith(".json"):
                try:
                    journal = json.loads(blob(path))
                    if journal.get("run_id"):
                        journals[journal["run_id"]] = journal
                except (ValueError, TypeError):
                    decisions["invalid_journal"] += 1
        for run, stats in sorted(runs.items()):
            if not stats["segment_bytes"]:
                continue
            if not run.startswith("daily-"):
                decisions["non_daily_keep"] += 1
                continue
            j = journals.get(run)
            if not j or not j.get("attempts"):
                decisions["no_terminal_journal_keep"] += 1
                continue
            attempt = j["attempts"][-1]
            if attempt.get("status") != "COMPLETE":
                decisions["not_complete_keep"] += 1
                continue
            try:
                ended = datetime.fromisoformat(attempt["updated_at"].replace("Z", "+00:00"))
                if ended.tzinfo is None:
                    raise ValueError("missing timezone")
            except (ValueError, KeyError, TypeError):
                decisions["invalid_terminal_time_keep"] += 1
                continue
            if now - ended < timedelta(days=RETENTION_DAYS):
                decisions["within_retention_keep"] += 1
                continue
            if run in protected:
                decisions["current_reference_keep"] += 1
                continue
            terminal = j.get("checkpoint", "")
            matches = terminal in by_run[run]
            if not matches or attempt.get("report") != terminal.rsplit("/", 1)[0] + "/report.md":
                decisions["unverified_terminal_report_keep"] += 1
                continue
            try:
                validation = json.loads(blob(terminal.rsplit("/", 1)[0] + "/execution-validation.json"))
                if (validation.get("run_id") != run or validation.get("status") != "PASS"
                        or validation.get("execution") != "PASS"
                        or validation.get("errors") or validation.get("available_remaining")
                        or validation.get("missing_official_routes") != {}):
                    raise ValueError("unverified execution")
            except (KeyError, ValueError, TypeError):
                decisions["unverified_terminal_execution_keep"] += 1
                continue
            if not all(check_checkpoint(p) for p in by_run[run]):
                decisions["invalid_checkpoint_keep"] += 1
                continue
            decisions["eligible_for_archive_review"] += 1
            candidates.append({"run_id": run, "terminal_checkpoint": terminal,
                               "segment_bytes": stats["segment_bytes"],
                               "action": "verify independent archive and cross-run references before any migration"})
    finally:
        proc.stdin.close()
        proc.stdout.close()
        proc.wait()
    total = sum(r["bytes"] for r in runs.values())
    return {"head": head, "as_of": now.isoformat(),
            "retention_days_after_terminal_completion": RETENTION_DAYS,
            "audit_runs": len(runs), "audit_files": sum(r["files"] for r in runs.values()),
            "tree_bytes": total, "unique_uncompressed_blob_bytes": sum(unique.values()),
            "duplicate_tree_bytes": total - sum(unique.values()),
            "segment_tree_bytes": sum(r["segment_bytes"] for r in runs.values()),
            "newest_daily_runs": [{"run_id": k, **runs[k]} for k in sorted(runs, reverse=True)
                                  if k.startswith("daily-")][:14],
            "current_data_referenced_run_count": len(protected),
            "retention_decisions": dict(decisions), "archive_review_candidates": candidates,
            "integrity_scan": {"all_requested": verify_all, "checkpoints_total": len(manifests),
                               "checkpoints_checked": checked, "verified": len(verified),
                               "legacy_unverified": len(legacy), "invalid": len(invalid), "invalid_details": dict(invalid)},
            "automatic_deletion": False, "history_rewritten": False}


def export_archive(root, run, output, *, now=None):
    """Export a retention-review candidate as a verified exact-byte archive.

    Export is deliberately not deletion and not evidence of independent remote
    retention. The caller must store and read it back independently.
    """
    root = root.resolve()
    output = output.resolve()
    if output.is_relative_to(root) or output.exists():
        raise ValueError("archive output must be a new path outside the repository")
    report = inventory(root, now=now)
    if run not in {r["run_id"] for r in report["archive_review_candidates"]}:
        raise ValueError("run is not eligible for archive review")
    head = report["head"]
    day = datetime.strptime(run[6:14], "%Y%m%d").date()
    journal = f"{CONTROL}{day.isoformat()}.json"
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    rows = git("ls-tree", "-r", "-l", "-z", head, PREFIX + run, journal)
    files = {}
    for item in rows.split(b"\0"):
        if not item:
            continue
        meta, p = item.split(b"\t", 1)
        mode, kind, sha, size = meta.decode().split()
        path = p.decode()
        if (kind != "blob" or mode not in {"100644", "100755"}
                or not (path.startswith(PREFIX + run + "/") or path == journal)
                or ".." in Path(path).parts):
            raise ValueError("unsupported archive tree entry")
        files[path] = {"git_blob": sha, "bytes": int(size)}
    if journal not in files:
        raise ValueError("terminal journal absent from archive tree")
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmpname = tempfile.mkstemp(prefix=".audit-archive-", dir=output.parent)
    os.close(fd)
    tmp = Path(tmpname)
    archive_index = {"format": "audit-archive-v1", "source_head": head, "run_id": run,
                     "files": files}
    try:
        with tarfile.open(tmp, "w:gz", compresslevel=6) as archive:
            for path, meta in sorted(files.items()):
                payload = git("cat-file", "blob", meta["git_blob"])
                if len(payload) != meta["bytes"]:
                    raise ValueError("archive source length mismatch")
                meta["sha256"] = hashlib.sha256(payload).hexdigest()
                info = tarfile.TarInfo(path)
                info.size = len(payload)
                archive.addfile(info, io.BytesIO(payload))
            manifest = json.dumps(archive_index, ensure_ascii=False, sort_keys=True).encode()
            info = tarfile.TarInfo("archive-manifest.json")
            info.size = len(manifest)
            archive.addfile(info, io.BytesIO(manifest))
        # Reopen the physical archive and validate every member and original hash.
        with tarfile.open(tmp, "r:gz") as archive:
            seen = set()
            for member in archive:
                if not member.isfile() or member.name in seen:
                    raise ValueError("invalid archive member")
                seen.add(member.name)
                payload = archive.extractfile(member).read()
                if member.name == "archive-manifest.json":
                    if payload != manifest:
                        raise ValueError("archive manifest mismatch")
                elif member.name not in files or hashlib.sha256(payload).hexdigest() != files[member.name]["sha256"]:
                    raise ValueError("archive payload digest mismatch")
            if seen != set(files) | {"archive-manifest.json"}:
                raise ValueError("incomplete archive readback")
        with tmp.open("rb") as handle:
            archive_hash = hashlib.file_digest(handle, "sha256").hexdigest()
        os.link(tmp, output)  # no overwrite even if another process creates it
        return {"archive": str(output), "source_head": head, "run_id": run,
                "file_count": len(files), "bytes": output.stat().st_size,
                "archive_sha256": archive_hash, "local_readback": "PASS",
                "independent_remote_readback": "NOT_PERFORMED", "main_files_removed": False}
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--verify", action="store_true", help="hash every historical checkpoint payload")
    parser.add_argument("--export-run", help="export an eligible run without deleting it")
    parser.add_argument("--output", type=Path, help="new external archive .tar.gz path")
    args = parser.parse_args()
    if bool(args.export_run) != bool(args.output):
        parser.error("--export-run and --output must be provided together")
    try:
        result = (export_archive(args.root, args.export_run, args.output)
                  if args.export_run else inventory(args.root, verify_all=args.verify))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"archive inventory error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
