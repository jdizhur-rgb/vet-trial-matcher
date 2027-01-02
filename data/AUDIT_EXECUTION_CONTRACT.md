# Daily execution evidence contract — 2026-11-01

This is the executable accounting contract for the daily trial audit, not a
replacement for clinical judgment, the strict receipt validator or access rules.
`scripts/audit_execution_gate.py` makes no network requests and does not change
canonical clinical data or verification dates. Historical run scripts/receipts
remain immutable. Do not clone a historical `finalize.py` into a new run.

## Start and finish

Before reading external sources, from fresh main run:

```sh
python scripts/audit_execution_gate.py init research/audit-runs/<run_id> --scheduled
```

This freezes source/catalog/public IDs, input hashes and unresolved trial issues
in `execution-baseline.json`, plus a deliberately empty `execution-review.json`.
When no durable queue exists, seed from the actual previous daily full-review
ledger, the protocol-selection progress receipt, missing independent cases and
canonical verification ages (28 days or unknown). No visits, completion or new
clinical dates are claimed by initialization. Preserve independently resolved
issues in the handoff so an obsolete historical pending list cannot reopen them;
an actually due/new issue still requires a new review.
Omit `--scheduled` for an off-schedule run (180 minutes from actual start).
For a journal-owned START/RESTART supply `--owner OWN_RETAINED_UUID` to init as
well; this binds the baseline to the actual confirmed claim's deadline rather
than restarting the clock after initialization.
Initialization freezes the real execution deadline; finalization cannot replace
it with an arbitrary earlier cutoff. The three hours are elapsed time across
clock changes. The final gate checks the reported end against the actual clock.

Complete the fields below from actual evidence, then run before final accounting:

```sh
python scripts/audit_execution_gate.py check research/audit-runs/<run_id> --receipt research/audit-runs/<run_id>/receipt-final.json --queue-out data/audit_execution_queue.json
```

The gate writes `execution-validation.json`. Invalid accounting returns nonzero
and cannot replace the durable queue. Save the invalid/current checkpoint and
all unresolved work in the run directory; fix permitted missing work now or
report the precise failure. Valid accounting can still report clinically
INCOMPLETE. Independently verified corrections may publish with an honest
INCOMPLETE receipt; never forge a PASS to authorize publication. Run the existing
strict receipt and gap-review validators as well. This new contract is required
for future actual daily runs; do not retrofit or overwrite earlier snapshots.

## Interim checkpoints

```sh
python scripts/audit_execution_gate.py preview research/audit-runs/<run_id> --receipt research/audit-runs/<run_id>/receipt-working.json
python scripts/audit_checkpoint.py save research/audit-runs/<run_id> segment-<unique> --stage sources --report <russian-progress.md> --receipt receipt-working.json
python scripts/audit_checkpoint.py verify research/audit-runs/<run_id>/segment-<unique>
```

After a working receipt exists, preserve `execution-preview.json` with each
checkpoint. The preview separates unfinished source/issue decisions from evidence
errors in claims already recorded. It does not use or set an end time, claims no
final PASS, and cannot update the durable queue. If it fails, include the actual
error and correct it within the active audit; today's unfinished work is not an
error by itself. Finish with the full `check` and strict validators above.

A row in the daily deadline ledger establishes that the record was counted,
not that its deadline was reviewed. Read `deadline_available_remaining`
alongside `available_remaining`. Incomplete daily checks explicitly marked
`no_canonical_date_current_check_incomplete` or `executor_unfinished` prevent
`completed_available_work`. An uncertain date or restricted route does not
by itself establish that a permitted next step is available.

Use `--stage initialized` without a receipt for the first checkpoint.
Repeat `--artifact` for the small, current ledgers or evidence needed to
recover the segment. Artifacts must be inside that run directory and must
contain no credentials or raw third-party browser session tokens. The
manifest hashes the copied artifacts and report; a manifest with an invalid
digest cannot be used for the handoff. A verified checkpoint remains
INCOMPLETE and never replaces the durable queue. Publish it and confirm its
remote existence before relying on it. A remote checkpoint is a report-delivery
fallback, not permission to turn historical evidence into today's visits.

### Lossless checkpoint storage and retention (2026-12-19)

Intermediate checkpoints written by `audit_checkpoint.py save` reference
byte-identical named working JSON ledgers from the current committed journal
predecessor rather than copying them again. Changed JSON stays native text:
Git's delta compression is more space-efficient than separate ZIP bundles.
The manifest still hashes every logical file's original exact bytes.
A direct reference is flattened to its original physical file in the same
run, whose bytes and Git blob ID must match the fresh parent; never follow
recursive reference chains. Without a committed predecessor the new checkpoint
is self-contained. Reports, source evidence and terminal checkpoints containing
`execution-validation.json` stay ordinary files. No change to coverage or
dates. A failed reconstruction blocks verification.

