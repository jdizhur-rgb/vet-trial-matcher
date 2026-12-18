# Recovery checkpoint: deadline review 17 and JHU correction

- Run: `daily-20261218T030318-0500-ebe4c962`
- Attempt: `e68067539d70447691df8c449eafcf26`
- Stage: clinical
- Continued from remotely verified segment 37.

## Completed

- Checked the final 19 deadline-ledger records against exact current official sources.
- Accounted for all 352 catalog records in the deadline ledger: 113 have an exact canonical date comparison, 239 current exact protocols publish no canonical cutoff, and 0 rows remain unfinished.
- Corrected `jhu-cigat-mammary-kubanda-cryo-2026`: the current Johns Hopkins CIGAT Phase IB page explicitly says the study is recruiting. Restored the record to confirmed current, open, and matchable; refreshed its contact and independent selection review.
- Kept the old UMN CAR-T record archived as a duplicate because the current Minnesota site is already represented by the active LEAH B-cell CAR-T record.
- Rebuilt and validated the complete catalog and static site: 353 records, 174 active matcher records, 167 treatment records, 7 access records, and 174/174 current public selection reviews. Catalog validation, matcher tests, full site build, production-sync validation, and `git diff --check` all passed.
- No held URL was retried and no outreach was performed.

## Accounting

This checkpoint remains `CHECKPOINT_INCOMPLETE`: deadline review is complete, but source-level available follow-up actions and external evidence gaps remain visible in the execution review. Current issue accounting remains 21 resolved and 85 blocked; it is not represented as a completed daily audit.

Status: **INCOMPLETE**.
