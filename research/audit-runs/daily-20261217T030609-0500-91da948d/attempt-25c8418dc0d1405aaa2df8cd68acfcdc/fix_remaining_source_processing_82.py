#!/usr/bin/env python3
import json
from pathlib import Path

RUN = Path("research/audit-runs/daily-20261217T030609-0500-91da948d")
ATTEMPT = RUN / "attempt-25c8418dc0d1405aaa2df8cd68acfcdc"
receipt_path = ATTEMPT / "receipt-working.json"
receipt = json.loads(receipt_path.read_text())
for sid in ("uk-rvc-clinical-investigation-centre", "usa-oklahoma-state-clinical-trials"):
    row = next(item for item in receipt["sources"] if item["source_id"] == sid)
    row["processing_complete"] = False
receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