Use `python scripts/audit_checkpoint.py publish-plan SEGMENT` to obtain every
physical file's byte length, SHA-256 and exact Git blob ID, plus the parent
file dependencies. Stage the verified physical segment explicitly
(`git add -f -- SEGMENT`, because required .log files can be ignored by Git)
or transfer every planned blob through the connector. Compare the complete
plan with the candidate tree and actual remote commit, including .log files.
Check that every referenced file exists with its exact blob ID in the fresh remote
parent. Publish the new segment, journal and actual new source evidence in the
same CAS. Never recreate an omitted logical ledger by hand. Do not use `--raw`
to avoid normal deduplication; it is a self-contained compatibility option if
a technical blocker requires it, and that blocker must be recorded.

Read a referenced logical ledger with:
```sh
python scripts/audit_checkpoint.py extract research/audit-runs/<run_id>/segment-<id> execution-review.json --output /tmp/unique-review.json
```
Use an output outside the immutable segment; `verify`, recovery, preview,
continuation and the credential scanner understand exact references.

The weekly full-integrity workflow records `python scripts/audit_storage_report.py --verify`.
The read-only report distinguishes current tree bytes, unique uncompressed
blob bytes, old legacy manifests, missing files, digest mismatches and
retention candidates. It does not conflate a historical storage failure
with a current execution result. For retention, keep all reports, unique
clinical evidence, current data dependencies, active or incomplete runs,
unverified terminal runs and all snapshots for at least 14 days after
confirmed terminal completion. Older candidates require full hash validation;
a candidate is not deletion authorization. Export only an eligible run:
```sh
python scripts/audit_storage_report.py --export-run <run_id> --output /external/staging/<run_id>.tar.gz
```
Export verifies every file and retains its original Git blob ID, SHA-256,
journal and source commit. Local export is not independent remote storage.
Before ever removing a path from main, independently store and read back its
archive, prove all current and historical references resolve, verify recovery
and validate the new main by non-force CAS. No automatic deletion or history
rewrite; a storage destination and verified migration are separate requirements.
Preserve legacy originals and all invalid evidence for investigation.

## Current source decisions

`source_reviews` must cover every frozen `source_id` exactly once. Each row has:

| Field | Meaning |
|---|---|
| `source_id`, `reviewed_at` | Actual decision identity and timezone-aware time within this run |
| `finding`, `evidence_refs` | Individual substantive finding and nonempty local saved evidence paths |
| `remaining_available_steps` | Explicit list, including an empty list only if none remain |
| `completion_basis` | Why available reconciliation is complete, distinct from sufficiency |
| `current_official_content`, `roster_complete` | True only after reviewing the actual current official roster |
| `protocols`, `catalog_comparison` | Current enumerated identities and individual catalog dispositions; an empty roster must be explicitly evidenced |
| `roster_evidence_refs` | Current retrieved roster artifacts from actual receipt attempts; restriction reviews are not visits |
| `change_reviews` | One `{document, current_evidence, finding, catalog_impact}` for every changed compared page. Use the same exact document URL in the receipt comparison and review when pages share an evidence file. |

Sufficiency is derived from these CURRENT fields, never yesterday's sufficient
flag. A previous partial source may become sufficient. A previous complete
source may become partial. One equal page cannot mask an unexamined changed
page. The receipt's per-source `content_sufficient` and total must agree with
the derivation. Paths refer to nonempty saved files relative to the repo (or
resolved local paths); bare URLs/prose are not saved evidence.

Each roster evidence path must identify an actual current successful retrieval
with a captured digest. For a native request record the 2xx HTTP status. For a
rendered official Web page record `method: web_open` and
`web_result: usable_primary_content` with the extraction digest. Exact access
holds, failed requests, access challenges and search snippets cannot establish a
roster.

Discovery/news/pipeline pages need actual link/lead reconciliation, not an
invented clinical roster. Their available processing can finish while clinical
roster sufficiency remains false. For restrictions record the exact prior
artifact and scope; do not invent a fresh visit, HTTP403 or institution-wide ban.

Before direct opens in either shell or Web, including URLs selected from search
results and redirect targets, run `python scripts/audit_route_preflight.py URL …`.
Do not open rows that report `do_not_request`; retain the original evidence
and date. A search result alone is not a direct visit, and an all-clear result
only checks the saved URL ledger: it does not override a current approval denial,
access challenge or the audit's scope restrictions.

Check native response envelopes before reading them as source evidence. An
Imperva access challenge can return HTTP 200 and a SiteGround CAPTCHA interstitial
can return HTTP 202. Record the denial on that exact route and never count it as a current protocol. For a saved
body use `python scripts/audit_route_preflight.py --http-status STATUS
--response-body FILE`; the check does not request the page again.

