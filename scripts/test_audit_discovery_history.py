#!/usr/bin/env python3
"""Regression tests for the December repeat-discovery queue incident."""
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from audit_discovery_history import (REUSED, archive_candidate, freeze_history,
                                     load_history, validate_reuse, sha, protected_routes,
                                     manual_triage_hints, prepare_manual_reuse)


class HistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.now = datetime(2026, 12, 30, 8, tzinfo=timezone.utc)
        self.run = "daily-20261230T030000-0500-test"
        self.url = "https://example.org/news/2022/old-paper"
        self.ref = "research/audit-runs/daily-20261228-test/evidence-old.json"
        self.current_ref = f"research/audit-runs/{self.run}/queries.json"
        self.write(self.ref, {"text": "Published retrospective study, not a recruitment announcement"})
        self.write(self.current_ref, {"hits": [{"url": self.url, "title": "Retrospective study"}]})
        self.old = {"url": self.url, "title": "Retrospective study",
                    "disposition": "NOT_TREATMENT", "reason": "Read dated article about past results",
                    "evidence_refs": [self.ref], "unperformed_steps": []}
        self.prior_ref = self.checkpoint("2026-12-28", [self.old])
        self.baseline = {"run_id": self.run, "catalog_ids": ["trial"], "public_ids": ["trial"],
                         "source_routes_at_start": {"source": ["https://example.org/open-trials"]},
                         "discovery_history": freeze_history(self.root, self.now, self.run)}
        self.review = {"discovery_queries": [{"evidence_refs": [self.current_ref]}]}
        self.lead = {"url": self.url, "title": self.old["title"], "disposition": REUSED,
                     "reason": "Same dated retrospective paper, no new clinical signal",
                     "evidence_refs": [self.current_ref], "unperformed_steps": [],
                     "historical_reuse": {"prior_review_ref": self.prior_ref,
                         "prior_disposition": "NOT_TREATMENT",
                         "prior_captured_at": "2026-12-28T12:00:00+00:00",
                         "document_kind": "published_paper", "document_identity": "the 2022 report",
                         "comparison": "Same title, exact document URL, unchanged retrospective result",
                         "scope": "historical_document_only", "new_primary_signal": False,
                         "current_visit": False}}

    def write(self, ref, obj):
        p = self.root / ref
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj))

    def checkpoint(self, day, rows):
        rid = f"daily-{day.replace('-', '')}-test"
        dirname = f"research/audit-runs/{rid}/segment-01"
        ref = dirname + "/execution-review.json"
        self.write(ref, {"run_id": rid, "leads": rows})
        self.write(dirname + "/checkpoint.json", {
            "run_id": rid, "segment": "segment-01", "status": "INCOMPLETE",
            "accounting": "CHECKPOINT_ONLY", "queue_updated": False,
            "captured_at": day + "T12:00:00+00:00",
            "files": {"execution-review.json": sha((self.root / ref).read_bytes())}})
        self.write(f"research/audit-control/{day}.json",
                   {"run_id": rid, "checkpoint": dirname + "/checkpoint.json"})
        return ref

    def refresh(self):
        self.baseline["discovery_history"] = freeze_history(self.root, self.now, self.run)

    def check(self):
        history = load_history(self.root, self.baseline["discovery_history"])
        return validate_reuse(self.lead, history, self.baseline, self.review, self.root,
                              protected_routes(self.root, self.baseline))

    def test_reuses_exact_archival_document_without_refreshing_dates(self):
        self.assertIsNone(self.check())
        self.lead["historical_reuse"]["prior_captured_at"] = self.now.isoformat()
        self.assertIn("date", self.check())

    def test_new_title_or_current_signal_forces_review(self):
        self.lead["title"] = "Reopened study, new cohort"
        self.assertIn("title", self.check())
        self.lead["title"] = self.old["title"]
        self.lead["historical_reuse"]["new_primary_signal"] = True
        self.assertIn("new signal", self.check())

    def test_master_and_current_public_route_never_reused(self):
        self.baseline["source_routes_at_start"]["source"].append(self.url)
        self.assertIn("route", self.check())
        self.baseline["source_routes_at_start"]["source"].remove(self.url)
        self.write("data/trials_base.json", [{"id": "trial", "url": self.url}])
        self.assertIn("route", self.check())

    def test_different_query_or_fragment_not_same_document(self):
        for suffix in ("?cohort=2", "#page=2"):
            self.lead["url"] = self.url + suffix
            self.assertIn("exact URL", self.check())

    def test_new_search_result_must_really_include_exact_url(self):
        self.write(self.current_ref, {"hits": [{"url": self.url + "?cohort=2"}]})
        self.assertIn("exact repeated URL", self.check())

    def test_old_search_result_cannot_be_used_as_current_hit(self):
        self.lead["evidence_refs"] = [self.ref]
        self.review["discovery_queries"][0]["evidence_refs"] = [self.ref]
        self.assertIn("current search", self.check())

    def test_replay_never_counts_as_current_visit_or_hides_pending_steps(self):
        self.lead["historical_reuse"]["current_visit"] = True
        self.assertIn("visit", self.check())
        self.lead["historical_reuse"]["current_visit"] = False
        self.lead["unperformed_steps"] = ["read new cohort"]
        self.assertIn("unperformed", self.check())

    def test_prior_source_index_or_unresolved_never_excluded(self):
        self.checkpoint("2026-12-29", [{**self.old, "disposition": "SOURCE_INDEX_REVIEWED"}])
        self.refresh()
        self.assertIn("no settled", self.check())

    def test_generic_requeue_requires_explicit_comparison(self):
        ref = self.checkpoint("2026-12-29", [{**self.old, "disposition": "PENDING_EVIDENCE",
                                             "unperformed_steps": ["Check old lead"]}])
        self.refresh()
        self.assertIn("later pending", self.check())
        self.lead["historical_reuse"].update(intervening_review_refs=[ref],
            intervening_comparison="Later pending was a repeated URL; no new document or cohort")
        self.assertIsNone(self.check())

    def test_new_material_signal_not_overridden_by_old_negative(self):
        self.checkpoint("2026-12-29", [{**self.old, "disposition": "PENDING_EVIDENCE",
                                             "new_primary_signal": True}])
        self.refresh()
        self.assertIn("no settled", self.check())

    def test_invalid_digest_visible_and_cannot_authorize_replay(self):
        self.write(self.prior_ref, {"run_id": "tampered", "leads": [self.old]})
        self.refresh()
        self.assertEqual(len(self.baseline["discovery_history"]["unavailable"]), 1)
        self.assertIn("no earlier", self.check())

    def test_replay_does_not_create_fresh_terminal_history(self):
        self.checkpoint("2026-12-29", [self.lead])
        self.refresh()
        self.assertIsNone(self.check())
        history = load_history(self.root, self.baseline["discovery_history"])
        self.assertEqual(len(history[self.url]), 1)

    def test_missing_prior_evidence_rejected(self):
        (self.root / self.ref).unlink()
        self.assertIn("unavailable", self.check())

    def manual_fixture(self):
        pending = {**self.old, "disposition": "PENDING_EVIDENCE",
                   "reason": "Repeated exact search result, no new evaluation",
                   "unperformed_steps": ["compare document"]}
        source = self.checkpoint("2026-12-29", [pending])
        digest = sha((self.root / source).read_bytes())
        rid = "manual-archive-triage-20261229"
        ref = f"research/audit-runs/{rid}/archive-review.json"
        when = "2026-12-29T23:00:00+00:00"
        row = {"url": self.url, "title": self.old["title"],
               "triage": "ARCHIVE_PRECHECKED",
               "historical_reuse": self.lead["historical_reuse"],
               "source_review_ref": source, "source_review_sha256": digest,
               "source_row_reason": pending["reason"]}
        self.write(ref, {"version": 1, "run_id": rid, "captured_at": when,
                         "scope": "historical_document_only", "source_review_ref": source,
                         "source_checkpoint": str(Path(source).parent / "checkpoint.json"),
                         "source_review_sha256": digest, "rows": [row]})
        self.write("data/audit_discovery_manual_history.json", {"version": 1, "reviews": [
            {"review_ref": ref, "run_id": rid, "captured_at": when,
             "sha256": sha((self.root / ref).read_bytes())}]})
        self.refresh()
        return ref

    def prepared(self):
        frozen = self.baseline["discovery_history"]
        hints = manual_triage_hints(self.root, frozen)
        history = load_history(self.root, frozen)
        lead = {**self.lead, "disposition": "PENDING_EVIDENCE"}
        return prepare_manual_reuse(lead, hints[self.url], history, self.baseline,
                                    self.review, self.root, protected_routes(self.root, self.baseline))

    def test_manual_comparison_prepares_but_does_not_refresh_original_history(self):
        self.manual_fixture()
        prepared = self.prepared()
        self.assertEqual(prepared["disposition"], REUSED)
        self.assertEqual(prepared["historical_reuse"]["prior_captured_at"],
                         "2026-12-28T12:00:00+00:00")
        self.assertFalse(prepared["historical_reuse"]["current_visit"])
        self.assertEqual(len(load_history(self.root, self.baseline["discovery_history"])[self.url]), 2)

    def test_manual_precheck_cannot_bypass_new_title_or_signal_or_required_route(self):
        self.manual_fixture()
        self.lead["title"] = "New recruitment"
        self.assertIsNone(self.prepared())
        self.lead["title"] = self.old["title"]
        self.lead["new_primary_signal"] = True
        self.assertIsNone(self.prepared())
        self.lead["new_primary_signal"] = False
        self.baseline["source_routes_at_start"]["source"].append(self.url)
        self.assertIsNone(self.prepared())

    def test_manual_precheck_requires_a_real_current_search_hit(self):
        self.manual_fixture()
        self.write(self.current_ref, {"hits": []})
        self.assertIsNone(self.prepared())

    def test_manual_precheck_cannot_override_updated_checkpoint(self):
        self.manual_fixture()
        self.checkpoint("2026-12-29", [{**self.old, "disposition": "PENDING_EVIDENCE",
                                         "reason": "Different pending decision",
                                         "unperformed_steps": ["review"]}])
        self.refresh()
        self.assertFalse(self.baseline["discovery_history"]["manual_reviews"])
        self.assertTrue(self.baseline["discovery_history"]["unavailable"])

    def test_corrupted_manual_index_is_visible_and_not_frozen(self):
        ref = self.manual_fixture()
        self.write(ref, {"tampered": True})
        self.refresh()
        self.assertFalse(self.baseline["discovery_history"]["manual_reviews"])
        self.assertTrue(self.baseline["discovery_history"]["unavailable"])


class SharedRouteIntakeTest(unittest.TestCase):
    def test_exact_source_matches_not_hostname_or_other_cohort(self):
        from audit_discovery_history import exact_source_matches
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            u = "https://example.org/trials"
            baseline = {"source_routes_at_start": {"a": [u], "b": [u]}}
            self.assertEqual([{"url": u, "source_ids": ["a", "b"]}],
                exact_source_matches(baseline, {u, u + "?cohort=2"}, root))


if __name__ == "__main__":
    unittest.main()
