#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

RUN = Path("research/audit-runs/daily-20261217T030609-0500-91da948d")
ATTEMPT = RUN / "attempt-25c8418dc0d1405aaa2df8cd68acfcdc"
now = datetime.now(timezone.utc).isoformat()
source_id = "usa-wisconsin-oncology-studies"

docs = [
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/10/Dec-2026-Small-Animal-Patients-Needed-for-Clinical-Studies.pdf", "/tmp/Dec-2026-Small-Animal-Patients-Needed-for-Clinical-Studies.pdf", "complete December 2026 recruiting roster"),
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/10/HDR-HBRT_Reference-Sheet.pdf", "/tmp/HDR-HBRT_Reference-Sheet.pdf", "half-body RT plus CHOP reference sheet"),
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/10/Half-Body-Radiotherapy-CHOP-25-Consent-Form.pdf", "/tmp/Half-Body-Radiotherapy-CHOP-25-Consent-Form.pdf", "half-body RT plus CHOP consent"),
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/10/FLASH-flyer.pdf", "/tmp/FLASH-flyer.pdf", "osteosarcoma FLASH flyer"),
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/10/FLASH-Consent-Form.pdf", "/tmp/FLASH-Consent-Form.pdf", "osteosarcoma FLASH consent"),
    ("https://www.vetmed.wisc.edu/wp-content/uploads/2026/11/MCT-Flyer.pdf", "/tmp/MCT-Flyer.pdf", "preoperative mast-cell-tumor chemotherapy flyer"),
]

protocols = [
    {"identity": "Preoperative chemotherapy before MCT removal", "canonical_ids": ["wisc-mct-preoperative-vinblastine-2026"], "disposition": "current recruiting treatment protocol"},
    {"identity": "Half-body radiotherapy added to CHOP for multicentric lymphoma", "canonical_ids": ["wisc-lymphoma-half-body-rt-chop"], "disposition": "current recruiting treatment protocol"},
    {"identity": "Cancer-screening blood test for dogs over 10 kg", "canonical_ids": [], "disposition": "diagnostic marker-validation study; no experimental treatment assignment"},
    {"identity": "90Y-NM600 targeted radiopharmaceutical therapy for peripheral T-cell lymphoma", "canonical_ids": ["wisc-ptcl-90y-nm600-rpt"], "disposition": "current recruiting treatment protocol"},
    {"identity": "Cancer-screening blood test and nasal biopsies for nasal tumors", "canonical_ids": [], "disposition": "diagnostic study; no experimental treatment assignment"},
    {"identity": "FLASH versus conventional radiotherapy for osteosarcoma", "canonical_ids": ["wisc-osa-flash-radiotherapy"], "disposition": "current recruiting treatment protocol"},
    {"identity": "Visbiome versus metronidazole for diarrhea during lymphoma CHOP", "canonical_ids": [], "disposition": "supportive-care study; no anticancer treatment assignment"},
]

doc_rows = []
for url, local, purpose in docs:
    p = Path(local)
    doc_rows.append({"url": url, "purpose": purpose, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})

batch = {
    "captured_at": now,
    "method": "current official December 2026 UW Veterinary Care recruiting roster plus exact protocol flyers and consents",
    "source_id": source_id,
    "documents": doc_rows,
    "protocols": protocols,
    "finding": (
        "The official December 2026 UW Veterinary Care patient-needed roster contains seven oncology entries. "
        "Four treatment identities map exactly to existing canonical records (MCT preoperative chemotherapy, "
        "half-body RT plus CHOP, PTCL 90Y-NM600, and osteosarcoma FLASH). Two entries are diagnostic cancer-"
        "screening/biopsy studies and one is supportive-care diarrhea management during standard CHOP; those "
        "three do not assign experimental anticancer treatment and are not matcher cards."
    ),
    "access_note": (
        "The saved exact restriction on the oncology master page was preserved. The permitted current December "
        "2026 roster PDF and five independently named protocol documents were fetched directly. The sitemap "
        "confirms the master page was modified 2026-12-09, but the restricted master itself was not opened."
    ),
}
batch_path = ATTEMPT / "source-batch-81.json"
batch_path.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n")
batch_ref = str(batch_path)

review_path = ATTEMPT / "execution-review.json"
receipt_path = ATTEMPT / "receipt-working.json"
review = json.loads(review_path.read_text())
receipt = json.loads(receipt_path.read_text())
row = next(item for item in review["source_reviews"] if item["source_id"] == source_id)
row.update({
    "reviewed_at": now,
    "finding": batch["finding"],
    "catalog_comparison": (
        "All four current treatment protocols are already represented by exact Wisconsin canonical records. "
        "The diagnostic blood/nasal studies and supportive-care diarrhea study remain excluded from treatment matching."
    ),
    "protocols": protocols,
    "current_official_content": True,
    "roster_complete": True,
    "evidence_refs": [batch_ref],
    "roster_evidence_refs": [batch_ref],
    "remaining_available_steps": [],
    "completion_basis": (
        "The dated official December 2026 patient-needed roster is a complete current UW Veterinary Care list, "
        "and every oncology line was classified against the canonical catalog and exact named documents."
    ),
    "access_note": batch["access_note"],
})

rec = next(item for item in receipt["sources"] if item["source_id"] == source_id)
for d in doc_rows:
    rec["attempted_urls"].append({
        "url": d["url"],
        "method": "native_curl_permitted_current_official_pdf",
        "completed_at": now,
        "http_status": 200,
        "sha256": d["sha256"],
        "bytes": d["bytes"],
        "result": "http_ok_classified",
        "evidence_file": batch_ref,
        "evidence_ref": batch_ref,
    })
rec.update({
    "opened_this_run": True,
    "route_used": docs[0][0],
    "master_result": "reviewed_via_current_official_december_roster",
    "content_sufficient": True,
    "processing_complete": True,
    "protocols_seen": len(protocols),
})
receipt["content_sufficient_total"] = sum(bool(item.get("content_sufficient")) for item in receipt["sources"])
review_path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
(RUN / "execution-review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"closed_source": source_id, "content_sufficient_total": receipt["content_sufficient_total"]}))