Save each actual response with an attempt-specific filename, even when different
routes redirect to the same URL. Check the captured bytes against their recorded
digest (`--expected-sha256 HASH`); a mismatch only proves that the stored bytes
cannot support that attempt. Preserve the transport receipt and leave its
clinical evidence gap open rather than reusing a different response.

New runs also freeze `source_routes_at_start` for the configured master and
fallbacks; added/current routes are included too. For insufficient sources each
configured URL must have a real current direct request with a saved response or
error, or a separate `withheld_routes` entry with `url`, `restriction_url`,
`origin`, and `observed_at` matching an evidenced exact saved prohibition.
No clinical request is authorized by a missing route if a prohibition applies.
Preserve search results as discovery evidence, never as HTTP status or attempts.
Use explicit native request methods (e.g. shell_curl) or web_open for a direct
Web open; usable Web content requires web_result=usable_primary_content.
All actual attempts, including unsuccessful ones, must finish inside the
logical execution interval. Update ended_at only after real work concludes.
For a completed insufficient source link the individually validated gap review
via `gap_review_ref`; its evidence must enumerate actual attempted URLs and
withheld URLs, and its completion decision must justify available reconciliation.
The gate exposes unaccounted routes in `missing_official_routes` and rejects
a completed source with any unaccounted configured route. A restriction is
neither a visit nor clinical sufficiency. Never use this accounting as a reason
to reopen a prohibited route.

Newly verified sources may be declared in `added_source_ids`. Each must exist in
the actual current inventory and receive the same complete current decision and
receipt accounting. Every frozen source remains mandatory; undeclared additions,
missing original IDs and rewriting the baseline are not permitted.

For new starts, `init` freezes each source's original `last_checked` and
`last_checked_at`. Copy those to `previous_last_checked` and
`previous_last_checked_at` in each receipt. Both are null for a newly
discovered source. The gate rejects dates taken from a checkpoint of the
same run; no request changes either of the recorded starting values.
For each opened source, persist the current receipt's sufficiency and processing
decisions with the same run ID and dates. The strict validator checks the saved
values on receipts with `verify_persisted_source_decisions: true`; use it on new
runs. This does not make prior decisions evidence for a later run.

## Owner policy resolutions — 2026-11-03

Apply `data/audit_owner_policy.json` and the November3 algorithm section. `POLICY_RESOLVED` is a separate terminal state for the owner-approved exact AVMA closure or study-end date interpretation. It does not assert a full protocol/independent-case review. Save `resolved_scope`, `policy_resolution` with rule, primary evidence references and exact identity comparison, `previous_verified`, and `full_protocol_review_complete=false`. AVMA closure requires the same persisted VCT/status and a nonmatchable canonical record; date interpretation requires the persisted primary-derived `recruitment_end` and source basis. Keep original clinical/evidence dates. Unrelated funding/eligibility/site questions remain pending. The gate reports policy resolutions separately and still seeds a new full review when the unchanged clinical date reaches28days. Ordinary `RESOLVED` retains every existing five-fact/case requirement.

## Decision routing — 2026-12-16

New runs freeze data/audit_owner_policy.json triage in issue_triage. Older snapshots retain their original contract. This section takes precedence over blanket escalation. All durable issue requirements below still apply.

For BLOCKED and OWNER_DECISION include gap_type (funding, eligibility, sites, recruitment, identity, source_access, contacts, editorial), remaining_available_steps=[] after actual follow-up, and the applicable topic from the frozen rules. A scoped conflict on a still-public record needs hold.species or hold.site identifying the excluded species or named site. Keep other verified access. Record genuinely unfinished permitted work as OPEN_AVAILABLE.

For BLOCKED include restriction_or_unpublished_evidence_refs. When first blocked, due, or triggered by new_primary_signal or deadline_crossed include deep_review_refs pointing to fresh evidence within evidence_refs. Use a new saved decision that explains any continuing exact prohibition without repeating a prohibited request. Daily review alone cannot move the seven-day recheck forward. Preserve prior dates, all mandatory visits and the independent 28-day cycle.

For OWNER_DECISION supply owner_choice with kind (medical, editorial, status or duplicate), two distinct options, impact and why_policy_insufficient. A settled question also needs material_change and new_evidence_refs within evidence_refs. A different question for the same record needs a distinct topic and distinct_scope. Reusing a factual rule with no choice routes the question to BLOCKED only with proof, otherwise validation fails. Use the validated issue_states, owner_questions and blocked_by_gap for reporting. Raw historical decisions are retained. A routing change never closes a protocol.

## Durable trial issues

