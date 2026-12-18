# Recovery checkpoint: exact-source follow-up 01

- Logical run: `daily-20261218T030318-0500-ebe4c962`
- Recovery attempt: `e68067539d70447691df8c449eafcf26`
- Recovery owner: `e68067539d70447691df8c449eafcf26`
- Stage: `clinical`
- Continued from the verified `segment-21-final-publication-readiness` snapshot.

## Completed block

Two exact protocol-source gaps were rechecked through current indexed primary-source search results:

- Tufts primary pulmonary carcinoma SBRT
- NC State canine soft-tissue sarcoma XCSgel

Both exact source routes remain under recorded `do_not_request` restrictions. No held URL was opened and no clinical date or eligibility field was refreshed from search snippets. No permitted protocol-level alternate URL or flyer was found in this block, so both issues were changed from `OPEN_AVAILABLE` to `BLOCKED` with the source-access evidence preserved in `recovery-search-followup-01.json`.

## Current accounting

- issue states: 12 resolved, 37 blocked, 57 open
- remaining available actions: 180
- remaining deadline checks: 118
- catalog/data changes in this block: none
- preview errors: none

Status: **INCOMPLETE**. Recovery continues under the same logical run and active lease.
