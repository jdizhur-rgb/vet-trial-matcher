# Ежедневный trial audit — 15 декабря 2026

## Итог

Логический запуск `daily-20261215T030541-0500-f73211d9` восстановлен из подтверждённой контрольной точки scheduled-исполнителя и доведён до состояния **completed available work**. Recovery owner: `91cc54b343fb4c09ace7f048cac200bb`.

- Execution gate: **PASS**.
- Разрешённых незавершённых действий: **0**.
- Незавершённых deadline-проверок: **0**.
- Новых подтверждённых treatment trials: **0**.
- Canonical catalog: **346** записей; public matcher: **169**.
- Источники: **187/187** имеют индивидуальное решение и завершённую обработку; **89/187** имеют достаточное текущее protocol-level покрытие.
- Строгая клиническая полнота остаётся **INCOMPLETE**: 98 источников имеют только внешние пробелы — 90 protocol uncertainty, 5 недоступных источников, 3 неустановленных roster. Это не незавершённая работа исполнителя и не основание выдумывать статус.
- Receipt: **INCOMPLETE**, 110 видимых coverage gaps, структурных ошибок 0.
- Gap review: **PASS**, `EXTERNAL_GAPS_ONLY`.
- Outreach не выполнялся.

## Что было продолжено recovery

Выполнены все 121 оставшееся действие: 28 source reconciliation, 8 открытых protocol issues, 3 discovery leads и 82 проверки сроков набора. Сохранён 31 блок точного official-domain поиска. Из найденных маршрутов 28 имели сохранённый exact hold и не запрашивались; 100 разрешённых URL прошли прямое чтение и отдельную проверку response envelope до анализа содержимого.

Прямые ответы: 87 HTTP 200, 5 HTTP 503, 5 HTTP 404 и 3 HTTP 403. 83 ответа HTTP 200 не содержали captured denial. Search snippets использовались только как discovery-сигналы и не меняли статусы.

Все 8 прежних `OPEN_AVAILABLE` вопросов переведены в `BLOCKED` только после точного поиска и проверки разрешённых маршрутов; 3 оставшихся lead также оставлены без повышения до trial. По 82 строкам deadline ledger календарные даты и продления не подтверждены, поэтому даты не выводились по косвенным признакам.

## Клинические выводы recovery

- Нового protocol-level лечения, отсутствующего в canonical catalog, не подтверждено.
- CUVS Stamford сейчас явно перечисляет исследование переносимости curcumin supplement у собак с lymphoma. Это supportive/tolerability research, а не anticancer treatment, поэтому treatment-only catalog не изменён.
- UF current enrollment form по-прежнему перечисляет существующий Phase II trametinib для histiocytic sarcoma; запись `uf-hs-trametinib` уже есть в каталоге.
- Metropolitan подтверждает известные ePUSH/SOLID и sample/diagnostic studies; отдельные неполные site/cost facts не расширены.
- Canine Cancer Alliance, Benno, PetTrials, SASH, Ethos и другие проверенные страницы не дали нового достаточно полного owner-facing protocol, который можно было бы добавить без медицинского предположения.

## Подтверждённые изменения полного логического запуска

Scheduled-часть до recovery уже опубликовала и проверила:

- исправление primary funding source для Ghent feline mammary GCN2;
- архивирование результата Paccal/BluePearl VCT24005788 без повторного открытия закрытого набора;
- синхронизацию фактических дат полного protocol/funding review для VROC Study 5, Tokyo pirarubicin, Copenhagen FLASH и Aurelius/Lytix.

Recovery не менял clinical catalog: обновлены только доказательства, source processing state и долговечная очередь следующего запуска.

## Проверки

- `validate_source_inventory.py`: PASS, 187 источников.
- `validate_trials_catalog.py`: PASS, 346 unique records, 169 active/public.
- `validate_catalog_sanitation.py`: PASS, новых partial records нет.
- `audit_preflight.py`: core gates PASS; необязательная Streamlit-проверка не запустилась, потому что пакет `streamlit` отсутствует в среде. Команда завершилась успешно и сохранила этот ancillary gap.
- `audit_matcher_checks.py`: **DAILY_MATCHER_CHECKS_PASS**; JS/Python selection parity, static build, matcher logic и production sync прошли.
- Production readback: **PASS**. `index.html`, `trials.json` и `matcher.js` на `vettrialfinder.com` побайтно совпадают с проверенной локальной сборкой; public count 169.

## Вопросы, требующие решения Юли при появлении достаточных данных

Сохранены 16 `OWNER_DECISION`, без самовольной медицинской/редакционной трактовки:

1. Auburn palbociclib: относится ли порог 3 см и AVMA-календарь к HS-когорте.
2. Illinois FAM-010: расходы до зачисления и 6 против 12 циклов.
3. COTC033 Missouri: локальный набор при закрытом общем протоколе.
4. CSU metastatic OSA CAR-T: оператор пограничного размера очага.
5. CSU brain CAR-T/verdinexor: граница веса и prior therapy.
6. CSU feline salivary-gland RT: операторы шестинедельной и возрастной границ.
7. Virginia Tech thyroid histotripsy: $3,000 credit против неясной строки $2,000.
8. EGFR/HER2 vaccine: несколько конфликтующих owner-cost сумм.
9. UF cementoplasty after SBRT: `Closed Enrollment` в roster против `currently recruiting` на именной странице.
10. Gamgee personalized mRNA: считать ли OSA отдельной prescreen-возможностью.
11. VOS nasal ECT: спорные пороги survival/QOL.
12. VOS PD-1/GET: неясный знак survival threshold.
13. JHU CIGAT mammary cryotherapy: действующие Phase IB sites отдельно от lipoma registration.
14. UC Davis oral margin: расхождение дат на один день.
15. UC Davis CARE canine glioma: расхождение дат на один день.
16. Purdue HIFU lymphoma: какая редакция consent/cost применяется сейчас.

## Доказательства

- [Execution validation](execution-validation.json)
- [Final receipt](receipt-final.json)
- [Receipt validation](receipt-validation.json)
- [Gap review](gap-review.json)
- [Gap validation](gap-validation.json)
- [Deadline ledger](deadline-review-recovery.json)
- [Recovery search results](recovery-search-results-01.json)
- [Direct evidence index](recovery-direct-evidence-01.json)
- [Production readback](production-readback.json)
- [Matcher checks](audit-matcher-checks.log)