For snapshots with `standing_conflicts` (2026-12-17), use `fee_display` for
same-service fee conflicts and `weight_boundary_conflict` for equality alone
at the same weight threshold. Apply the scope in the frozen rules. Keep the
underlying fact OPEN_AVAILABLE while a permitted step remains, then BLOCKED
with proof and the normal recheck. Repeating a settled choice requires
material new evidence. Other conflicts remain separate. Historical snapshots
retain their own routing.

Each baseline issue needs one `issue_updates` row, preserving `issue_id`,
`trial_id`, `kind`. Newly found issues must also be added. Kinds are
`full_protocol`, `independent_selection` and `protocol_identity`; source questions and dates retain
their separate existing ledgers. Each update records actual `reviewed_at`,
`finding`, `evidence_refs` and one state:

| State | Required evidence |
|---|---|
| `RESOLVED` | Full protocol `facts_checked`: identity, recruitment_sites, eligibility, funding, contacts; independent review `cases_checked`: positive, negative, unknown; protocol identity `identity_review`: `canonical_ids`, `comparison`, `decision`, `primary_evidence_refs` |
| `OPEN_AVAILABLE` | Concrete remaining question and next permitted action; do it within the run |
| `BLOCKED` | Question, next action and `restriction_or_unpublished_evidence_refs` establishing the exact gap |
| `DEFERRED` | Question, next action, explicit future timezone-aware `recheck_after` and `deferral_basis`; never defer a crossed deadline or new primary signal |
| `POLICY_RESOLVED` | Exact approved status/date scope applied and validated; not a new full clinical review |
| `OWNER_DECISION` | Exact unresolved medical/editorial/status decision, with existing evidence and next action; no invented consent |

Do not copy the queue and change its date. An unchanged blocker may retain its
original primary evidence, but today's decision must identify why no permitted
step is due/available. Update canonical verified/funding dates only after a real
completed full review of those facts, and update independent cases separately.
Source visits, text scans, generated tests and queue accounting do not do this.
Persist unresolved AND resolved issue identities; totals derive from actual rows.

## Discovery and deadlines

### Persistent discovery history — owner-approved 2026-12-30

Keep both daily world-wide passes, every official master/fallback visit, the
registry/roster intake and all independent current-protocol/deadline checks.
Never discard a result just because its publication is old: an old/undated
live official page or a new recruitment signal warrants current reconciliation.

New initialization freezes `discovery_history`, an index of exact previous
daily journal-selected review ledgers with their original capture dates and
verified ledger digests. The underlying immutable checkpoint ledgers are the
durable store; no full historical checkout, new clinical visit or new
publication date is implied. Unavailable/corrupt prior ledgers are explicitly
reported, not used to justify an exclusion. Earlier incomplete audits may
contain individually adjudicated documents, but do not become COMPLETE.

After **each** new search batch and before creating a deep-review queue, put
the selected URLs in the working review (or a separate JSON list of URLs/lead
rows) and run:

```sh
python scripts/audit_discovery_history.py <attempt-workspace> --review <current-review-or-urls.json> --out <attempt-workspace>/discovery-history-comparison.json
```

Use the output's exact prior identities, decisions, original evidence and
later pending rows to avoid reopening the same settled archival document.
A separate manual archival cleanup may pre-compare fixed documents without
starting a daily audit or editing its frozen checkpoint. The digest-bound
`data/audit_discovery_manual_history.json` index is frozen as advisory
`manual_reviews`; original daily ledger decisions/dates remain authoritative.
The CLI reports `manual_archive_triage` and, only with a complete current
review (not a URL-only list), an optional `prepared_historical_reuse` row.
Use that row as-is only after checking the current hit has no changed meaning
or new signal. It passes the same archival gate, requires the exact URL and
title, original prior decision, all intervening pending history matching the
manual comparison, today's saved query evidence and no mandatory route.
If absent, consult the manual comparison, reconcile any new evidence or
keep the gap visible. Manual triage never counts as an official visit,
enrollment decision, a daily run, or a refreshed clinical date.

Prioritize new or changed recruiting signals for immediate primary review and
independently verified publication, irrespective of geography. Reuse of an
old decision never establishes current enrollment, updates clinical/source
verification dates, or bypasses a required configured route or public protocol.
Never reuse `SOURCE_INDEX_REVIEWED` as today's roster.

The separate `HISTORICAL_REUSED` lead disposition applies only to an exact
previously adjudicated **archival document**, not a live status claim:
published paper, dated news, past event, conference abstract or fixed results
report. The prior decision must be NOT_TREATMENT, CLOSED_CONFIRMED,
DUPLICATE or VERIFIED_EXISTING, with no unfinished steps, original evidence
and (for known protocol identities) exact valid canonical IDs. Compare the
current saved hit against the historical document and its evidence, explicitly
document no new signal, and preserve the old date. Do not claim a visit.
Set `reason`, `title` where supplied, `evidence_refs` including today's
saved query response containing the exact URL, `unperformed_steps: []`,
and `historical_reuse`:

