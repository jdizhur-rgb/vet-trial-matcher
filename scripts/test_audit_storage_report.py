"""Retention and export fail closed; no evidence deletion is performed."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

from audit_checkpoint import save
from audit_storage_report import inventory, export_archive


class ArchiveInventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.root.mkdir()
        self.now = datetime(2026, 12, 19, 15, tzinfo=timezone.utc)
        self.started = self.now - timedelta(days=18)
        self.run = self.root / "research/audit-runs/daily-20261201T100000-0500"
        self.run.mkdir(parents=True)
        self.git("init")
        self.git("config", "user.email", "fixture@example.org")
        self.git("config", "user.name", "Fixture")
        self.write(self.run / "execution-baseline.json", {
            "run_id": self.run.name, "started_at": self.started.isoformat(),
            "execution_deadline": (self.started + timedelta(hours=3)).isoformat(),
            "source_ids": [], "catalog_ids": [], "public_ids": [], "issues": [],
            "padding": "abcdefghij" * 4000})
        self.write(self.run / "execution-review.json", {
            "run_id": self.run.name, "source_reviews": [], "issue_updates": [],
            "leads": [], "discovery_queries": []})
        save(self.run, "segment-first", "initialized", f"INCOMPLETE {self.run.name}", now=self.started)
        self.write(self.run / "execution-validation.json", {"run_id": self.run.name,
            "status": "PASS", "execution": "PASS", "errors": [],
            "available_remaining": [], "missing_official_routes": {}})
        save(self.run, "segment-final", "validation", f"INCOMPLETE {self.run.name}",
             now=self.started + timedelta(hours=1), artifacts=["execution-validation.json"])
        checkpoint = str((self.run / "segment-final/checkpoint.json").relative_to(self.root))
        self.control = self.root / "research/audit-control/2026-12-01.json"
        self.record = {"run_id": self.run.name, "checkpoint": checkpoint,
                       "attempts": [{"status": "COMPLETE",
                                     "updated_at": (self.started + timedelta(hours=1)).isoformat(),
                                     "report": checkpoint.replace("checkpoint.json", "report.md")}]}
        self.write(self.control, self.record)
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-m", "fixture")

    def test_export_and_readback_does_not_delete_originals(self):
        report = inventory(self.root, verify_all=True, now=self.now)
        self.assertEqual(report["integrity_scan"]["verified"], 2)
        self.assertEqual([r["run_id"] for r in report["archive_review_candidates"]], [self.run.name])
        output = self.root.parent / "archive.tar.gz"
        result = export_archive(self.root, self.run.name, output, now=self.now)
        self.assertEqual(result["local_readback"], "PASS")
        self.assertFalse(result["main_files_removed"])
        with tarfile.open(output, "r:gz") as zf:
            self.assertIn(str(self.control.relative_to(self.root)), zf.getnames())
            self.assertIn(str((self.run / "segment-first/execution-baseline.json").relative_to(self.root)),
                          zf.getnames())
        self.assertEqual(self.git("status", "--porcelain").stdout, b"")
        self.assertTrue((self.run / "segment-first/execution-baseline.json").exists())

    def test_active_recent_referenced_and_corrupt_runs_are_not_candidates(self):
        self.assertFalse(inventory(self.root, now=self.started + timedelta(days=2))["archive_review_candidates"])
        self.record["attempts"][-1]["status"] = "RUNNING"
        self.write(self.control, self.record)
        self.commit()
        self.assertFalse(inventory(self.root, now=self.now)["archive_review_candidates"])
        self.record["attempts"][-1]["status"] = "COMPLETE"
        self.write(self.control, self.record)
        pointer = self.root / "data/fixture.json"
        self.write(pointer, {"source": str(self.run.relative_to(self.root)) + "/segment-first/report.md"})
        self.commit()
        self.assertFalse(inventory(self.root, now=self.now)["archive_review_candidates"])
        pointer.unlink()
        (self.run / "segment-first/execution-baseline.json").write_bytes(b"wrong")
        self.commit()
        report = inventory(self.root, verify_all=True, now=self.now)
        self.assertEqual(report["integrity_scan"]["invalid"], 1)
        self.assertFalse(report["archive_review_candidates"])
        with self.assertRaisesRegex(ValueError, "not eligible"):
            export_archive(self.root, self.run.name, self.root.parent / "bad.tar.gz", now=self.now)


if __name__ == "__main__":
    unittest.main()
