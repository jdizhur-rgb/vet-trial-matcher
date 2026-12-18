# Vet Trial Finder · ежедневный trial audit · 18 декабря 2026

**Run `daily-20261218T030318-0500-ebe4c962`: INCOMPLETE.** Плановый проход начался в 03:04:27 EST; recovery продолжил тот же логический run в 06:36:53 EST. Фактическая остановка: **09:37:26 EST**, после достижения recovery deadline 09:36:53 America/New_York. Среда shell/Git/Python работала; причиной остановки был предел времени, а не сбой среды.

## 1. Что опубликовано

За общий дневной run добавлены три canonical-записи:

- Penn Vet: radiation ± gilvetmab при canine urothelial carcinoma;
- CHV Frégis: Dissectron/CUSA surgery для опухолей печени у собак;
- Schwarzman AMC: intravesical resiniferatoxin при bladder TCC с lower urinary tract discomfort.

В подбор возвращены подтверждённые текущими exact protocol pages когорты LSU intratumoral carboplatin при SCC, University of Minnesota TriKE + radiation при sarcoma, Johns Hopkins mammary cryotherapy и AMC doxorubicin + losartan при splenic hemangiosarcoma. Для AMC HSA добавлен обязательный gate `splenic_primary` и независимые positive/contradiction/unknown cases. У Penn уточнены критерии STS, HS STEAP1 и расходы.

Из подбора убраны suspended Tufts splenic HSA и устаревшая UF cementoplasty cohort. Исторические Auranofin Australia и Perth sarcoma-gel trials не реактивированы: точные официальные документы показывают завершение; площадка Perth Veterinary Specialists закрыта.

## 2. Каталог после публикации

Каталог: **355 canonical**, **177 публичных возможностей**, из них **170 treatment** и **7 других вариантов доступа**. Treatment по странам: USA 121; Japan 16; Switzerland 6; China 5; Australia 4; UK 4; Canada 3; France 3; Spain 2; Taiwan 2; Belgium, Denmark, Italy и New Zealand — по 1. Species-покрытие пересекается у многовидовых карточек: Dog 152, Cat 20, Dog/Cat 3.

## 3. Источники и даты проверки

- Inventory/receipt: 189 строк.
- Источники с фактическим текущим запросом: **176/189**.
- Разбор источника завершён: **129/189**.
- Достаточное текущее official evidence: **107/189**.
- Доступных незавершённых шагов: **72**.

Recovery сохранял исходные даты реально выполненных шагов и добавлял только фактические timestamps новых чтений. Последний strict receipt validator остаётся **INCOMPLETE**: 104 coverage gaps и 128 validation errors, в том числе несогласованность части receipt с persisted inventory и недостаточные roster counts/routes. Это не переименовано в успешный обход. Точный список остатка: [remaining-work-final.json](remaining-work-final.json). Строгая квитанция: [strict-receipt-final.json](strict-receipt-final.json).

## 4. Мировой поиск и кандидаты

Сохранено 200 поисковых запросов и 96 индивидуальных lead decisions по 12 регионам/языковым блокам. Dispositions: 1 ADDED, 51 VERIFIED_EXISTING, 10 CLOSED_CONFIRMED, 19 NOT_TREATMENT, 11 PENDING_EVIDENCE, 3 BLOCKED и 1 SOURCE_INDEX_REVIEWED. Плановая часть сохранила полные AVMA oncology/recruiting view receipts и различия точных карточек; recovery продолжал только разрешённые точные follow-ups. Outreach, формы заявок и обращения к организаторам не выполнялись.

## 5. Клиническая и независимая проверка

Детерминированные source-derived selection checks прошли для **177/177** публичных записей: 1,848 сохранённых случаев, 1,686 JS criteria checks и 21,240 Python disease checks. Это механическая проверка выдачи, а не подмена текущего protocol audit.

По клинической очереди: 21 issue RESOLVED; **85 BLOCKED** в 82 уникальных карточках. Причины: source access 25, recruitment 19, funding 15, eligibility 13, sites 7, identity 6. Owner questions: 0. Доступные действия и внешние пробелы разделены в final handoff; полный клинический gate остаётся INCOMPLETE.

## 6. Recruitment deadlines

Замороженный на старте ledger охватывает 352/352 исходные canonical-записи. Recovery завершил его доступные точные follow-ups; `deadline_available_remaining = 0`. Новые и изменённые карточки проверены по собственным текущим protocol pages. Это не означает, что 82 карточки без открытых clinical issues: deadline gate и protocol completeness учитываются отдельно.

## 7. Тесты, deploy и production

Финальный повторный запуск `scripts/audit_matcher_checks.py` — **PASS**. Прошли build/load regression, JS/Python parity, static build, 7,869 internal links и production-sync. Loading regression: USA 116, Japan 14; это текущие результаты формы, не закреплённые навсегда нормативы.

Последняя data-пачка: commit `f405e06013f966f36cf4aecca5e20595a374eaf0`. Все шесть GitHub workflows завершились `success`. Live catalog содержит 177 записей и совпал со сборкой: SHA-256 `0fa7c9655204c6db31d1f7b3fdfc88096a78273552c0f7eaef5864bd655d4e47`. AMC HSA и AMC resiniferatoxin прочитаны из production. [Production readback](production-readback-31.json) · [финальный тестовый лог](final-matcher-checks.log).

## 8. Почему run не COMPLETE и что осталось

Final execution accounting: **PASS**; фактические `execution`, `clinical_reconciliation` и `discovery` — **INCOMPLETE**. Durable queue обновлена с `last_run_id = daily-20261218T030318-0500-ebe4c962`: 85 BLOCKED, 235 RESOLVED и 13 POLICY_RESOLVED записей. Доступная очередь не исчерпана: 72 source/lead follow-ups. Gap-review validator не прошёл: 52 ошибки, потому что сохранённый gap-review плановой части не полностью отражает расширенную recovery receipt; этот пробел оставлен видимым.

Terminal commit и blob отчёта подтверждаются в [terminal-remote-readback.json](terminal-remote-readback.json). Audit остановлен только после фактического deadline; он пригоден для следующего recovery по сохранённым artifacts и не отмечен COMPLETE.