- `prior_review_ref`, `prior_disposition`, `prior_captured_at` from the
  frozen comparison;
- `document_kind`, `document_identity`, `comparison` with concrete
  publication/cohort/document details; `scope: historical_document_only`,
  `current_visit: false`, `new_primary_signal: false`;
- if later generic PENDING_EVIDENCE rows exist, list their exact
  `intervening_review_refs` and explain `intervening_comparison` using
  their retained evidence. Never bypass a later blocked or materially new
  signal. A changed search title or different primary URL requires fresh review.

A repeated URL whose old decision is not safely reusable (such as a live
institutional index, changed document, new cohort, new primary evidence,
crossed deadline or unresolved ambiguity) is reviewed with existing rules,
and a decided row records the specific `history_recheck_reason`. Pending
work remains visible. No history-based auto-exclusion from age, a search
snippet, a hostname or a shared URL. In new runs the gate validates
historical replay against the frozen exact ledger and current query evidence,
rejects unreasoned repeated settled decisions, protects current required
routes, and reports `historical_discovery_reused` separately from current
visits and new/updated records. Old frozen baselines keep their original
validation behavior; do not retrofit an in-progress or historical run.


`discovery_queries`: `{region, pass, country, language, query, evidence_refs}`.
Use the 12 region keys and `current_undated` / `recent_seven_days` in the script.
Separate country/language searches instead of concatenating many languages into
one query. Plan the actual country frontier, inspect returned official links,
expand regions with weak results and record missing countries/languages. Two
queries per region is not a completeness rule or a permitted stopping quota.

`discovered_urls` contains all returned candidate/index URLs selected for
examination; retain the complete search responses so exclusions are auditable.
Every URL gets exactly one `leads` row with `url`, `disposition`, `reason`,
`evidence_refs`. Treatment candidates identify `primary_url`; if unavailable,
PENDING_EVIDENCE/BLOCKED must state `missing_primary_reason`. Use:
ADDED / VERIFIED_EXISTING / DUPLICATE / CLOSED_CONFIRMED / NOT_TREATMENT /
PENDING_EVIDENCE / BLOCKED / SOURCE_INDEX_REVIEWED / HISTORICAL_REUSED (only under the constraints above). Existing-source-only labels
are rejected. ADDED/VERIFIED_EXISTING/DUPLICATE require exact `canonical_ids`
and `identity_comparison` by protocol/cohort/intervention/disease/sites, not
hostname. SOURCE_INDEX_REVIEWED requires actual `protocol_links_examined`;
an index is not itself a duplicate study. Add secondary source signals only as
leads until protocol-level evidence resolves them. Preserve full multicenter
rosters. Unprocessed permitted lead work belongs in `unperformed_steps`.

`deadline_review_ref` points to the existing per-record daily deadline ledger;
its rows must cover every frozen canonical `record_id` exactly once. Continue
the full deadline semantics/extension/PDF/local-time rules in the main algorithm;
this gate checks accounting, not semantic correctness of date extraction.

## Why execution stopped

Record `ended_at` and `stop: {reason, detail, evidence_refs}`. Allowed reasons:

- `completed_available_work`: no available source/issue/lead steps remain.
- `time_limit`: record `deadline`; actual end must reach the real planned limit.
- `runtime_failure`: save actual failure evidence; list the unperformed work.

The morning research limit is 06:00 America/New_York; an off-schedule run has
180 minutes from actual start. A declared arbitrary earlier deadline cannot
shorten it. New owned attempts have a separate 30-minute validation/publication
window after the research cutoff. The gate validates clinical request/review
timestamps against the research cutoff, never the publication deadline.
`time_limit` still requires the actual cutoff to be reached and never gives
execution PASS. No new clinical requests during finalization.
Nothing requires idle waiting when only documented external gaps remain. A
failure/time boundary is honest INCOMPLETE, not clinical completion. Record
source sufficient/total, issue before/resolved/remaining and available work,
discovery candidate decisions and clinical completion separately. Gate PASS
does not prove exhaustive world coverage or medically correct adjudication.

## Daily recovery journal

The scheduled primary and its recovery task use the same per-day journal on
`main` at `research/audit-control/YYYY-MM-DD.json` (America/New_York). Manual
audits and the oncology care audit do not update this journal. The primary role
uses the existing 06:00 research deadline. A recovery attempt has 180 minutes
from its actual confirmed claim. The 30-minute finalization window for newly
claimed attempts ends at 06:30 or claim + 210 minutes, respectively.
Lease renewal remains 35 minutes, capped at the finalization deadline, and
must remain continuous. Existing historical claims and snapshots retain
their original boundaries. At most three owned attempts are recorded for a day.

### Disk-safe startup (before any clinical request)

