"""Exercise recovery with a killed worker and a new clean working directory."""

from datetime import datetime, timedelta, timezone
import json
import copy
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from audit_checkpoint import save
from audit_execution_gate import PASSES, REGIONS, validate, write, ledger_hashes
from audit_recovery import claim, claim_ready, decide, owner_status, journal_path, read_journal, record_progress, restore, work_phase, verify_publication


class AuditRecoveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.now = datetime(2026, 12, 6, 8, tzinfo=timezone.utc)
        self.day = self.now.date()
        self.primary, self.backup, self.retry = ("1" * 32, "2" * 32, "3" * 32)
        self.record = read_journal(self.root, self.day)

    def failure_fixture(self, record, owner):
        path = Path("research/audit-runs") / record["run_id"] / f"attempt-{owner}" / "failure.log"
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text("Fixture: actual subprocess exited with error 79")
        return str(path)

    def test_delayed_duplicate_and_bounded_retries(self):
        self.assertEqual("START", claim(self.record, self.primary, "scheduled", self.now))
        self.assertEqual("ACTIVE", claim(self.record, self.backup, "recovery", self.now))
        later = self.now + timedelta(minutes=36)
        self.assertEqual("RECOVERY_REQUIRED", claim(self.record, self.backup, "scheduled", later))
        self.assertEqual("RESTART", claim(self.record, self.backup, "recovery", later))
        self.assertEqual("INTERRUPTED", self.record["attempts"][0]["status"])
        with self.assertRaisesRegex(ValueError, "no longer owns"):
            record_progress(self.root, self.record, self.primary, later, "sources", None, None, None)
        record_progress(self.root, self.record, self.backup, later, "stopped", None, "lost shell", None,
                        self.failure_fixture(self.record, self.backup))
        self.assertEqual("RESTART", claim(self.record, self.retry, "recovery", later))
        self.assertEqual("EXHAUSTED", decide(self.record, later + timedelta(hours=4)))

    def test_repeated_check_does_not_stop_its_own_running_executor(self):
        claim(self.record, self.primary, "scheduled", self.now)
        self.assertEqual("ACTIVE", owner_status(self.record, self.now))
        self.assertEqual("CONTINUE", owner_status(self.record, self.now, self.primary))
        self.assertEqual("LOST_OWNERSHIP", owner_status(self.record, self.now, self.backup))
        later = self.now + timedelta(minutes=36)
        self.assertEqual("RESTART", owner_status(self.record, later))
        self.assertEqual("LOST_OWNERSHIP", owner_status(self.record, later, self.primary))
        self.assertEqual("RESTART", claim(self.record, self.backup, "recovery", later))
        self.assertEqual("CONTINUE", owner_status(self.record, later, self.backup))
        self.assertEqual("LOST_OWNERSHIP", owner_status(self.record, later, self.primary))

    def test_stopped_report_survives_delivery_without_marking_audit_complete(self):
        self.assertEqual("START", claim(self.record, self.primary, "scheduled", self.now))
        rid = self.record["run_id"]
        run = Path("research/audit-runs") / rid
        ended = datetime.fromisoformat(self.record["attempts"][0]["deadline"])
        # Reach the real cutoff with a continuously valid lease.
        for minutes in range(25, 180, 25):
            record_progress(self.root, self.record, self.primary,
                            self.now + timedelta(minutes=minutes), "validation", None, None, None)
        own_report = run / f"attempt-{self.primary}" / "report.md"
        wrong_attempt = run / f"attempt-{self.backup}" / "report.md"
        for path in (own_report, wrong_attempt):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(f"INCOMPLETE {rid}")
        with self.assertRaisesRegex(ValueError, "belong to this audit attempt"):
            record_progress(self.root, self.record, self.primary, ended,
                            "stopped", None, "time limit", str(wrong_attempt))
        self.assertEqual("RUNNING", self.record["attempts"][-1]["status"])
        self.assertNotIn("report", self.record["attempts"][-1])
        record_progress(self.root, self.record, self.primary, ended,
                        "stopped", None, "time limit", str(own_report))
        write(self.root / journal_path(self.day), self.record)
        attempt = read_journal(self.root, self.day)["attempts"][-1]
        self.assertEqual("STOPPED", attempt["status"])
        self.assertEqual("time limit", attempt["reason"])
        self.assertEqual(str(own_report), attempt["report"])
        self.assertEqual("RESTART", decide(self.record, ended))

    def test_cutoff_keeps_lease_for_publication_but_not_research(self):
        claim(self.record, self.primary, "scheduled", self.now)
        attempt = self.record["attempts"][0]
        cutoff = datetime.fromisoformat(attempt["deadline"])
        terminal = datetime.fromisoformat(attempt["finalization_deadline"])
        self.assertEqual(timedelta(minutes=30), terminal - cutoff)
        for minutes in range(25, 180, 25):
            record_progress(self.root, self.record, self.primary,
                            self.now + timedelta(minutes=minutes), "discovery", None, None, None)
        self.assertEqual("CONTINUE", owner_status(self.record, cutoff, self.primary))
        self.assertEqual("FINALIZATION_ONLY", work_phase(attempt, cutoff))
        self.assertEqual("ACTIVE", claim(self.record, self.backup, "recovery", cutoff))
        with self.assertRaisesRegex(ValueError, "finalization only"):
            record_progress(self.root, self.record, self.primary, cutoff, "discovery", None, None, None)
        record_progress(self.root, self.record, self.primary, cutoff, "validation", None, None, None)
        self.assertEqual(terminal, datetime.fromisoformat(attempt["lease_until"]))
        with self.assertRaisesRegex(ValueError, "no longer owns"):
            record_progress(self.root, self.record, self.primary, terminal, "stopped", None, "late", None)
        self.assertEqual("LOST_OWNERSHIP", owner_status(self.record, terminal, self.primary))
        self.assertEqual("RESTART", decide(self.record, terminal))
        self.assertEqual("RESTART", claim(self.record, self.backup, "recovery", terminal))
        self.assertEqual("CONTINUE", owner_status(self.record, terminal, self.backup))

    def test_stopped_executor_token_never_reclaims_but_independent_invocation_can(self):
        claim(self.record, self.primary, "scheduled", self.now)
        with self.assertRaisesRegex(ValueError, "early STOPPED requires"):
            record_progress(self.root, self.record, self.primary, self.now, "stopped", None, "preflight done", None)
        record_progress(self.root, self.record, self.primary, self.now, "stopped", None, "actual failure", None,
                        self.failure_fixture(self.record, self.primary))
        self.assertEqual("LOST_OWNERSHIP", owner_status(self.record, self.now, self.primary))
        self.assertEqual("RESTART", owner_status(self.record, self.now))
        with self.assertRaisesRegex(ValueError, "cannot be reused"):
            claim(self.record, self.primary, "recovery", self.now)
        self.assertEqual("RESTART", claim(self.record, self.backup, "recovery", self.now))

    def test_publication_readback_rejects_missing_report_and_wrong_parent(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args],
                                           stderr=subprocess.STDOUT, text=True).strip()
        remote = self.root.parent / (self.root.name + "-remote.git")
        self.addCleanup(shutil.rmtree, remote, True)
        git("init", "--initial-branch=main")
        git("config", "user.email", "fixture@example.invalid")
        git("config", "user.name", "Fixture")
        git("init", "--bare", str(remote))
        git("remote", "add", "origin", str(remote))
        git("commit", "--allow-empty", "-m", "parent")
        parent = git("rev-parse", "HEAD")
        claim(self.record, self.primary, "scheduled", self.now)
        rid = self.record["run_id"]
        path = Path("research/audit-runs") / rid
        attempt = self.record["attempts"][0]
        write(self.root / path / "execution-baseline.json", {
            "run_id": rid, "started_at": self.now.isoformat(),
            "execution_deadline": attempt["deadline"], "finalization_deadline": attempt["finalization_deadline"],
            "source_ids": [], "catalog_ids": [], "public_ids": [], "issues": []})
        write(self.root / path / "execution-review.json", {
            "run_id": rid, "source_reviews": [], "issue_updates": [],
            "leads": [], "discovery_queries": []})
        save(self.root / path, "segment-initial", "initialized", f"INCOMPLETE {rid}", now=self.now)
        segment = path / "segment-initial"
        record_progress(self.root, self.record, self.primary, self.now, "stopped",
                        str(segment / "checkpoint.json"), "fixture", str(segment / "report.md"),
                        self.failure_fixture(self.record, self.primary))
        write(self.root / journal_path(self.day), self.record)
        git("add", ".")
        git("commit", "-m", "atomic checkpoint and journal")
        commit = git("rev-parse", "HEAD")
        git("push", "origin", "main")
        result = verify_publication(self.root, self.record, self.primary, commit, parent)
        self.assertEqual("VERIFIED_REMOTE", result["status"])
        self.assertEqual(str(segment / "report.md"), result["report"])
        with self.assertRaisesRegex(ValueError, "sole parent"):
            verify_publication(self.root, self.record, self.primary, commit, commit)
        self.record["attempts"][0]["report"] = str(path / f"attempt-{self.primary}/missing.md")
        write(self.root / journal_path(self.day), self.record)
        git("add", ".")
        git("commit", "-m", "broken report pointer")
        broken = git("rev-parse", "HEAD")
        git("push", "origin", "main")
        with self.assertRaises((OSError, ValueError, subprocess.CalledProcessError)):
            verify_publication(self.root, self.record, self.primary, broken, commit)

    def test_abrupt_worker_exit_and_same_run_restore(self):
        self.assertEqual("START", claim(self.record, self.primary, "scheduled", self.now))
        rid = self.record["run_id"]
        rel_run = Path("research/audit-runs") / rid
        run = self.root / rel_run
        source = {"source_id": "first", "processing_complete": True,
                  "attempted_urls": [{"method": "curl", "completed_at": self.now.isoformat()}]}
        baseline = {"run_id": rid, "started_at": self.now.isoformat(),
                    "execution_deadline": self.record["attempts"][0]["deadline"],
                    "source_ids": ["first", "second"], "catalog_ids": [], "public_ids": [], "issues": []}
        review = {"run_id": rid, "source_reviews": [{"source_id": "first"}], "issue_updates": [],
                  "leads": [], "discovery_queries": [], "fixture_padding": "abcdefghij" * 4000}
        write(self.root / journal_path(self.day), self.record)
        write(run / "execution-baseline.json", baseline)
        write(run / "execution-review.json", review)
        write(run / "receipt-working.json", {"run_id": rid, "sources": [source]})
        # Only the verified remote segment and journal survive process death.
        scripts = str(Path(__file__).resolve().parent)
        child = '''
from datetime import datetime, timedelta
from pathlib import Path
import os
import sys

from audit_checkpoint import save
from audit_execution_gate import write
from audit_recovery import journal_path, read_journal, record_progress

root, path, owner, value = sys.argv[1:]
root = Path(root)
run = root / path
now = datetime.fromisoformat(value)
record = read_journal(root, now.date())
segment = "segment-before-crash"
save(run, segment, "sources", f"INCOMPLETE {run.name}",
     receipt="receipt-working.json", now=now)
record_progress(root, record, owner, now, "sources", f"{path}/{segment}/checkpoint.json", None, None)
write(root / journal_path(now.date()), record)
write(run / "unpublished.json", {"not_durable": True})
os._exit(79)
'''
        env = {"PYTHONPATH": scripts}
        captured = self.now + timedelta(minutes=5)
        result = subprocess.run([sys.executable, "-c", child, str(self.root), str(rel_run),
                                 self.primary, captured.isoformat()], env=env, check=False)
        self.assertEqual(79, result.returncode)
        fresh = self.root / "fresh"
        fresh.mkdir()
        journal = journal_path(self.day)
        (fresh / journal).parent.mkdir(parents=True)
        shutil.copyfile(self.root / journal, fresh / journal)
        segment = rel_run / "segment-before-crash"
        shutil.copytree(self.root / segment, fresh / segment)
        self.assertTrue((fresh / segment / "execution-review.json").is_file())
        record = read_journal(fresh, self.day)
        later = self.now + timedelta(minutes=41)
        before = copy.deepcopy(record)
        damaged = fresh / segment / "report.md"
        original = damaged.read_bytes()
        damaged.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            claim_ready(fresh, record, self.backup, "recovery", later)
        self.assertEqual(before, record)
        damaged.write_bytes(original)
        self.assertEqual("RESUME", claim_ready(fresh, record, self.backup, "recovery", later))
        self.assertEqual(rid, record["run_id"])
        restored = restore(fresh, record, self.backup, later)
        workspace = fresh / restored["workdir"]
        self.assertFalse((fresh / rel_run / "unpublished.json").exists())
        self.assertEqual(review, json.loads((workspace / "execution-review.json").read_text()))
        receipt = json.loads((workspace / "receipt-working.json").read_text())
        self.assertEqual([source], receipt["sources"])
        current = json.loads((workspace / "execution-baseline.json").read_text())
        self.assertEqual(current["original_execution_deadline"], baseline["execution_deadline"])
        self.assertEqual(current["execution_deadline"], record["attempts"][-1]["deadline"])
        self.assertEqual(1, restored["metrics"]["source_processing_claims"])
        with self.assertRaisesRegex(ValueError, "already exists"):
            restore(fresh, record, self.backup, later)

        evidence = str(segment / "report.md")
        review["source_reviews"] = [
            {"source_id": item, "reviewed_at": stamp.isoformat(), "finding": "Fixture reviewed",
             "remaining_available_steps": [], "completion_basis": "Fixture",
             "evidence_refs": [evidence]}
            for item, stamp in (("first", captured), ("second", later))
        ]
        write(workspace / "execution-review.json", review)
        receipt["sources"].append({"source_id": "second", "processing_complete": True})
        receipt["content_sufficient_total"] = 0
        for row in receipt["sources"]:
            row["content_sufficient"] = False
        write(workspace / "receipt-working.json", receipt)
        errors, preview, _ = validate(current, review, receipt, fresh, checkpoint_at=later)
        preview.update(run_id=rid, errors=errors, input_sha256=ledger_hashes(
            workspace / "execution-baseline.json", workspace / "execution-review.json",
            workspace / "receipt-working.json"))
        write(workspace / "execution-preview.json", preview)
        save(fresh / rel_run, "segment-after-recovery", "validation", f"INCOMPLETE {rid}",
             artifacts=["execution-preview.json"], receipt="receipt-working.json", now=later, workdir=workspace)
        record_progress(fresh, record, self.backup, later, "validation",
                        str(rel_run / "segment-after-recovery/checkpoint.json"), None, None)
        report = workspace / "report.md"
        report.write_text(f"Fixture final report for {rid}")
        validation = {"run_id": rid, "ended_at": later.isoformat()}
        write(workspace / "execution-validation.json",
              {**validation, "status": "PASS", "execution": "INCOMPLETE"})
        with self.assertRaisesRegex(ValueError, "execution gate"):
            record_progress(fresh, record, self.backup, later, "complete", None, None,
                            str(report.relative_to(fresh)))
        deadline_ledger = workspace / "deadline-review.json"
        write(deadline_ledger, {"rows": []})
        review.update(
            ended_at=later.isoformat(), discovered_urls=[],
            deadline_review_ref=str(deadline_ledger.relative_to(fresh)),
            discovery_queries=[
                {"region": region, "pass": phase, "country": "Fixture", "language": "en",
                 "query": "fixture", "evidence_refs": [evidence]}
                for region in sorted(REGIONS) for phase in sorted(PASSES)
            ],
            stop={"reason": "completed_available_work", "detail": "Fixture completed"},
        )
        errors, summary, _ = validate(current, review, receipt, fresh)
        self.assertEqual([], errors)
        self.assertEqual("PASS", summary["execution"])
        final_at = later + timedelta(seconds=1)
        write(workspace / "execution-review.json", review)
        write(workspace / "execution-validation.json", {**validation, **summary, "errors": [],
            "input_sha256": ledger_hashes(workspace / "execution-baseline.json",
                workspace / "execution-review.json", workspace / "receipt-working.json")})
        save(fresh / rel_run, "segment-final", "validation", f"INCOMPLETE {rid}",
             artifacts=["execution-validation.json"], receipt="receipt-working.json",
             now=final_at, workdir=workspace)
        final_path = rel_run / "segment-final"
        record_progress(fresh, record, self.backup, final_at, "complete",
                        str(final_path / "checkpoint.json"), None, str(final_path / "report.md"))
        self.assertEqual("COMPLETE", claim(record, self.retry, "recovery", later))
        self.assertEqual("COMPLETE", owner_status(record, final_at))
        self.assertEqual("LOST_OWNERSHIP", owner_status(record, final_at, self.backup))


if __name__ == "__main__":
    unittest.main()
