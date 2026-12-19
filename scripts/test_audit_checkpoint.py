#!/usr/bin/env python3
"""Regression checks for an incomplete checkpoint and its recovery."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from audit_checkpoint import continuation_plan, save, verify


class CheckpointTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.run = self.root / "manual-20261205T100000-0500"
        self.run.mkdir()
        self.now = datetime(2026, 12, 5, 15, tzinfo=timezone.utc)
        self.queue = self.root / "audit_execution_queue.json"
        self.queue.write_text("unchanged")
        self.baseline = {
            "run_id": self.run.name,
            "started_at": self.now.isoformat(),
            "execution_deadline": (self.now + timedelta(hours=3)).isoformat(),
            "source_ids": ["a", "b"],
            "catalog_ids": ["trial"],
            "public_ids": ["trial"],
            "issues": [],
        }
        self.review = {
            "run_id": self.run.name, "source_reviews": [], "issue_updates": [],
            "leads": [], "discovery_queries": [],
        }
        self.write("execution-baseline.json", self.baseline)
        self.write("execution-review.json", self.review)
        self.report = f"Режим аудита: INCOMPLETE. Запуск {self.run.name}."

    def write(self, name, value):
        (self.run / name).write_text(json.dumps(value))

    def test_start_and_recovered_checkpoint_leave_queue_unchanged(self):
        segment = self.run / "segment-start"
        result = save(self.run, segment.name, "initialized", self.report, now=self.now)
        self.assertIsNone(result["metrics"]["sources_with_actual_request"])
        self.assertEqual(result, verify(segment))
        self.write("execution-review.json", {})
        self.assertEqual(result, verify(segment))
        self.assertEqual("unchanged", self.queue.read_text())
        self.assertFalse(result["queue_updated"])

    def test_restriction_does_not_count_as_request_and_proof_is_immutable(self):
        self.write("receipt-working.json", {
            "run_id": self.run.name,
            "sources": [
                {"source_id": "a", "attempted_urls": [
                    {"completed_at": self.now.isoformat(), "method": "restriction_review_no_request"},
                ], "processing_complete": True},
                {"source_id": "b", "attempted_urls": [
                    {"completed_at": self.now.isoformat(), "method": "curl"},
                ]},
            ],
        })
        result = save(self.run, "segment-sources", "sources", self.report,
                      receipt="receipt-working.json", now=self.now)
        self.assertEqual(1, result["metrics"]["sources_with_actual_request"])
        self.assertEqual(1, result["metrics"]["source_processing_claims"])
        self.assertEqual(0, result["metrics"]["source_sufficiency_claims"])
        with self.assertRaisesRegex(ValueError, "already exists"):
            save(self.run, "segment-sources", "sources", self.report, now=self.now)
        (self.run / "segment-sources/report.md").write_text("altered")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            verify(self.run / "segment-sources")

    def test_continuation_prioritizes_unfinished_work_without_importing_reviews(self):
        self.run = self.root / "research/audit-runs" / self.run.name
        self.run.mkdir(parents=True)
        self.write("execution-baseline.json", self.baseline)
        self.review["source_reviews"] = [{"source_id": "a", "remaining_available_steps": []}]
        self.review["issue_updates"] = [{
            "issue_id": "open", "state": "OPEN_AVAILABLE", "next_action": "Read the protocol",
        }]
        self.write("execution-review.json", self.review)
        self.write("receipt-working.json", {
            "run_id": self.run.name,
            "sources": [{"source_id": "a", "processing_complete": True}],
        })
        self.write("continuation-plan.json", {
            "status": "HANDOFF_ONLY", "sources_without_decision": ["a", "b"],
        })
        segment = self.run / "segment-sources"
        save(self.run, segment.name, "sources", self.report,
             artifacts=["continuation-plan.json"], receipt="receipt-working.json", now=self.now)
        data = self.root / "data"
        data.mkdir()
        state = data / "audit_state.json"
        state.write_text(json.dumps({"last_incomplete_checkpoint": {
            "run_id": self.run.name,
            "manifest": str((segment / "checkpoint.json").relative_to(self.root)),
            "receipt": str((segment / "receipt-working.json").relative_to(self.root)),
        }}))
        plan = continuation_plan(self.root)
        self.assertEqual(plan["status"], "HANDOFF_ONLY")
        self.assertEqual(plan["sources_without_decision"], ["b"])
        self.assertEqual(plan["previously_unreviewed_sources_first"], ["b"])
        self.assertEqual(plan["source_reviews_to_finish"], [])
        self.assertEqual(plan["available_issue_steps"], [
            {"issue_id": "open", "next_action": "Read the protocol"},
        ])
        self.assertEqual(self.queue.read_text(), "unchanged")
        pointer = json.loads(state.read_text())
        handoff = "runtime-final-publication-handoff.json"
        pointer["last_incomplete_checkpoint"]["actual_final_summary"] = str(
            (self.run / handoff).relative_to(self.root)
        )
        state.write_text(json.dumps(pointer))
        late = {
            "run_id": self.run.name,
            "linked_remote_checkpoint": {"path": plan["checkpoint"]},
            "after_remote_checkpoint": [{"source_id": "b", "finding": "Earlier observation"}],
        }
        self.write(handoff, late)
        continued = continuation_plan(self.root)
        self.assertEqual(continued["sources_without_decision"], ["b"])
        self.assertEqual(continued["previously_unreviewed_sources_first"], [])
        self.assertEqual(continued["late_handoff"]["observations"], late["after_remote_checkpoint"])
        self.write(handoff, {**late, "linked_remote_checkpoint": {"path": "another/segment"}})
        with self.assertRaisesRegex(ValueError, "belongs to another checkpoint"):
            continuation_plan(self.root)
        self.write(handoff, late)
        (segment / "execution-review.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            continuation_plan(self.root)

    def test_continuation_keeps_verified_external_gaps_out_of_immediate_work(self):
        self.run = self.root / "research/audit-runs" / self.run.name
        self.run.mkdir(parents=True)
        self.write("execution-baseline.json", self.baseline)
        self.review["source_reviews"] = [{"source_id": sid} for sid in ("a", "b")]
        self.write("execution-review.json", self.review)
        self.write("receipt-working.json", {
            "run_id": self.run.name,
            "sources": [
                {"source_id": "a", "attempted_urls": [{"url": "https://example.org/a"}]},
                {"source_id": "b", "opened_this_run": False},
            ],
        })
        rows = [
            {
                "source_id": "a", "category": "source_unavailable",
                "processing_assessment": "external_blocker",
                "question": "Can owners enroll?", "reason": "No public intake",
                "next_action": "Check when the center publishes intake",
                "evidence": {"source_id": "a", "attempted_urls": ["https://example.org/a"]},
                "completion_decision": {
                    "remaining_fact": "Current intake",
                    "routes_exhausted_evidence": "Current attempted primary page",
                    "available_reconciliation_done_evidence": "Older clinical period reconciled",
                },
            },
            {
                "source_id": "b", "category": "roster_unestablished",
                "processing_assessment": "executor_unfinished",
                "question": "Which studies?", "reason": "Local interruption",
                "next_action": "Read the roster", "unperformed_steps": ["Read the roster"],
                "evidence": {"source_id": "b", "attempted_urls": []},
            },
        ]
        state = self.root / "data/audit_state.json"
        state.parent.mkdir()

        def plan(segment_name):
            self.write("gap-review-working.json", {"original_run_id": self.run.name, "rows": rows})
            save(self.run, segment_name, "sources", self.report, now=self.now,
                 artifacts=["gap-review-working.json"], receipt="receipt-working.json")
            segment = (self.run / segment_name).relative_to(self.root)
            state.write_text(json.dumps({"last_incomplete_checkpoint": {
                "run_id": self.run.name, "manifest": str(segment / "checkpoint.json"),
                "receipt": str(segment / "receipt-working.json"),
            }}))
            return continuation_plan(self.root)

        good = plan("segment-verified")
        self.assertEqual(good["source_reviews_to_finish"], [
            {"source_id": "b", "next_steps": ["Read the roster"]},
        ])
        self.assertEqual(good["previous_external_source_gaps"][0]["source_id"], "a")

        rows[0]["completion_decision"].pop("remaining_fact")
        invalid = plan("segment-invalid")
        self.assertEqual(invalid["previous_external_source_gaps"], [])
        self.assertEqual([row["source_id"] for row in invalid["source_reviews_to_finish"]], ["a", "b"])

    def test_interrupted_write_does_not_publish_a_partial_segment(self):
        with patch("audit_checkpoint.Path.rename", side_effect=OSError("lost runtime")):
            with self.assertRaises(OSError):
                save(self.run, "segment-interrupted", "clinical", self.report, now=self.now)
        self.assertFalse((self.run / "segment-interrupted").exists())
        self.assertFalse(list(self.run.glob(".audit-checkpoint-*")))

    def test_other_run_or_outside_run_artifact_rejected(self):
        with self.assertRaisesRegex(ValueError, "relative run artifact"):
            save(self.run, "segment-wrong", "sources", self.report,
                 artifacts=["../audit_execution_queue.json"], now=self.now)
        (self.run / "linked.json").symlink_to(self.queue)
        with self.assertRaisesRegex(ValueError, "not a link"):
            save(self.run, "segment-link", "sources", self.report,
                 artifacts=["linked.json"], now=self.now)
        self.write("execution-review.json", {**self.review, "run_id": "another-run"})
        with self.assertRaisesRegex(ValueError, "run ID mismatch"):
            save(self.run, "segment-id", "sources", self.report, now=self.now)


class SparseEvidenceTests(unittest.TestCase):
    def test_excluded_committed_file_read_without_expanding_archive(self):
        import subprocess
        from audit_workspace import artifact_bytes, artifact_exists
        with tempfile.TemporaryDirectory() as name:
            root = Path(name).resolve()
            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], check=True,
                                      capture_output=True)
            git("init")
            git("config", "user.email", "fixture@example.org")
            git("config", "user.name", "Fixture")
            p = root / "research/audit-runs/old/evidence.json"
            p.parent.mkdir(parents=True)
            p.write_bytes(b"committed evidence")
            (root / "scripts").mkdir()
            (root / "scripts/fixture").touch()
            git("add", ".")
            git("commit", "-m", "fixture")
            git("sparse-checkout", "set", "--cone", "scripts")
            self.assertFalse(p.exists())
            self.assertEqual(artifact_bytes(p), b"committed evidence")
            self.assertFalse(artifact_exists(p.parent / "missing.json"))
            self.assertFalse(p.exists())
            git("sparse-checkout", "add", "research/audit-runs/old")
            p.unlink()
            self.assertFalse(artifact_exists(p))  # local deletion is not sparse exclusion


if __name__ == "__main__":
    unittest.main()
