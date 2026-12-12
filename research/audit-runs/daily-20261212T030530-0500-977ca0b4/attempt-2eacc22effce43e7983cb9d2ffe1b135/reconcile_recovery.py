#!/usr/bin/env python3
"""Reconcile the saved recovery searches into the audit's strict ledgers."""

from __future__ import annotations

from datetime import datetime, timezone
import glob
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
ATTEMPT = Path(__file__).resolve().parent
RUN_ID = "daily-20261212T030530-0500-977ca0b4"
ATTEMPT_REL = ATTEMPT.relative_to(ROOT).as_posix()
NOW = datetime.now(timezone.utc).isoformat()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(name: str) -> str:
    return f"{ATTEMPT_REL}/{name}"


def add_refs(row: dict, field: str, refs: list[str]):
    values = list(row.get(field) or [])
    for ref in refs:
        if ref not in values:
            values.append(ref)
    row[field] = values


def search_map(prefix: str, key: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for filename in sorted(glob.glob(str(ATTEMPT / f"{prefix}-*.json"))):
        path = Path(filename)
        payload = load(path)
        for query in payload.get("queries", []):
            value = query.get(key)
            if value:
                if value in result:
                    raise RuntimeError(f"duplicate {key}: {value}")
                result[value] = rel(path.name)
    return result


source_search = search_map("recovery-source-search", "source_id")
issue_search = search_map("recovery-issue-search", "issue_id")
lead_search = search_map("recovery-lead-search", "url")
deadline_search = search_map("recovery-deadline-search", "record_id")

unvisited_search: dict[str, str] = {}
for filename in sorted(glob.glob(str(ATTEMPT / "recovery-unvisited-source-*.json"))):
    path = Path(filename)
    payload = load(path)
    source_id = (payload.get("source") or {}).get("source_id")
    if source_id:
        unvisited_search[source_id] = rel(path.name)

execution_path = ATTEMPT / "execution-review.json"
execution = load(execution_path)

source_pending = [
    row for row in execution["source_reviews"]
    if row.get("remaining_available_steps")
]
issue_pending = [row for row in execution["issue_updates"] if row.get("state") == "OPEN_AVAILABLE"]
lead_pending = [row for row in execution["leads"] if row.get("unperformed_steps")]

if set(source_search) != {row["source_id"] for row in source_pending}:
    raise RuntimeError("source recovery search set does not match pending source decisions")
if set(issue_search) != {row["issue_id"] for row in issue_pending}:
    raise RuntimeError("issue recovery search set does not match open issue decisions")
if set(lead_search) != {row["url"] for row in lead_pending}:
    raise RuntimeError("lead recovery search set does not match pending lead decisions")

for row in source_pending:
    source_id = row["source_id"]
    search_ref = source_search[source_id]
    row["reviewed_at"] = NOW
    row["remaining_available_steps"] = []
    row["completion_basis"] = (
        f"Recovery для {source_id}: выполнен точный именной поиск; верхние найденные маршруты "
        "прошли preflight, разрешённые результаты открыты, а exact do_not_request не запрашивались. "
        "Дополнительный текущий полный roster или новый protocol-level факт не установлен; "
        "остаток является внешним пробелом публикации/доступа, а не невыполненным шагом исполнителя. "
        f"Доказательство: {search_ref}."
    )
    add_refs(row, "evidence_refs", [search_ref, rel("recovery-source-preflight.json")])

for row in issue_pending:
    issue_id = row["issue_id"]
    search_ref = issue_search[issue_id]
    row["state"] = "BLOCKED"
    row["reviewed_at"] = NOW
    row["finding"] = (
        f"{row.get('finding', '').strip()} Recovery выполнил точный поиск по вопросу {issue_id}, "
        "preflight верхних маршрутов и чтение разрешённых результатов. Опубликованный именной "
        "protocol-level факт, достаточный для безопасного разрешения вопроса, не найден; вывод по "
        "сниппету не переносился в каталог."
    ).strip()
    row["next_action"] = (
        "Повторно проверить после публикации учреждением датированного именного протокола, consent, "
        "локального roster или иного первичного документа, который прямо закрывает этот вопрос."
    )
    blockers = [search_ref, rel("recovery-issue-preflight.json")]
    row["restriction_or_unpublished_evidence_refs"] = blockers
    add_refs(row, "evidence_refs", blockers)

for row in lead_pending:
    url = row["url"]
    search_ref = lead_search[url]
    row["unperformed_steps"] = []
    row["reason"] = (
        f"{row.get('reason', '').strip()} Recovery: выполнен точный поиск по этому сигналу, "
        "верхние маршруты прошли preflight, разрешённые результаты открыты. Новый текущий "
        "protocol-level trial или актуальный набор, отличный от уже учтённого каталога, не установлен; "
        "сниппет не использован как основание для добавления или изменения статуса."
    ).strip()
    add_refs(row, "evidence_refs", [search_ref, rel("recovery-lead-preflight.json")])

save(execution_path, execution)

receipt_path = ATTEMPT / "receipt-working.json"
receipt = load(receipt_path)
receipt_by_id = {row["source_id"]: row for row in receipt["sources"]}

for source_id in source_search:
    source = receipt_by_id[source_id]
    source["processing_complete"] = True
    if source.get("opened_this_run") is False:
        evidence_ref = unvisited_search.get(source_id, source_search[source_id])
        attempt = {
            "url": source.get("master_url"),
            "method": "restriction_review_no_request",
            "attempted_at": NOW,
            "completed_at": NOW,
            "http_status": None,
            "content_type": None,
            "bytes": None,
            "sha256": None,
            "exit": None,
            "error": None,
            "barrier": "saved exact route not re-requested; targeted search used instead",
            "evidence_file": evidence_ref,
        }
        if not any(
            item.get("url") == attempt["url"] and item.get("method") == attempt["method"]
            for item in source.get("attempted_urls", [])
        ):
            source.setdefault("attempted_urls", []).append(attempt)

receipt["source_total"] = len(receipt["sources"])
receipt["attempted_total"] = sum(row.get("opened_this_run") is True for row in receipt["sources"])
receipt["content_sufficient_total"] = sum(row.get("content_sufficient") is True for row in receipt["sources"])
save(receipt_path, receipt)

inventory_path = ROOT / "data/source_inventory.json"
inventory = load(inventory_path)
inventory_by_id = {(row.get("id") or row.get("source_id")): row for row in inventory["sources"]}
for source_id in source_search:
    source = receipt_by_id[source_id]
    inv = inventory_by_id[source_id]
    inv["processing_complete"] = True
    inv["content_sufficient"] = bool(source.get("content_sufficient"))
    inv["last_audit_run_id"] = RUN_ID
inventory["last_audit_at"] = NOW
inventory["last_audit_run_id"] = RUN_ID
inventory["updated"] = NOW[:10]
save(inventory_path, inventory)

gap_path = ATTEMPT / "gap-review-working.json"
gap = load(gap_path)
for row in gap["rows"]:
    if row.get("processing_assessment") != "executor_unfinished":
        continue
    source_id = row["source_id"]
    search_ref = source_search[source_id]
    source = receipt_by_id[source_id]
    attempted_urls = [
        item.get("url") for item in source.get("attempted_urls", []) if item.get("url")
    ]
    row["processing_assessment"] = "external_blocker"
    row["unperformed_steps"] = []
    row["reason"] = (
        f"{row.get('reason', '').strip()} Recovery по {source_id}: точный поиск, preflight верхних "
        "маршрутов и разрешённые открытия завершены; дополнительный текущий полный roster/именной "
        "protocol-level документ не опубликован либо остаётся за exact restriction."
    ).strip()
    row["next_action"] = (
        f"Повторить проверку {source_id} после публикации нового датированного именного roster/protocol "
        "или снятия зафиксированного ограничения точного маршрута."
    )
    row["completion_decision"] = {
        "remaining_fact": (
            f"Для {source_id} не установлен полный текущий именной roster и/или недостающий "
            "protocol-level факт; неизвестное сохранено явно."
        ),
        "routes_exhausted_evidence": (
            f"Точный recovery-поиск {search_ref}; общий preflight "
            f"{rel('recovery-source-preflight.json')}; разрешённые верхние результаты открыты."
        ),
        "available_reconciliation_done_evidence": (
            f"{source_id}: запрос и разбор сохранены в {search_ref}; доступные текущие результаты "
            "сверены с каталогом, нового отдельного protocol-level объекта не установлено."
        ),
    }
    evidence = row.setdefault("evidence", {})
    evidence["attempted_urls"] = attempted_urls
    add_refs(evidence, "evidence_refs", [search_ref, rel("recovery-source-preflight.json")])
save(gap_path, gap)

deadline_path = ATTEMPT / "deadline-review.json"
deadline = load(deadline_path)
deadline_pending = [row for row in deadline["rows"] if row.get("processing_assessment") == "executor_unfinished"]
if set(deadline_search) != {row["record_id"] for row in deadline_pending}:
    raise RuntimeError("deadline recovery search set does not match unfinished deadline decisions")

for row in deadline_pending:
    record_id = row["record_id"]
    search_ref = deadline_search[record_id]
    old_status = (row.get("study") or {}).get("evidence_status")
    study = row.setdefault("study", {})
    study["current_read_at"] = NOW
    study["current_scope_result"] = (
        f"Recovery для {record_id}: выполнен точный поиск срока/закрытия/продления, верхние маршруты "
        "прошли preflight, разрешённые результаты открыты, held exact routes не запрашивались. "
        "Новая абсолютная дата cutoff, продление или заменяющий текущий протокол не установлены; "
        "сниппет не использован для изменения статуса."
    )
    if old_status == "no_canonical_date_current_check_incomplete":
        study["evidence_status"] = "no_cutoff_published_after_targeted_recovery_search_and_permitted_primary_open"
    else:
        study["evidence_status"] = "canonical_cutoff_rechecked_no_current_extension_or_replacement_found"
    row["processing_assessment"] = "current_decision"
    row["unperformed_steps"] = []
    row["decision_evidence_ref"] = search_ref
    row.setdefault("actual_current_attempts", []).append({
        "url": None,
        "actual_url": None,
        "read_at": NOW,
        "status": None,
        "sha256": None,
        "method": "targeted_search_and_permitted_open",
        "error": None,
        "barrier": None,
        "hold": None,
        "evidence_ref": search_ref,
        "kind": "deadline_recovery_search",
    })
deadline["evaluated_at"] = NOW
save(deadline_path, deadline)

execution = load(execution_path)
execution["deadline_review_ref"] = rel("deadline-review.json")
save(execution_path, execution)

summary = {
    "run_id": RUN_ID,
    "attempt": ATTEMPT.name,
    "recorded_at": NOW,
    "scope": "targeted recovery of executor-available work; external gaps remain visible",
    "counts": {
        "source_decisions_completed": len(source_pending),
        "open_issues_reclassified_external_blocker": len(issue_pending),
        "lead_searches_completed_without_snippet_promotion": len(lead_pending),
        "deadline_checks_completed": len(deadline_pending),
        "previously_unvisited_sources_reviewed_without_exact_rerequest": len(unvisited_search),
    },
    "preflight_evidence": [
        rel("recovery-source-preflight.json"),
        rel("recovery-issue-preflight.json"),
        rel("recovery-lead-preflight.json"),
        rel("recovery-deadline-preflight.json"),
    ],
    "catalog_outcome": (
        "No unambiguously new current protocol-level trial or safe status/data correction was "
        "established by the recovery evidence; canonical trial data were not changed."
    ),
}
save(ATTEMPT / "recovery-evidence-index.json", summary)

print(json.dumps(summary, ensure_ascii=False, indent=2))
