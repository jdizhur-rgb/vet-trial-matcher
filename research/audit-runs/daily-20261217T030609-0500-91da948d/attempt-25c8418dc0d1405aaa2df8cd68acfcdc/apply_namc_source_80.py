#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

RUN = Path("research/audit-runs/daily-20261217T030609-0500-91da948d")
ATTEMPT = RUN / "attempt-25c8418dc0d1405aaa2df8cd68acfcdc"
now = datetime.now(timezone.utc).isoformat()
source_id = "kr-namc-solid-tumor-study"
search_url = (
    "https://www.namc.co.kr/bbs/board.php?bo_table=tl_notice"
    "&sfl=wr_subject%7C%7Cwr_content&stx=%EA%B3%A0%ED%98%95%EC%95%94"
)
html_path = Path("/tmp/namc-search-%EA%B3%A0%ED%98%95%EC%95%94.html")
html_digest = hashlib.sha256(html_path.read_bytes()).hexdigest()

protocols = [{
    "identity": "NAMC / VetSpert / Seoul National University malignant solid-tumour invitation",
    "canonical_ids": [],
    "disposition": (
        "The current official NAMC board search has exactly one matching historical notice. "
        "Its live index excerpt describes an eight-week dog/cat study with care and treatment "
        "support except the initial visit, but publishes no current year, enrollment window, "
        "eligibility details, or open status. It is not represented as an active catalog trial."
    ),
}]

batch = {
    "captured_at": now,
    "method": "permitted current official NAMC board search, without opening the restricted notice detail URL",
    "source_id": source_id,
    "search_url": search_url,
    "http_status": 200,
    "html_sha256": html_digest,
    "html_bytes": html_path.stat().st_size,
    "query": "고형암 (solid tumour)",
    "result_count": 1,
    "protocols": protocols,
    "finding": (
        "The current official NAMC notice-board search returns exactly one solid-tumour item: "
        "'Recruiting dogs and cats with malignant solid tumours for a clinical trial.' The live "
        "index excerpt names VetSpert and Seoul National University, an eight-week study, and "
        "support for examination/treatment costs except the initial visit. The item is an old "
        "low-number notice (wr_id=23 versus current board entries above 500), shows only 07-14, "
        "and supplies no current enrollment dates or open-status marker. No active catalog entry "
        "is created or inferred."
    ),
    "access_note": (
        "The restricted exact detail URL with page=14&wr_id=23 was not opened. The current board "
        "index and its permitted built-in search route were fetched once and used as roster evidence."
    ),
}
batch_path = ATTEMPT / "source-batch-80.json"
batch_path.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n")
batch_ref = str(batch_path)
batch_digest = hashlib.sha256(batch_path.read_bytes()).hexdigest()

review_path = ATTEMPT / "execution-review.json"
receipt_path = ATTEMPT / "receipt-working.json"
review = json.loads(review_path.read_text())
receipt = json.loads(receipt_path.read_text())
row = next(item for item in review["source_reviews"] if item["source_id"] == source_id)
row.update({
    "reviewed_at": now,
    "finding": batch["finding"],
    "catalog_comparison": (
        "No exact NAMC/VetSpert solid-tumour identity exists in the canonical catalog. The live "
        "official index does not establish a current cohort, so the historical notice remains "
        "excluded instead of being promoted to an active trial."
    ),
    "protocols": protocols,
    "current_official_content": True,
    "roster_complete": True,
    "evidence_refs": [batch_ref],
    "roster_evidence_refs": [batch_ref],
    "remaining_available_steps": [],
    "completion_basis": (
        "The source is one named invitation, not an institution-wide trial roster. Its permitted "
        "current official board search returns exactly one matching notice and no current active "
        "protocol data; the restricted detail route was not touched."
    ),
    "access_note": batch["access_note"],
})

rec = next(item for item in receipt["sources"] if item["source_id"] == source_id)
rec["attempted_urls"].append({
    "url": search_url,
    "method": "native_curl_permitted_official_board_search",
    "completed_at": now,
    "http_status": 200,
    "sha256": html_digest,
    "bytes": html_path.stat().st_size,
    "result": "http_ok",
    "evidence_file": batch_ref,
    "evidence_ref": batch_ref,
    "evidence_sha256": batch_digest,
})
rec.update({
    "opened_this_run": True,
    "route_used": search_url,
    "master_result": "reviewed_via_current_official_board_search",
    "content_sufficient": True,
    "processing_complete": True,
    "protocols_seen": 1,
})
receipt["content_sufficient_total"] = sum(bool(item.get("content_sufficient")) for item in receipt["sources"])
review_path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
(RUN / "execution-review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"closed_source": source_id, "content_sufficient_total": receipt["content_sufficient_total"]}))