A full checkout of historical daily audit snapshots is not necessary and may
exhaust the executor disk. A shallow clone alone still downloads all current
tree blobs, including archives. Check actual shell, Python, Git and free disk
space before any checkout. TLS must remain verified. First test normal Git
access; if the executor's normal trust store fails with a certificate error,
use the readable executor-provided trusted CA bundle (in the managed Work
executor, `/opt/codex/browser-runtime/acs-proxy-ca-bundle.pem` when present).
Respect an explicitly configured trusted CA; do not disable TLS verification,
download an untrusted certificate, or change global Git configuration.

For a new checkout, use a shallow **partial** no-checkout clone. Example for
the managed executor after a confirmed default-CA error:

```sh
pwd; git --version; python --version; df -h .
url=https://github.com/jdizhur-rgb/vet-trial-matcher.git
ca=/opt/codex/browser-runtime/acs-proxy-ca-bundle.pem
test -r "$ca" || exit 1
git -c http.sslCAInfo="$ca" ls-remote "$url" refs/heads/main || exit 1
git -c http.sslCAInfo="$ca" clone --depth=1 --filter=blob:none --no-checkout "$url" repo || exit 1
cd repo || exit 1
git config --local http.sslCAInfo "$ca"
git sparse-checkout set --cone scripts data docs seo pages .github .streamlit .devcontainer research/audit-control
git checkout main
```

When normal verified Git access works, omit the custom CA options. Persist the
chosen trusted CA locally before any lazy blob fetch. Verify the clone is
partial (`git config --get remote.origin.promisor` and
`git config --get remote.origin.partialclonefilter`); if filtering is not
supported, stop rather than silently download the archive. In an existing
clean checkout without unpublished work, use the same sparse directories, fetch
fresh main with `git fetch --depth=1 --filter=blob:none origin main`, and
safely synchronize with the fetched head. If a previous clone is incomplete
or locked, use a fresh unique directory instead of deleting the old workspace.
Never delete a different executor's workspace or rewrite Git history. Compare
local HEAD with `git ls-remote origin refs/heads/main` and read the required
project instructions. Run `python scripts/audit_recovery.py status`. On RESUME,
verify the exact referenced checkpoint with `python scripts/audit_checkpoint.py
verify <checkpoint-directory>` before claim; the sparse reader can retrieve
only the necessary blobs without expanding the audit archive. If startup or
snapshot verification fails before claim, report the actual failure and
last remote checkpoint; do not consume an owned attempt. After an owned claim, add the exact logical
run directory with `git sparse-checkout add research/audit-runs/<run_id>`.
Historical committed files needed by checkpoint/queue/evidence validation can
be read directly from their tracked HEAD blobs when excluded by sparse checkout;
local missing or modified artifacts are not rescued. For manual review inspect
the exact historical file with `git show HEAD:<path>`. For mandatory matcher
build checks, include the historical nondaily/nonmanual regression fixtures:

```sh
git ls-tree -d --name-only HEAD:research/audit-runs | grep -vE '^(daily-|manual-)' | sed 's#^#research/audit-runs/#' | git sparse-checkout add --stdin
python scripts/audit_matcher_checks.py
```

Do not omit any clinical or validation step due to sparse checkout. Do not
remove old evidence files to save local disk.

1. Run the shell preflight and read fresh `main`. Generate a unique attempt
   owner with `python -c 'from uuid import uuid4; print(uuid4().hex)'`. From that
   snapshot run `python scripts/audit_recovery.py claim scheduled OWNER` in the
   primary or `claim recovery OWNER` in the recovery task. `status` is read-only.
   An active lease or completed audit suppresses duplicate work only for a
   separate monitoring invocation. Retain the UUID of a claim confirmed
   remotely in private local execution state (outside the committed tree).
   An executor already holding that claim must use
   `status --owner OWN_RETAINED_UUID` on fresh main, including when a repeated
   schedule/status message arrives in the same execution. `CONTINUE` means
   keep doing available work and renew/checkpoint; it is never a reason to
   return a silent monitoring result. `LOST_OWNERSHIP` means stop that executor
   without publication or reclaim; only an independent recovery invocation
   may evaluate a new claim. Never copy an owner from the remote journal or
   use it to impersonate another worker. A blank/unknown local owner uses
   ordinary read-only status. On `EXHAUSTED`, report the attempts, latest
   verification and remaining work. The claim CLI independently validates
   the exact RESUME snapshot and restore inputs before mutating the journal;
   an unreadable/corrupt snapshot must not consume an attempt.
