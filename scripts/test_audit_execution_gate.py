#!/usr/bin/env python3
"""Regressions for the November 1 status/queue/discovery completion failure."""
import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

from audit_execution_gate import current_source_sufficient, discovery_work_priority, initialize, validate, REGIONS, PASSES, seed_queue, write


class ExecutionTests(unittest.TestCase):
    def test_discovery_order_does_not_settle_inherited_or_promoted_leads(self):
        pending = {"disposition": "PENDING_EVIDENCE", "unperformed_steps": ["review"]}
        inherited = {"reason": "Inherited unresolved candidate; actual old evidence"}
        leads = [
            {**pending, **inherited, "url": "old"},
            {**pending, **inherited, "url": "changed", "history_recheck_reason": "new recruiting signal"},
            {**pending, "url": "new"},
            {"disposition": "BLOCKED", "url": "blocked"},
            {"disposition": "NOT_TREATMENT", "url": "settled"},
        ]
        original = copy.deepcopy(leads)
        priority = discovery_work_priority(leads)
        self.assertEqual(["changed", "new"], [x["url"] for x in priority["current_or_uncategorized"]])
        self.assertEqual(["old"], [x["url"] for x in priority["inherited_unreviewed"]])
        self.assertTrue(priority["ordering_only"])
        self.assertEqual(original, leads)

    def test_shared_route_plan_keeps_pending_decision_and_requires_actual_attempt(self):
        from audit_execution_gate import shared_discovery_work
        u = "https://example.org/trials"
        lead = {"url": u, "disposition": "PENDING_EVIDENCE", "unperformed_steps": ["inspect protocol"]}
        routes = {"s": [u], "t": [u]}
        self.source["attempted_urls"][0]["url"] = u
        self.source["attempted_urls"].append({"url": u, "method": "search", "evidence_file": "evidence.json"})
        before = copy.deepcopy(lead)
        plan = shared_discovery_work([lead], routes, {"s": self.source}, self.root, self.start, self.end)
        self.assertEqual(1, plan["shared_exact_route_count"])
        row = plan["shared_exact_routes"][0]
        self.assertEqual(["s", "t"], row["source_ids"])
        self.assertEqual(1, len(row["saved_current_attempts"]))
        self.assertEqual(before, lead)
        self.assertEqual(0, shared_discovery_work(
            [{**lead, "url": u + "?cohort=2"}], routes, {"s": self.source},
            self.root, self.start, self.end)["shared_exact_route_count"])

    def test_finalization_does_not_extend_clinical_evidence_window(self):
        cutoff = self.end
        self.baseline["execution_deadline"] = cutoff.isoformat()
        self.baseline["finalization_deadline"] = (cutoff + timedelta(minutes=30)).isoformat()
        self.review["ended_at"] = (cutoff + timedelta(minutes=5)).isoformat()
        self.review["stop"] = {"reason": "time_limit", "detail": "actual limit", "deadline": cutoff.isoformat()}
        errors, summary, _ = self.check()
        self.assertEqual([], errors)
        self.assertEqual("INCOMPLETE", summary["execution"])
        self.source["attempted_urls"][0]["completed_at"] = self.review["ended_at"]
        errors, _, _ = self.check()
        self.assertTrue(any("outside execution window" in x for x in errors), errors)

    def test_interrupted_queue_replace_leaves_old_bytes(self):
        queue = self.root / "queue.json"
        original = b'{"last_run_id":"previous"}\n'
        queue.write_bytes(original)
        with patch("audit_execution_gate.os.replace", side_effect=OSError("executor interruption")):
            with self.assertRaisesRegex(OSError, "executor interruption"):
                write(queue, {"last_run_id": "new"})
        self.assertEqual(queue.read_bytes(), original)
        self.assertEqual(list(self.root.glob(".queue.json.*.tmp")), [])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "evidence.json").write_text('{"text":"Actual saved primary protocol"}')
        (self.root / "deadline.json").write_text(json.dumps({"rows": [{"record_id": "trial"}]}))
        self.start = datetime(2026, 11, 2, 3, tzinfo=timezone.utc)
        self.end = datetime(2026, 11, 2, 4, tzinfo=timezone.utc)
        self.source = {"source_id": "s", "content_sufficient": True, "processing_complete": True,
                       "attempted_urls": [{"method": "shell_curl", "completed_at": self.end.isoformat(),
                                           "http_status": 200, "sha256": "a" * 64,
                                           "evidence_file": "evidence.json"}]}
        self.decision = {"source_id": "s", "reviewed_at": self.end.isoformat(),
                         "current_official_content": True, "roster_complete": True,
                         "protocols": ["trial"], "finding": "Named protocol is open",
                         "catalog_comparison": [{"canonical_id": "trial", "decision": "unchanged"}],
                         "roster_evidence_refs": ["evidence.json"], "evidence_refs": ["evidence.json"],
                         "remaining_available_steps": [], "completion_basis": "Current named roster reconciled"}
        self.baseline = {"run_id": "run", "started_at": self.start.isoformat(),
                         "execution_deadline": "2026-11-02T06:00:00+00:00",
                         "source_ids": ["s"], "catalog_ids": ["trial"], "issues": []}
        self.review = {"run_id": "run", "ended_at": self.end.isoformat(),
                       "source_reviews": [self.decision], "issue_updates": [], "leads": [],
                       "discovered_urls": [], "deadline_review_ref": "deadline.json",
                       "discovery_queries": [{"region": r, "pass": p, "country": "named country",
                           "language": "en", "query": "specific recruitment query", "evidence_refs": ["evidence.json"]}
                           for r in REGIONS for p in PASSES],
                       "stop": {"reason": "completed_available_work", "detail": "No permitted tasks remain"}}
        self.receipt = {"run_id": "run", "sources": [self.source], "content_sufficient_total": 1}

    def check(self):
        return validate(self.baseline, self.review, self.receipt, self.root)

    def test_frozen_discovery_history_replay_accepted_but_unexplained_repeat_rejected(self):
        from audit_discovery_history import freeze_history, sha, REUSED
        url = "https://example.org/news/2021/archive"
        rid = "daily-20261101-test"
        segment = f"research/audit-runs/{rid}/segment-01"
        prior_ref = segment + "/execution-review.json"
        evidence = f"research/audit-runs/{rid}/paper.json"
        current_ref = "research/audit-runs/run/search.json"
        write(self.root / evidence, {"historical": "paper published in 2021"})
        prior = {"url": url, "disposition": "NOT_TREATMENT",
                 "reason": "Retrospective paper", "unperformed_steps": [],
                 "evidence_refs": [evidence]}
        write(self.root / prior_ref, {"run_id": rid, "leads": [prior]})
        write(self.root / (segment + "/checkpoint.json"), {
            "run_id": rid, "segment": "segment-01", "status": "INCOMPLETE",
            "accounting": "CHECKPOINT_ONLY", "queue_updated": False,
            "captured_at": "2026-11-01T12:00:00+00:00",
            "files": {"execution-review.json": sha((self.root / prior_ref).read_bytes())}})
        write(self.root / "research/audit-control/2026-11-01.json",
              {"run_id": rid, "checkpoint": segment + "/checkpoint.json"})
        write(self.root / current_ref, {"hit": {"url": url}})
        self.baseline["discovery_history"] = freeze_history(self.root, self.start, "run")
        self.review["discovery_queries"][0]["evidence_refs"].append(current_ref)
        lead = {"url": url, "disposition": REUSED, "reason": "Same old paper",
                "unperformed_steps": [], "evidence_refs": [current_ref],
                "historical_reuse": {"prior_review_ref": prior_ref,
                    "prior_disposition": "NOT_TREATMENT",
                    "prior_captured_at": "2026-11-01T12:00:00+00:00",
                    "document_kind": "published_paper", "document_identity": "2021 paper",
                    "comparison": "exact archival paper URL/title; no new enrollment evidence",
                    "scope": "historical_document_only", "current_visit": False,
                    "new_primary_signal": False}}
        self.review["discovered_urls"] = [url]
        self.review["leads"] = [lead]
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["historical_discovery_reused"], 1)
        self.assertEqual(summary["execution"], "PASS")
        lead["disposition"] = "NOT_TREATMENT"
        self.assertTrue(any("explain current recheck" in e for e in self.check()[0]))
        lead["history_recheck_reason"] = "Different new document detail in indexed result"
        self.assertEqual(self.check()[0], [])
        # Pre-change frozen runs must not be retroactively challenged.
        del self.baseline["discovery_history"]
        del lead["history_recheck_reason"]
        self.assertEqual(self.check()[0], [])

    def test_complete_current_accounting_passes(self):
        self.assertEqual(self.check()[0], [])

    def test_required_fallback_cannot_be_hidden_by_complete_processing(self):
        self.baseline["source_routes_at_start"] = {"s": [
            "https://example.org/trials", "https://example.org/trials?cohort=2"]}
        self.source.update(content_sufficient=False, opened_this_run=True)
        self.receipt["content_sufficient_total"] = 0
        self.source["attempted_urls"][0]["url"] = "https://example.org/trials"
        self.decision["roster_complete"] = False
        errors, summary, _ = self.check()
        self.assertTrue(any("unaccounted official routes" in e for e in errors))
        self.assertEqual(summary["missing_official_routes"], {
            "s": ["https://example.org/trials?cohort=2"]})
        self.assertEqual(summary["execution"], "INCOMPLETE")

    def test_exact_saved_hold_is_not_an_attempt_but_accounts_for_route(self):
        url = "https://example.org/trials?cohort=2"
        self.baseline["source_routes_at_start"] = {"s": [url]}
        self.source.update(content_sufficient=False, opened_this_run=False,
                           attempted_urls=[], processing_complete=True)
        self.receipt["content_sufficient_total"] = 0
        self.decision["roster_complete"] = False
        (self.root / "data").mkdir()
        hold = {"url": url, "do_not_retry": True, "origin": "evidence.json",
                "observed_at": self.start.isoformat()}
        write(self.root / "data/source_access_restrictions.json", {"routes": [hold]})
        self.source["withheld_routes"] = [{**hold, "restriction_url": url}]
        self.review["gap_review_ref"] = "gap.json"
        gap = {"source_id": "s", "category": "source_unavailable",
               "processing_assessment": "external_blocker",
               "question": "Roster", "reason": "Exact prior denial", "next_action": "Recheck on allowed route",
               "evidence": {"source_id": "s", "attempted_urls": [], "withheld_urls": [url]},
               "completion_decision": {"remaining_fact": "Roster unknown",
                   "routes_exhausted_evidence": "Exact only route held",
                   "available_reconciliation_done_evidence": "No other permitted official route is configured"},
               "unperformed_steps": []}
        write(self.root / "gap.json", {"original_run_id": "run", "rows": [gap]})
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["execution"], "PASS")
        self.assertEqual(summary["source_sufficient"], 0)
        self.source["withheld_routes"][0]["origin"] = "missing-evidence.json"
        self.assertTrue(any("unaccounted official routes" in e for e in self.check()[0]))

    def test_search_only_and_late_attempt_are_not_current_requests(self):
        self.source.update(content_sufficient=False, processing_complete=False)
        self.decision["roster_complete"] = False
        self.receipt["content_sufficient_total"] = 0
        self.source["attempted_urls"][0]["method"] = "web_search_exact_public_followup"
        self.assertTrue(any("non-request" in e for e in self.check()[0]))
        self.source["attempted_urls"][0].update(method="direct_public_web_open",
            completed_at=(self.end + timedelta(minutes=1)).isoformat())
        self.assertTrue(any("outside execution window" in e for e in self.check()[0]))

    def test_runtime_failure_cannot_mark_execution_complete(self):
        self.review["stop"] = {
            "reason": "runtime_failure", "detail": "Connection lost",
            "evidence_refs": ["evidence.json"],
        }
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["status"], "PASS")
        self.assertEqual(summary["execution"], "INCOMPLETE")

    def test_unfinished_source_prevents_completed_available_work(self):
        self.source["processing_complete"] = False
        errors, summary, _ = self.check()
        self.assertIn("cannot finish available work while permitted tasks remain", errors)
        self.assertEqual(summary["unfinished_sources"], ["s"])
        self.assertEqual(summary["execution"], "INCOMPLETE")

    def test_unfinished_deadline_prevents_completion_despite_a_full_ledger(self):
        write(self.root / "deadline.json", {"rows": [{
            "record_id": "trial",
            "study": {"evidence_status": "no_canonical_date_current_check_incomplete"},
            "unperformed_steps": ["Review exact study screening cutoff"],
        }]})
        errors, summary, _ = self.check()
        self.assertIn("cannot finish available work while permitted tasks remain", errors)
        self.assertEqual(summary["available_remaining"], [])
        self.assertEqual(summary["unfinished_sources"], [])
        self.assertEqual(summary["deadline_available_remaining"], [{
            "record_id": "trial", "next_steps": ["Review exact study screening cutoff"],
        }])
        errors, preview, handoff = validate(
            self.baseline, self.review, self.receipt, self.root, checkpoint_at=self.end
        )
        self.assertEqual(errors, [])
        self.assertEqual(preview["deadline_available_remaining"], summary["deadline_available_remaining"])
        self.assertEqual(handoff, [])

    def test_deadline_blocker_does_not_become_an_automatic_executable_step(self):
        write(self.root / "deadline.json", {"rows": [{
            "record_id": "trial",
            "study": {"evidence_status": "exact_published_date_not_revalidated"},
            "processing_assessment": "external_blocker",
            "unperformed_steps": ["Recheck when the exact restriction is lifted"],
            "evidence_refs": ["evidence.json"],
        }]})
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["deadline_available_remaining"], [])

    def test_unfinished_checkpoint_has_pending_items_and_returns_no_queue(self):
        issue = self.issue("OPEN_AVAILABLE")
        self.review.update(ended_at=None, source_reviews=[], issue_updates=[],
                           deadline_review_ref=None, discovery_queries=[], stop={})
        self.source.update(content_sufficient=False, processing_complete=False)
        self.receipt["content_sufficient_total"] = 0
        errors, summary, handoff = validate(self.baseline, self.review, self.receipt, self.root,
                                            checkpoint_at=self.end)
        self.assertEqual(errors, [])
        self.assertEqual(summary["status"], "CHECKPOINT_INCOMPLETE")
        self.assertFalse(summary["finalized"])
        self.assertFalse(summary["queue_updated"])
        self.assertEqual(summary["pending"]["source_decisions"], ["s"])
        self.assertEqual(summary["pending"]["inherited_issue_decisions"], [issue["issue_id"]])
        self.assertEqual(len(summary["pending"]["discovery_region_passes"]), 24)
        self.assertEqual(handoff, [])
        self.assertTrue(self.check()[0])

    def test_interim_source_count_and_completed_flag_still_require_evidence(self):
        self.review.update(ended_at=None, source_reviews=[], stop={})
        errors, summary, handoff = validate(self.baseline, self.review, self.receipt, self.root,
                                            checkpoint_at=self.end)
        self.assertTrue(any("content_sufficient differs" in error for error in errors))
        self.assertTrue(any("processing completion unsupported" in error for error in errors))
        self.assertEqual(summary["status"], "FAIL")
        self.assertEqual(handoff, [])

    def test_interim_cannot_hide_receipt_source_file_omission(self):
        self.review.update(ended_at=None, source_reviews=[], stop={})
        self.receipt.update(sources=[], content_sufficient_total=0)
        errors, _, _ = validate(self.baseline, self.review, self.receipt, self.root,
                                 checkpoint_at=self.end)
        self.assertTrue(any("every frozen source" in error for error in errors))

    def test_checkpoint_timestamp_does_not_replace_original_source_date(self):
        dates = {"last_checked": "2026-11-01", "last_checked_at": "2026-11-01T04:00:00+00:00"}
        self.baseline["source_dates_at_start"] = {"s": dates}
        self.source.update(previous_last_checked=dates["last_checked"], previous_last_checked_at=dates["last_checked_at"])
        self.assertEqual(self.check()[0], [])
        self.source["previous_last_checked_at"] = self.start.isoformat()
        self.assertTrue(any("previous_last_checked_at differs" in e for e in self.check()[0]))
        self.source.pop("previous_last_checked")
        self.assertTrue(any("previous_last_checked differs" in e for e in self.check()[0]))

    def add_current_source(self):
        data = self.root / "data"
        data.mkdir(exist_ok=True)
        (data / "source_inventory.json").write_text(json.dumps({"sources": [{"id": "s"}, {"id": "new"}]}))
        self.review["added_source_ids"] = ["new"]
        self.receipt["sources"].append({**copy.deepcopy(self.source), "source_id": "new"})
        self.review["source_reviews"].append({**copy.deepcopy(self.decision), "source_id": "new"})
        self.receipt["content_sufficient_total"] = 2

    def test_declared_current_source_addition_preserves_frozen_sources(self):
        self.add_current_source()
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["source_total"], 2)
        self.assertEqual(summary["baseline_source_total"], 1)
        self.assertEqual(summary["sources_added"], 1)
        self.receipt["sources"] = self.receipt["sources"][1:]
        self.assertTrue(any("every frozen source" in e for e in self.check()[0]))

    def test_undeclared_or_nonexistent_source_addition_is_rejected(self):
        self.add_current_source()
        self.review["added_source_ids"] = []
        self.assertTrue(any("every frozen source" in e for e in self.check()[0]))
        self.review["added_source_ids"] = ["new"]
        (self.root / "data/source_inventory.json").write_text(json.dumps({"sources": [{"id": "s"}]}))
        self.assertTrue(any("actual current inventory" in e for e in self.check()[0]))

    def test_previous_partial_does_not_prevent_promotion(self):
        self.source.update(previous_content_sufficient=False, previous_result="partial")
        self.assertTrue(current_source_sufficient(self.source, self.decision, self.root, self.start, self.end))

    def test_previous_complete_does_not_establish_current_roster(self):
        self.source.update(previous_content_sufficient=True, current_content_comparison=[{"whole_text_equal": True}])
        del self.decision["roster_evidence_refs"]
        self.assertTrue(any("content_sufficient differs" in e for e in self.check()[0]))

    def test_unchanged_page_cannot_mask_unreviewed_changed_page(self):
        self.source["current_content_comparison"] = [
            {"whole_text_equal": True, "current_evidence": "unchanged.json"},
            {"whole_text_equal": False, "current_evidence": "evidence.json"}]
        self.assertTrue(self.check()[0])
        self.decision["change_reviews"] = [{"current_evidence": "evidence.json",
            "finding": "Only page navigation changed", "catalog_impact": "No protocol facts changed"}]
        self.assertEqual(self.check()[0], [])

    def test_two_changed_documents_in_same_capture_need_two_reviews(self):
        documents = ["https://example.org/roster", "https://example.org/trial"]
        self.source["current_content_comparison"] = [
            {"whole_text_equal": False, "document": url, "current_evidence": "evidence.json"}
            for url in documents
        ]
        self.decision["change_reviews"] = [{"document": documents[0], "current_evidence": "evidence.json",
            "finding": "The roster was revised", "catalog_impact": "Current listed study identified"}]
        self.assertIn("s: content_sufficient differs from current evidence", self.check()[0])
        self.decision["change_reviews"].append({"document": documents[1], "current_evidence": "evidence.json",
            "finding": "The trial updated its intake hours", "catalog_impact": "Contacts rechecked"})
        self.assertEqual(self.check()[0], [])

    def test_old_evidence_timestamp_and_restriction_review_are_not_current_visit(self):
        for change in [{"completed_at": "2026-11-01T03:00:00+00:00"},
                       {"method": "restriction_review_no_request"}]:
            with self.subTest(change=change):
                source = copy.deepcopy(self.source)
                source["attempted_urls"][0].update(change)
                self.assertFalse(current_source_sufficient(source, self.decision, self.root, self.start, self.end))

    def test_failed_empty_and_blocked_fetches_cannot_prove_roster(self):
        for change in ({"http_status": 403}, {"http_status": 503},
                       {"http_status": None, "error": "timed out"},
                       {"barrier": "interactive_challenge"}, {"sha256": None}, {"sha256": "not-a-digest"},
                       {"method": "web_open", "web_result": "usable_primary_content", "http_status": 403},
                       {"method": "web_open", "web_result": "search_snippet_only"}):
            with self.subTest(change=change):
                attempted = {**self.source["attempted_urls"][0], **change}
                self.receipt["sources"] = [{**self.source, "attempted_urls": [attempted]}]
                self.assertIn("s: content_sufficient differs from current evidence", self.check()[0])

    def test_usable_rendered_official_roster_does_not_need_native_http_status(self):
        self.source["attempted_urls"][0].update(method="web_open", http_status=None,
                                              web_result="usable_primary_content")
        self.assertEqual(self.check()[0], [])

    def test_copying_queue_without_current_decision_is_rejected(self):
        self.baseline["issues"] = [{"issue_id": "full_protocol:trial", "trial_id": "trial", "kind": "full_protocol"}]
        self.assertTrue(any("inherited issues omitted" in e for e in self.check()[0]))

    def issue(self, state):
        issue = {"issue_id": "full_protocol:trial", "trial_id": "trial", "kind": "full_protocol",
                 "state": state, "reviewed_at": self.end.isoformat(), "finding": "Exact current question retained",
                 "question": "Current intake not stated", "next_action": "Read newly published primary if present",
                 "evidence_refs": ["evidence.json"]}
        self.baseline["issues"] = [{"issue_id": issue["issue_id"], "trial_id": "trial", "kind": "full_protocol"}]
        self.review["issue_updates"] = [issue]
        return issue

    def setup_triage(self):
        item = self.issue("OWNER_DECISION")
        self.baseline["issue_triage"] = {
            "version": 1, "rules": {"prior_decision": "keep scoped decision"},
            "gap_types": ["funding"], "decisions": {item["issue_id"]: {"topic": "prior_decision"}}}
        item.update(gap_type="funding", topic="prior_decision", remaining_available_steps=[])
        return item

    def test_policy_routes_missing_fact_without_closing_or_mutating_receipt(self):
        item = self.setup_triage()
        item.update(restriction_or_unpublished_evidence_refs=["evidence.json"],
                    deep_review_refs=["evidence.json"])
        errors, summary, queue = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["blocked_by_gap"], {"funding": 1})
        self.assertEqual(summary["owner_questions"], [])
        self.assertEqual(summary["clinical_reconciliation"], "INCOMPLETE")
        self.assertEqual(queue[0]["state"], "BLOCKED")
        self.assertEqual(queue[0]["reviewed_at"], item["reviewed_at"])
        self.assertEqual(item["state"], "OWNER_DECISION")
        self.assertEqual(queue[0]["recheck_after"], (self.end + timedelta(days=7)).isoformat())

    def test_standing_conflict_scope_and_frozen_fee_exception(self):
        item = self.setup_triage()
        policy = self.baseline["issue_triage"]
        policy["decisions"] = {}
        policy["rules"].update(fee_display="fees", weight_boundary_conflict="equality")
        policy["gap_types"].append("eligibility")
        item.update(topic="fee_display", restriction_or_unpublished_evidence_refs=["evidence.json"],
                    deep_review_refs=["evidence.json"])
        self.assertTrue(self.check()[0])  # old snapshot
        policy["standing_conflicts"] = {"fee_display": "funding", "weight_boundary_conflict": "eligibility"}
        for topic, gap in policy["standing_conflicts"].items():
            item.update(topic=topic, gap_type=gap)
            errors, summary, queue = self.check()
            self.assertEqual(errors, [])
            self.assertEqual(summary["owner_questions"], [])
            self.assertEqual(queue[0]["state"], "BLOCKED")
            item["owner_choice"] = {"kind": "editorial", "options": ["A", "B"],
                                    "impact": "display", "why_policy_insufficient": "repeat"}
            self.assertTrue(self.check()[0])
            del item["owner_choice"]
        item["gap_type"] = "funding"
        self.assertTrue(self.check()[0])

    def test_preview_counts_pending_questions_and_distinct_trials(self):
        item = self.setup_triage()
        item.update(restriction_or_unpublished_evidence_refs=["evidence.json"],
                    deep_review_refs=["evidence.json"])
        self.baseline["issues"].append({"issue_id": "independent_selection:trial",
                                        "trial_id": "trial", "kind": "independent_selection"})
        errors, summary, queue = validate(self.baseline, self.review, self.receipt,
                                          self.root, checkpoint_at=self.end)
        self.assertEqual(errors, [])
        self.assertEqual(summary["issues_remaining"], 2)
        self.assertEqual(summary["trials_with_open_issues"], 1)
        self.assertEqual(summary["blocked_by_gap"], {"funding": 1})
        self.assertEqual(queue, [])

    def test_scoped_hold_and_suspension_check_real_catalog(self):
        item = self.setup_triage()
        item.update(state="BLOCKED", topic="access_conflict",
                    restriction_or_unpublished_evidence_refs=["evidence.json"],
                    deep_review_refs=["evidence.json"])
        directory = self.root / "data"
        directory.mkdir()
        trial = {"id": "trial", "available_for_matching": True, "species": ["Dog", "Cat"]}
        self.baseline["issue_triage"]["decisions"][item["issue_id"]]["hold"] = {"species": "Cat"}
        write(directory / "trials_base.json", [trial])
        self.assertTrue(any("disputed access" in e for e in self.check()[0]))
        trial["species"] = ["Dog"]
        write(directory / "trials_base.json", [trial])
        self.assertEqual(self.check()[0], [])
        item["topic"] = "suspension"
        self.assertTrue(any("suspended" in e for e in self.check()[0]))
        trial["available_for_matching"] = False
        write(directory / "trials_base.json", [trial])
        self.assertEqual(self.check()[0], [])

    def test_no_evidence_or_unfinished_work_cannot_be_routed_away(self):
        item = self.setup_triage()
        self.assertTrue(self.check()[0])
        item.update(restriction_or_unpublished_evidence_refs=["evidence.json"],
                    remaining_available_steps=["read permitted protocol"])
        self.assertTrue(self.check()[0])
        item.update(state="BLOCKED", remaining_available_steps=[])
        self.assertTrue(self.check()[0])
        earlier = (self.end + timedelta(days=1)).isoformat()
        self.baseline["issues"][0]["recheck_after"] = earlier
        item["recheck_after"] = (self.end + timedelta(days=7)).isoformat()
        errors, _, queue = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(queue[0]["recheck_after"], earlier)
        item["new_primary_signal"] = True
        self.assertTrue(self.check()[0])

    def test_prior_decision_needs_material_change_or_distinct_scope(self):
        item = self.setup_triage()
        item["owner_choice"] = {"kind": "editorial", "options": ["Show both prices", "Show coverage only"],
                                "impact": "fee wording", "why_policy_insufficient": "new conflicting terms"}
        self.assertTrue(self.check()[0])
        item["topic"] = "other"
        self.assertTrue(self.check()[0])
        item["owner_choice"]["distinct_scope"] = "Fees for a separate site"
        self.assertEqual(self.check()[0], [])
        item["topic"] = "prior_decision"
        self.baseline["issues"][0]["evidence_refs"] = ["evidence.json"]
        item["owner_choice"].update(material_change="new consent", new_evidence_refs=["evidence.json"])
        self.assertTrue(self.check()[0])
        (self.root / "amendment.json").write_text('{"consent": "new"}')
        item["evidence_refs"].append("amendment.json")
        item["owner_choice"]["new_evidence_refs"] = ["amendment.json"]
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(len(summary["owner_questions"]), 1)
        item["owner_choice"]["options"] = ["A", " a "]
        self.assertTrue(self.check()[0])

    def test_real_blocker_can_finish_available_work_without_clinical_complete(self):
        self.issue("BLOCKED")["restriction_or_unpublished_evidence_refs"] = ["evidence.json"]
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["clinical_reconciliation"], "INCOMPLETE")

    def test_permitted_work_cannot_be_reported_finished(self):
        self.issue("OPEN_AVAILABLE")
        self.assertTrue(any("permitted tasks remain" in e for e in self.check()[0]))

    def test_future_end_cannot_claim_time_limit_reached(self):
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        self.baseline["execution_deadline"] = future
        self.review["ended_at"] = future
        self.review["stop"] = {"reason": "time_limit", "deadline": future, "detail": "Clock limit"}
        errors, summary, _ = self.check()
        self.assertEqual(errors, ["execution end is later than the current time"])
        self.assertEqual(summary["status"], "FAIL")

    def test_fake_early_timeout_rejected_real_deadline_retains_work(self):
        self.issue("OPEN_AVAILABLE")
        self.review["stop"] = {"reason": "time_limit", "detail": "Run boundary reached",
                               "deadline": "2026-11-02T06:00:00+00:00"}
        self.assertTrue(any("time limit not reached" in e for e in self.check()[0]))
        self.review["stop"]["deadline"] = self.end.isoformat()
        self.assertTrue(any("time limit not reached" in e for e in self.check()[0]))
        self.review["stop"]["deadline"] = self.baseline["execution_deadline"]
        self.review["ended_at"] = self.baseline["execution_deadline"]
        errors, summary, _ = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["clinical_reconciliation"], "INCOMPLETE")

    def test_expired_deferral_and_new_signal_cannot_hide_due_work(self):
        item = self.issue("DEFERRED")
        item.update(recheck_after="2026-11-03T06:00:00+00:00", deferral_basis="Individual published gap")
        self.assertEqual(self.check()[0], [])
        item["deadline_crossed"] = True
        self.assertTrue(any("due signal" in e for e in self.check()[0]))

    def test_known_source_is_not_canonical_protocol_identity(self):
        self.review["discovered_urls"] = ["https://example.org/new-protocol"]
        lead = {"url": self.review["discovered_urls"][0], "disposition": "VERIFIED_EXISTING",
                "primary_url": "https://example.org/new-protocol", "reason": "Known institution",
                "related_source_id": "s", "evidence_refs": ["evidence.json"]}
        self.review["leads"] = [lead]
        self.assertTrue(any("exact canonical identity" in e for e in self.check()[0]))
        lead.update(canonical_ids=["trial"], identity_comparison="Same protocol number and cohort")
        self.assertEqual(self.check()[0], [])

    def test_full_protocol_resolution_needs_all_facts(self):
        item = self.issue("RESOLVED")
        self.assertTrue(any("incomplete full protocol" in e for e in self.check()[0]))
        item["facts_checked"] = ["identity", "recruitment_sites", "eligibility", "funding", "contacts"]
        errors, summary, handoff = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["issues_resolved"], 1)
        self.assertEqual(handoff[0]["state"], "RESOLVED")

    def test_inherited_protocol_identity_has_a_valid_open_handoff(self):
        item = self.issue("OWNER_DECISION")
        for row in (item, self.baseline["issues"][0]):
            row.update(issue_id="protocol_identity:trial", kind="protocol_identity")
        errors, summary, handoff = self.check()
        self.assertEqual(errors, [])
        self.assertEqual(summary["issues_resolved"], 0)
        self.assertEqual(handoff[0]["state"], "OWNER_DECISION")
        item["state"] = "RESOLVED"
        self.assertTrue(any("exact primary protocol identity" in e for e in self.check()[0]))
        item["identity_review"] = {"canonical_ids": ["trial"], "comparison": "Exact cohort and intervention compared",
                                   "decision": "Keep independent cohort", "primary_evidence_refs": ["evidence.json"]}
        self.assertEqual(self.check()[0], [])

    def seed_files(self, prior):
        data = self.root / "data"
        data.mkdir()
        (data / "audit_state.json").write_text(json.dumps({"protocol_selection_review": {"progress_receipt": "progress.json"}}))
        (data / "protocol_selection_cases.json").write_text(json.dumps({"reviews": [{"trial_id": "trial"}]}))
        (data / "audit_execution_queue.json").write_text(json.dumps({"issues": prior}))
        (self.root / "progress.json").write_text(json.dumps([{"trial_id": "trial", "status": "current_full_protocol_not_verified"}]))

    def test_manual_budget_is_elapsed_time_across_fall_clock_change(self):
        self.seed_files([])
        (self.root / "data/trials_base.json").write_text("[]")
        (self.root / "data/source_inventory.json").write_text('{"sources": []}')
        start = datetime(2026, 11, 1, 0, 45, tzinfo=ZoneInfo("America/New_York"))
        baseline = initialize(self.root / "clock-test", self.root, start)
        deadline = datetime.fromisoformat(baseline["execution_deadline"])
        self.assertEqual(deadline - start.astimezone(timezone.utc), timedelta(hours=3))
        self.assertEqual(deadline.isoformat(), "2026-11-01T02:45:00-05:00")

    def test_resolved_work_is_not_reopened_by_obsolete_pending_list(self):
        self.seed_files([{"issue_id": "full_protocol:trial", "trial_id": "trial", "kind": "full_protocol", "state": "RESOLVED"}])
        trial = {"id": "trial", "url": "https://example.org/trial", "verified": "2026-11-01"}
        queue = seed_queue(self.root, [trial], [trial], self.end)
        self.assertEqual(queue["issues"], [])
        self.assertEqual(len(queue["resolved_history"]), 1)
        trial["verified"] = "2026-09-01"
        self.assertEqual(len(seed_queue(self.root, [trial], [trial], self.end)["issues"]), 1)

    def test_seed_queue_accepts_wrapped_progress_receipt(self):
        self.seed_files([])
        (self.root / "progress.json").write_text(json.dumps({"rows": [
            {"trial_id": "trial", "status": "current_full_protocol_not_verified",
             "remaining_fact": "Current contact is not published"}
        ]}))
        trial = {"id": "trial", "url": "https://example.org/trial", "verified": "2026-11-01"}
        issue = seed_queue(self.root, [trial], [trial], self.end)["issues"][0]
        self.assertEqual(issue["question"], "Current contact is not published")

    def test_unknown_date_and_missing_cases_seed_real_work(self):
        self.seed_files([])
        (self.root / "data/protocol_selection_cases.json").write_text('{"reviews":[]}')
        trial = {"id": "other", "url": "https://example.org/other"}
        kinds = {x["kind"] for x in seed_queue(self.root, [trial], [trial], self.end)["issues"]}
        self.assertEqual(kinds, {"full_protocol", "independent_selection"})

    def test_seed_queue_preserves_pending_current_protocol_ledger_rows(self):
        self.seed_files([])
        (self.root / "progress.json").write_text(json.dumps({"rows": [
            {"record_id": "trial", "status": "PRIMARY_EVIDENCE_AVAILABLE_FOR_CLINICAL_COMPARISON"}
        ]}))
        trial = {"id": "trial", "url": "https://example.org/trial", "verified": "2026-11-01"}
        self.assertEqual(seed_queue(self.root, [trial], [trial], self.end)["issues"][0]["due_reason"],
                         "retained_pending")

    def test_current_protocol_ledger_full_review_does_not_seed_pending_work(self):
        self.seed_files([])
        (self.root / "progress.json").write_text(json.dumps({"rows": [
            {"record_id": "trial", "status": "FULL_CURRENT_REVIEW"}
        ]}))
        trial = {"id": "trial", "url": "https://example.org/trial", "verified": "2026-11-01"}
        self.assertEqual(seed_queue(self.root, [trial], [trial], self.end)["issues"], [])

    def policy_fixture(self, rule):
        item = self.issue("POLICY_RESOLVED")
        self.baseline["issues"][0]["state"] = "OWNER_DECISION"
        item.update(previous_verified="2026-10-20", full_protocol_review_complete=False,
                    resolved_scope="current_access" if rule == "avma_closed" else "deadline_interpretation",
                    policy_resolution={"rule": rule, "evidence_refs": ["evidence.json"],
                                       "identity_comparison": "Exact protocol/cohort identifier compared"})
        data = self.root / "data"
        data.mkdir(exist_ok=True)
        (data / "audit_owner_policy.json").write_text(json.dumps({"rules": {rule: {"enabled": True}}}))
        trial = {"id": "trial", "verified": "2026-10-20"}
        return item, trial

    def test_owner_closed_policy_requires_exact_inactive_registry_record(self):
        item, trial = self.policy_fixture("avma_closed")
        item["policy_resolution"].update(registry_status="Completed", avma_vct_code="VCT123")
        trial.update(available_for_matching=False, registry_status="Completed", avma_vct_code="VCT123")
        path = self.root / "data/trials_base.json"
        path.write_text(json.dumps([trial]))
        self.assertEqual(self.check()[0], [])
        self.assertEqual(self.check()[1]["policy_questions_resolved"], 1)
        trial["available_for_matching"] = True
        path.write_text(json.dumps([trial]))
        self.assertTrue(any("unsupported owner-policy" in e for e in self.check()[0]))

    def test_owner_date_policy_needs_persisted_date_and_cannot_refresh_clinical_date(self):
        item, trial = self.policy_fixture("study_end_as_recruitment_end")
        item["policy_resolution"]["published_study_end"] = "2027-03-31"
        trial.update(recruitment_end="2027-03-31", recruitment_end_basis={
            "rule": "study_end_as_recruitment_end", "primary_url": "https://example.org/protocol",
            "published_study_end": "2027-03-31", "evidence_refs": ["evidence.json"]})
        path = self.root / "data/trials_base.json"
        path.write_text(json.dumps([trial]))
        self.assertEqual(self.check()[0], [])
        trial["verified"] = "2026-11-02"
        path.write_text(json.dumps([trial]))
        self.assertTrue(any("unsupported owner-policy" in e for e in self.check()[0]))

    def test_owner_date_policy_cannot_close_a_different_clinical_scope(self):
        item, trial = self.policy_fixture("study_end_as_recruitment_end")
        item["policy_resolution"]["published_study_end"] = "2027-03-31"
        item["resolved_scope"] = "funding"
        trial.update(recruitment_end="2027-03-31", recruitment_end_basis={
            "rule": "study_end_as_recruitment_end", "primary_url": "https://example.org/protocol",
            "published_study_end": "2027-03-31", "evidence_refs": ["evidence.json"]})
        (self.root / "data/trials_base.json").write_text(json.dumps([trial]))
        self.assertTrue(any("unsupported owner-policy" in e for e in self.check()[0]))

    def test_policy_resolution_history_does_not_reopen_until_full_review_is_due(self):
        self.seed_files([{"issue_id": "full_protocol:trial", "trial_id": "trial", "kind": "full_protocol",
                          "state": "POLICY_RESOLVED"}])
        trial = {"id": "trial", "url": "https://example.org/trial", "verified": "2026-11-01"}
        self.assertEqual(seed_queue(self.root, [trial], [trial], self.end)["issues"], [])
        (self.root / "progress.json").write_text(json.dumps([{"trial_id": "trial",
            "status": "current_full_protocol_not_verified", "remaining_fact": "Old owner date question"}]))
        trial["verified"] = "2026-09-01"
        due = seed_queue(self.root, [trial], [trial], self.end)["issues"]
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0]["due_reason"], "28_day_review")
        self.assertNotEqual(due[0]["question"], "Old owner date question")

    def test_unprocessed_discovery_url_cannot_disappear(self):
        self.review["discovered_urls"] = ["https://example.org/not-reviewed"]
        self.assertTrue(any("all discovered URLs" in e for e in self.check()[0]))


if __name__ == "__main__":
    unittest.main()
