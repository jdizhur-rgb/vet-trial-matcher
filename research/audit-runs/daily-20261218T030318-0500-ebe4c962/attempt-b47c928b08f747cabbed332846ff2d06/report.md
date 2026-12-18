# Vet Trial Finder · ежедневный trial audit · 18 декабря 2026

**Run `daily-20261218T030318-0500-ebe4c962`: recovery завершён.** Финальный execution gate — **PASS**: все разрешённые на этом проходе шаги выполнены, доступного остатка нет. Это не означает полной доказательной проверки всего мира: строгий source coverage остаётся **INCOMPLETE**, и внешние пробелы сохранены явно.

## 1. Итог recovery

- Плановый проход начался в 03:04 EST; после двух остановленных попыток финальный recovery продолжил тот же логический `run_id` в новом workspace.
- Финальная попытка завершила доступные source, lead, deadline и issue follow-ups без замены исходных дат уже выполненных шагов.
- Execution gate: **PASS**, ошибок учёта нет.
- Доступных незавершённых шагов: **0**; `deadline_available_remaining`: **0**.
- Outreach, заявки и обращения к исследователям не выполнялись.

## 2. Опубликованные data-изменения

За общий дневной run опубликованы новые canonical-записи для Penn Vet radiation ± gilvetmab при canine urothelial carcinoma, AMC intravesical resiniferatoxin при bladder TCC, CHV Frégis Dissectron/CUSA surgery для опухолей печени, UFPel bleomycin electrochemotherapy versus calcium electroporation и Immuvera NEBUMet proof-of-concept при advanced oral melanoma.

NEBUMet сохранён как текущий нематчабельный сигнал: sponsor сообщает о proof-of-concept evaluation, но не публикует площадки, owner intake или достаточные критерии. Старые country-level NEBUMet записи оставлены историческими. LISANEXT обновлён до `temporarily not accepting applications` по текущей официальной странице.

Также восстановлены только подтверждённые точными protocol pages текущие когорты LSU, University of Minnesota, Johns Hopkins и AMC; suspended/закрытые или исторические когорты не реактивированы.

## 3. Каталог и matcher

- Canonical catalog: **357** записей.
- Публичный matcher: **177** возможностей: **171 treatment** и **6 access/other**.
- Source-derived selection: **177/177** публичных записей, **1,851** сохранённый case.
- JS: **1,689** criteria checks; Python: **21,240** disease checks.
- Production sync: **PASS**, **7,869** внутренних ссылок.

## 4. Источники и честная граница покрытия

- Mandatory source inventory: **189** источников.
- Текущее достаточное official evidence: **117/189**.
- **72** источника остаются внешне ограниченными: текущий полный roster/status не доказан опубликованными материалами или разрешёнными маршрутами.
- Strict receipt validator: **INCOMPLETE**, но структурных/persistence errors нет; он перечисляет **98** отдельных coverage gap conditions.
- Gap-review validator: **PASS**; все 72 источника классифицированы как `external_blocker`, а не как выполненная проверка.

Полный перечень сохранён в [gap-review.json](gap-review.json), доказательная квитанция — в [receipt-final.json](receipt-final.json).

## 5. Discovery и клиническая очередь

Региональные discovery passes и все выбранные lead URL получили индивидуальные решения. Внешние сигналы без protocol-level intake не превращались в активные trials. Среди последних проверок:

- CaniVax: начат UK study, но публично нет названных площадок, критериев, capacity или стоимости;
- Selvax: первый пациент ожидается не ранее начала 2027 года, текущего набора нет;
- QBiotics: первая lower-concentration MCT stage завершена, нового публичного набора не найдено;
- NUS MSC/5-FC и Seoul ELEKTA/MONACO — исторические/завершённые когорты, текущий intake не подтверждён;
- Purdue HIFU lymphoma — текущий официальный набор подтверждён и сопоставлен с существующей canonical записью;
- UMN ORBIT и LSU intratumoral SCC — текущие official pages подтверждают существующие записи.

Клиническая очередь: **21 RESOLVED**, **85 BLOCKED** issues в 82 карточках. Причины: source access 25, recruitment 19, funding 15, eligibility 13, sites 7, identity 6. Это и даёт `clinical_reconciliation: INCOMPLETE`, несмотря на завершённое доступное исполнение.

## 6. Вопрос для Юли

Автоматического data-изменения не сделано для возможной связи Benno/Ghent proof-of-concept с прежним CimCure lineage: публичные материалы не дают достаточного основания ни уверенно объединить, ни объявить отдельным текущим набором. У Ghent также найден fluorescence-guided head/neck surgery signal, но его точная identity относительно существующих fluorescence trials требует отдельного медицинского/duplicate решения.

## 7. Тесты и production

Финальный `python scripts/audit_matcher_checks.py` — **PASS**. Прошли catalog loading, JS/Python selection parity, static build, taxonomy/data checks, directory and guide regressions, production-sync и live matcher verification. Production показывает те же **177** публичных возможностей.

## 8. Terminal state

`execution-validation.json`: **PASS**, `execution: PASS`, `available_remaining: []`, `deadline_available_remaining: []`. Строгое доказательное покрытие остаётся **INCOMPLETE 117/189**, discovery и clinical reconciliation — **INCOMPLETE** из-за явно сохранённых внешних blockers. Journal закрывается как `COMPLETE` только в смысле исчерпания разрешённой recovery-работы и успешного финального accounting gate; пробелы не объявлены проверенными.

Финальный gate: [execution-validation.json](execution-validation.json) · полный gap review: [gap-review.json](gap-review.json) · receipt: [receipt-final.json](receipt-final.json)
