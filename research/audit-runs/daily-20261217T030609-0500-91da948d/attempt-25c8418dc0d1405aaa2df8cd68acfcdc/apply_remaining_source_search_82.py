#!/usr/bin/env python3
import json
from datetime import datetime, timezone
from pathlib import Path

RUN = Path("research/audit-runs/daily-20261217T030609-0500-91da948d")
ATTEMPT = RUN / "attempt-25c8418dc0d1405aaa2df8cd68acfcdc"
now = datetime.now(timezone.utc).isoformat()

evidence = {
    "captured_at": now,
    "method": "current official-domain Web search and permitted official pages; exact restricted routes were not opened",
    "sources": [
        {
            "source_id": "uk-rvc-clinical-investigation-centre",
            "queries": [
                "site:rvc.ac.uk canine cancer clinical trial current owner RVC 2026",
                "site:rvc.ac.uk/Media/Default canine oncology clinical trial PDF",
                "site:rvc.ac.uk/research/projects dog cancer clinical trial RVC recruitment",
                "site:rvc.ac.uk Clinical Investigation Centre dogs trial cancer",
            ],
            "official_documents": [
                {
                    "url": "https://www.rvc.ac.uk/Media/Default/Clinical%20Investigation%20Centre/Documents/WebsiteflyermetronomictherapytrialKMAL08042014.pdf",
                    "finding": "Official flyer for metronomic cyclophosphamide +/- firocoxib in advanced canine carcinoma; document identity and 2014 filename are historical and do not establish current recruitment.",
                },
                {
                    "url": "https://www.rvc.ac.uk/Media/Default/Research/documents/Consent-form-Insulinoma-Treatment-Survey.pdf",
                    "finding": "URN SR2023-0035 quality-of-life questionnaire around owner-selected insulinoma treatment; observational outcome collection, not assignment of experimental anticancer treatment.",
                },
                {
                    "url": "https://stories.rvc.ac.uk/act-spring-oncology-appeal/index.html",
                    "finding": "Current official oncology-service appeal describes clinical care but does not enumerate a current clinical-trial roster.",
                },
                {
                    "url": "https://jobs.rvc.ac.uk/RSS/",
                    "finding": "Current official RSS confirms the Clinical Investigations Centre exists; it is not an owner-facing study roster.",
                },
            ],
            "finding": "Fresh official-domain searches expose one historical oncology-treatment flyer, one 2023 observational insulinoma survey, and current general oncology/CIC pages, but no dated complete current owner-facing roster. The exact restricted CIC master and projects routes were not opened. Current enrollment and roster completeness therefore remain unproven.",
            "catalog_comparison": "The historical metronomic carcinoma flyer is not promoted to a current card. The insulinoma questionnaire does not assign experimental treatment. No new matchable identity can be verified.",
            "remaining_available_steps": [
                "Obtain a permitted current RVC owner-facing CIC roster or a dated official protocol page that explicitly states current recruitment; preserve the exact route restrictions."
            ],
        },
        {
            "source_id": "usa-oklahoma-state-clinical-trials",
            "queries": [
                "site:vethospital-cs.okstate.edu canine cancer clinical trial Oklahoma State",
                "site:vetmed.okstate.edu canine cancer clinical trial owner enrollment Oklahoma State",
                "site:vethospital-cs.okstate.edu/info-for-researchers cancer trial dog",
                "site:vethospital-cs.okstate.edu osteosarcoma trial dog",
            ],
            "official_documents": [
                {
                    "url": "https://vethospital.okstate.edu/",
                    "finding": "Current search-engine rendering of the official hospital home page, crawled yesterday/today, still offers a Browse Clinical Trials link but does not expose the linked roster content.",
                },
                {
                    "url": "https://vethospital-cs.okstate.edu/services/small-animal-internal-medicine",
                    "finding": "Current official service page states chemotherapy and radiation therapy are not currently offered at the hospital and complex oncology cases are referred elsewhere.",
                },
                {
                    "url": "https://vethospital.okstate.edu/services",
                    "finding": "Current official hospital services roster does not list an oncology service.",
                },
                {
                    "url": "https://vetmed.okstate.edu/research/nanomedicine-lab",
                    "finding": "Current official laboratory page says several veterinary cancer trials are active but supplies no named protocol, eligibility, owner invitation, site access, dates, or enrollment status by cohort.",
                },
                {
                    "url": "https://vetmed.okstate.edu/about/departments/physiological-sciences/thematic_research_areas",
                    "finding": "Current official research page says INTERACT is running several clinical trials but does not enumerate an owner-facing roster.",
                },
            ],
            "finding": "Fresh official-domain searches confirm an active generic clinical-trials entry point and research groups reporting several trials, while current hospital service pages say oncology treatment is not offered. No permitted result exposes the complete current trial roster or a named owner-enrolling oncology protocol. The statements cannot be combined into a false zero-trial conclusion or an active card.",
            "catalog_comparison": "No exact current protocol identity can be reconciled to the canonical catalog. Historical CV/grant references are not owner enrollment evidence.",
            "remaining_available_steps": [
                "Obtain a permitted current Oklahoma State owner-facing clinical-trials roster or dated exact oncology protocol; do not open the saved restricted master, fallback, or hospital-root routes directly."
            ],
        },
    ],
}

batch_path = ATTEMPT / "source-batch-82.json"
batch_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
batch_ref = str(batch_path)

review_path = ATTEMPT / "execution-review.json"
receipt_path = ATTEMPT / "receipt-working.json"
review = json.loads(review_path.read_text())
receipt = json.loads(receipt_path.read_text())

for source in evidence["sources"]:
    sid = source["source_id"]
    row = next(item for item in review["source_reviews"] if item["source_id"] == sid)
    row.update({
        "reviewed_at": now,
        "finding": source["finding"],
        "catalog_comparison": source["catalog_comparison"],
        "protocols": [],
        "current_official_content": True,
        "roster_complete": False,
        "evidence_refs": list(dict.fromkeys(row.get("evidence_refs", []) + [batch_ref])),
        "roster_evidence_refs": [],
        "remaining_available_steps": source["remaining_available_steps"],
        "completion_basis": None,
        "documents_observed": source["official_documents"],
        "access_note": "Exact saved restrictions were preserved; evidence came from official-domain search results and separately permitted official pages.",
    })
    rec = next(item for item in receipt["sources"] if item["source_id"] == sid)
    for doc in source["official_documents"]:
        rec["attempted_urls"].append({
            "url": doc["url"],
            "method": "official_domain_web_search_or_permitted_page",
            "completed_at": now,
            "result": "current_official_content_insufficient_for_complete_roster",
            "evidence_file": batch_ref,
            "evidence_ref": batch_ref,
        })
    rec.update({
        "opened_this_run": True,
        "route_used": "official-domain Web search and permitted official pages",
        "master_result": "partial",
        "content_sufficient": False,
        "processing_complete": False,
        "protocols_seen": 0,
    })

receipt["content_sufficient_total"] = sum(bool(item.get("content_sufficient")) for item in receipt["sources"])
review_path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
(RUN / "execution-review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"processed": [s["source_id"] for s in evidence["sources"]], "content_sufficient_total": receipt["content_sufficient_total"]}))