2. Publish the generated journal by using the exact main head you read as the
   sole parent of the commit, then updating main with a non-force fast-forward
   compare-and-swap. Never rebase a stale journal or reuse an earlier claim.
   If main moves, fetch fresh main and rerun the operation with current data.
   Confirm remote readback of the owner and journal before starting. Normal
   writes to main are allowed to compete. A conflict with another owner means
   stop work on this audit. The connector can publish blobs, one tree, one
   commit and a non-force branch update when shell push is unavailable.
   For every file in a connector publication, calculate the expected blob ID
   with `git hash-object --no-filters -- PATH` on the validated local file.
   Transport exact bytes. For large files, read byte chunks whose output fits
   the tool limit and verify each returned chunk's length before joining them.
   Treat any truncation marker or length mismatch as a failed transfer.
   Compare every uploaded blob ID to its expected local ID before building the
   tree. Reference only those verified blob IDs from the candidate tree and
   check the candidate commit before moving main. After the update, read back
   the published commit and the changed file blob IDs. An accepted upload or
   a local validation pass alone does not establish a valid publication.
3. `START` or `RESTART`: use the returned run_id. Initialize via the execution
   gate, with `--scheduled` only for the primary. Use the verified previous
   audit plan as context without importing earlier days' visits. Save the
   initial checkpoint before research. `RESUME`: run
   `python scripts/audit_recovery.py restore OWNER` on fresh main. It checks all
   hashes and restores the same run's baseline, review and working receipt,
   if present, into the returned attempt workspace. Keep the original
   start time, source dates, review times, actual attempts and evidence
   references. Inspect saved artifacts and the restored execution preview.
   Continue outstanding work, retrieving only missing or unusable evidence.
   The receipt, evidence refs, and working review must still pass the same
   validators. Apply available late updates only if actually evidenced.
4. Record the next stage immediately and save after every finished block and
   at least every 15 minutes. Include the current working receipt, preview,
   and small changed supporting ledgers. Evidence paths must resolve from a
   fresh checkout, by saving required files with the segment or committing
   the referenced evidence files. Save with `audit_checkpoint.py save` using
   `--workdir <attempt-workspace>` on a recovered run. The segment itself is
   always a direct child of the logical run directory. In the same remote
   commit publish the verified segment and the journal generated by
   `python scripts/audit_recovery.py record OWNER STAGE --checkpoint PATH`.
   The stages are initialized, sources, discovery, clinical, validation and
   publication. Renew the 35-minute lease with `record OWNER STAGE` if a block
   takes longer. A heartbeat never advances a checkpoint. After the research
   cutoff the owned status reports `FINALIZATION_ONLY`; renew via validation
   or publication, never sources/discovery/clinical. Before publishing
   catalog or queue changes, verify current ownership and commit against
   the same head. Lease expiry allows a recovery to claim the audit and
   records the predecessor as interrupted, with the last observed stage.
5. Run final checks, strict receipt/gap validations, test and publish approved
   data changes and verify production as usual. Run the Python execution gate
   against the attempt workspace when recovering. Save the finalized gate report and Russian report in a verified
   validation/publication segment with the final receipt, then run
   `record OWNER complete --checkpoint SEGMENT/checkpoint.json --report SEGMENT/report.md`.
   Publish the segment and terminal journal in the same non-force CAS commit;
   verify the remote report path and hash. Never publish a finalized checkpoint
   as the only resumable state before marking completion. Keep the prior
   resumable checkpoint until the terminal commit is accepted. `COMPLETE` requires the execution gate's final execution
   PASS. Keep external gaps visible. For a real failure or exhausted time
   use `record OWNER stopped --reason "actual error or time limit"`, preserving
   the latest resumable pre-final checkpoint. If a final incomplete report is
   available, include the final incomplete gate as separate supporting
   evidence and preserve the resumable working review/preview. For new claims,
   the STOPPED journal links the verified resumable segment's report
   (`--checkpoint SEGMENT/checkpoint.json --report SEGMENT/report.md` in the
   same CAS), or defaults to the existing verified segment report when no new
   snapshot exists. A separate attempt report is allowed only if no checkpoint
   exists. Never publish a finalized review as the resumable pointer. Even
   STOPPED requires a still-valid lease; otherwise stop without publication.
   Before the research cutoff, a new claim's STOPPED requires
   `--failure-evidence research/audit-runs/RUN/attempt-OWNER/failure.log` (or
   other actual saved runtime/validation evidence in that workspace). Publish
   the exact failure bytes in the same CAS and verify the journal digest. A
   successful preflight/preview or elapsed arbitrary local budget is not an error.
   This does not mark the audit complete. If the executor disappears
   before this write, the last lease and stage remain durable. A missing
   journal at the first recovery check means the primary left no verified
   start. It does not establish an infrastructure root cause.


## Fresh discovery priority (2026-12-31; ordering only)

