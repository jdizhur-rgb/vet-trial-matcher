#!/usr/bin/env python3
"""Close the recovery execution review after all permitted work is accounted for."""

from datetime import datetime, timezone
import json
from pathlib import Path


path = Path(__file__).with_name("execution-review.json")
review = json.loads(path.read_text(encoding="utf-8"))
ended_at = datetime.now(timezone.utc).isoformat()
review["ended_at"] = ended_at
review["stop"] = {
    "reason": "completed_available_work",
    "detail": (
        "Targeted recovery searches, URL preflights and permitted result opens were completed for "
        "every executor-available source, issue, discovery lead and deadline row. Remaining unknowns "
        "are documented external publication/access or owner-decision gaps; no permitted public step remains."
    ),
    "evidence_refs": [
        str(Path(__file__).with_name("recovery-evidence-index.json").relative_to(Path(__file__).resolve().parents[4])),
        str(Path(__file__).with_name("execution-preview.json").relative_to(Path(__file__).resolve().parents[4])),
    ],
}
path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(ended_at)