Do not serialize global discovery after the entire source inventory or inherited
unresolved backlog. Immediately after initialization/restore and checkpoint,
interleave both daily global passes (all 12 regions and languages), exact
current recruiting signals, mandatory official routes/rosters, deadline checks
and due current protocol reviews. Screen each fresh search batch for exact new,
changed or undated current signals before processing accumulated archival leads;
apply the frozen history rules before repeating a settled archival decision.
The preview's `discovery_work_priority` separates explicitly inherited
unreviewed pending leads from current/uncategorized pending leads. It is only
an ordering aid: screen inherited URLs too for new or changed signals, and
promote them with the actual evidence. Neither a search hit nor this grouping
establishes a visit or a clinical decision. Retain all outstanding actions,
including inherited leads, missing_official_routes and deadline work. Do not
alter frozen evidence, reduce scope or mark any work completed because it was
deprioritized. If the deadline arrives, report both pending groups and the
other exact outstanding work. The completion gate and terminal CAS are
unchanged.


## Research cutoff, recovery efficiency and shared-work accounting (2027-01-02)

This section supersedes older finalization reserves and repeated startup
routines. No clinical requirement or access restriction is relaxed.

- Use the research window for actual available work. In an owned recovery,
  verify the exact snapshot before claim. After remote claim confirmation,
  restore once, run the current preview with `--compact`, and promptly
  continue the first outstanding permitted clinical/discovery block. A new
  independent invocation has no live owner token from the preceding stopped
  invocation: start with ordinary status. Repeated messages *within* the
  still-running owned invocation use its own retained UUID. Retire that local
  token after confirmed terminal CAS or LOST_OWNERSHIP; never use it for a new
  claim. No restart/reclaim by the losing executor. A separate invocation may
  still evaluate RESUME under the three-attempt limit.
- Do not spend a recovery window repeating full matcher builds, all regression
  tests, or restore/preview cycles against unchanged input. Initial shell,
  sparse checkout, exact snapshot verification and current preview remain
  mandatory. Diagnose any concrete startup failure; run full preflight and
  mandatory historical regression fixtures for final validation or when making
  verified changes that need them. A technical-only heartbeat does not warrant
  a new large checkpoint if the working evidence is unchanged. Save actual
  progress and renew at least every 15 minutes; do not stop early merely after
  a technical preflight. A real executor/runtime failure requires its evidence.
- Keep all 24 region/pass combinations and country/language expansion. Before
  issuing another broad query, screen the prior batch, prioritize new/changed
  recruitment signals, link exact repeat URLs to their existing lead/issue,
  append their evidence, and distinguish source-roster pages from individual
  treatment protocols. Do not enqueue an additional request simply because the
  same URL appeared in another search. The per-batch history comparison's
  `shared_exact_routes` links exact inventory URLs before building the queue;
  consult it even when there is no historical decision. Preserve complete search responses and
  all selected lead decisions. Check publications for new clinical/access
  signals; own-site pages direct you to original evidence rather than providing
  primary confirmation. Neither hostname nor publication age settles a lead.
- The preview's `shared_discovery_work.shared_exact_routes` explicitly links
  pending lead URLs to configured source identities; use any listed saved
  current attempts only after inspecting their actual content and adequacy.
  Where permitted, acquire/review the same exact URL once and use the saved
  evidence in both independent source and lead reconciliation. Do not count a
  search hit, redirect, host match or prior day's receipt as today's visit.
  Unperformed steps remain in the gate until each independent decision is
  supported. The shared count is an ordering/work-planning metric, not a
  reduction in the number of clinical obligations. Always inspect
  `missing_official_routes` and `deadline_available_remaining`.
- For new owned attempts every checkpoint with a receipt includes the exact
  current `execution-preview.json` or terminal `execution-validation.json`
  as an artifact. The CLI binds this output to the SHA-256 of the baseline,
  review and receipt. Use `--compact` to print counts plus the artifact path,
  not the huge ledgers. Save with `--artifact execution-preview.json` (or
  `--artifact execution-validation.json` for verified COMPLETE). Checkpoint
  save generates the Russian accounting section automatically and verification
  rejects mismatched input hashes, metrics or report. Do not hand-copy numeric
  totals into prose; use the generated numbers, distinguish evidence gaps from
  executor-unfinished work, and describe findings, blockers and next decisions.
  The full exact queues remain saved. If preview fails retain errors; never
  claim completion. Historical checkpoint bytes are not changed.
- Before publishing use the segment's publish-plan and the fresh sole parent;
  after non-force CAS, synchronize a separate clean readback checkout to the
  actual accepted remote head (do not overwrite unpublished work). Run
  `python scripts/audit_recovery.py verify-publication OWNER --commit COMMIT --parent PARENT`.
  It validates journal, sole parent, every planned physical blob and parent
  dependency, actual report and current remote main. A moved head requires
  fresh inspection, not another stale write. Use the verified report path in
  delivery, ideally pinned to the accepted commit. The prior resumable
  checkpoint remains authoritative if terminal CAS is not confirmed.
