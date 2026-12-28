# Ежедневный аудит Vet Trial Finder — 28 декабря 2026, recovery

**INCOMPLETE / STOPPED по deadline, не COMPLETE.** Run ID: daily-20261228T031534-0500-11ebcbaf. Recovery 3a3a0aedbb9c424d86cee252a1b243e9. Восстановлен тот же логический проход, а не второй независимый аудит. Recovery начат 06:35:41 ET; claim подтверждён в main, лимит 09:35:41.832121 ET. Фактический конец и контрольные результаты приведены внизу.

## Результат и изменения
- **0 новых опубликованных исследований**, 178 публичных записей (170 treatment, 8 access), 360 канонических записей включая непубличные. Первичный проход подтвердил AVMA-метаданные шести ранее непубличных записей с AVMA Completed, ссылки на первичный источник пяти уже установленных сроков, 16 source-derived наборов (48 assertions); recovery продолжал по исходным чекпоинтам и не сбрасывал их даты.
- **Penn Vet, CAR-T anti-STEAP1 при гистиоцитарной саркоме:** точный действующий [протокол Penn Vet Cancer Center](https://www.vet.upenn.edu/research/research-centers-and-institute/penn-vet-cancer-center/clinical-trials/) подтверждает 17 визитов; владелец оплачивает screening, исследование покрывает описанные STEAP1 testing, производство CAR-T и лечение в предусмотренном объёме. Исправлены ссылка, funding_status Partially funded, funding/eligibility verification. Статус, вмешательство и исключения произвольно не менялись. [Проверенный data-коммит](https://github.com/jdizhur-rgb/vet-trial-matcher/commit/0600246aedfb81eb273a390daeff0f7469c378e4). Отдельное завершённое Penn bendamustine VCT24005823 не является действующим отдельным набором и не смешано с CAR-T.
- Другие новые сведения о программах не означают новые trials: Paccal dog/cat набор завершён; Kyrexa пилот завершён, разработка к условному одобрению; Vaxleukin-15 в Корее две одобренные и коммерчески доступные canine indications, а не новооткрытый набор; feline indication ещё в разработке. Даты грантов, study end и даты протоколов не менялись на recruitment cutoff без точного источника.
- Hope/MedVet: пробная локальная metadata-поправка не прошла проверку хэша независимых case evidence; только собственная поправка отменена, rebuild + полный matcher test PASS; не опубликована. 
- Обновлена инвентаризация фактически проверенных источников, полные ответы/receipt, календарь, вопросы и решения сохранены в проверенных checkpoint. Outreach отсутствовал. UI, статьи и навигация не изменены.

## Покрытие и остаток
При входе в recovery: 33/202 strict, 170 фактических посещений/попыток; 619 доступных действий и отдельно 164 календарных. К окончанию: 187/202 фактических попыток (не только успехи), 52/202 строгих достаточных, 15 без фактической попытки; 150 недостаточных: 91 executor unfinished, 59 external blockers. Доказательства поисковой выдачи не засчитаны как реальные посещения; сохранённые точные ограничения соблюдены. 168 strict coverage gaps (несколько на источник), в том числе отдельные обязательные fallback URL, оказавшиеся withheld: gate missing_official_routes={} означает отсутствие неучтённых маршрутов по его модели, **не** доказательство фактического посещения всех official routes; strict receipt остаётся INCOMPLETE. JVCOG дата старой attestation не переносилась на сегодняшний день; остаётся открытым.
- 17 из 114 inherited issues resolved; 68 blocked; 22 OPEN_AVAILABLE; 7 OWNER_DECISION. Остальные 97 по 72 trials. 
- Discovery 64 запросов и 770 решений по URL: 201 verified existing, 153 not treatment, 45 index reviewed, 25 closed confirmed, 297 pending evidence, 49 blocked. Это не число новых или полностью проверенных trials. 
- 408 доступных действий, отдельно 41 календарных, точные списки в [финальном gate](execution-validation.json) и [финальном receipt](receipt-final.json). Внешние пробелы не превращены в выполненные шаги. Клиническое reconciliation незавершено; полное глобальное покрытие не заявляется.
- Даты первичного прохода и фактических действий восстановлены из snapshot, ни один из 52 strict не получен только посредством поиска.

## Юле: неоднозначности для решения
1. UMN Zika glioma (VCT26005973): действующий AVMA описывает три послеоперационные вакцинации, прежняя локальная версия — две до и три после. Предлагаю оставить конфликт явным/нейтральное описание, не выбирать схему без подтверждения.
2. UMN nanoparticle glioma (VCT26005972): registry описывает три рандомизированные группы, включая резекцию+SRT без nanoparticle. Не обещать экспериментальный компонент для всех групп; требуется редакционная/медицинская формулировка.
3. UF HSA vaccine: AVMA Completed против продолжающегося приглашения и иных календарных labels. Рекомендация оставить прежнее отсутствие подбора и отметить конфликт.
4. UW PTCL VCT26005953: all-status Recruiting, active flag false и нет в dedicated recruiting; сохранить прежнее prescreen с оговоркой или временно скрыть до уточнения? Самостоятельно не менять статус.
5. Illinois feline historical bexagliflozin: противоречивый возраст по архивному материалу и отдельное metformin >1 yr; не объединять cohorts.
6. LSU SCC: отсутствует в текущем списке, старая публичная страница приглашает. Не устанавливать closure по одному факту отсутствия; решить отображение прежнего prescreen.
7. TAMU feline GI small-cell lymphoma WART: официальный текущий заголовок шире нашего relapsed; грант/интервью указывают на рецидив. Не расширять eligibility без подтверждения.
Отдельный discovery-вопрос: UC Davis VCCT-26-018 — хирургия опухоли гипофиза кошек, точный активный протокол есть; решение, считать ли онкологическим лечением в scope каталога, передано Юле (не опубликован).

## Техническая проверка и production
- 113 обязательных исторических regression fixtures присутствуют (без распаковки всех ежедневных архивов). Полный audit_matcher_checks PASS, 2036 source-derived cases, 202 сохранённых, не обязательно сегодняшних, независимых reviews. Строгий свежий --require-full-review для 178 публичных записей ожидаемо **INCOMPLETE** (exit 1, 178 pending по этому критерию); проверка логики не подменяет независимые актуальные reviews. Отдельно выполнены source inventory, catalog validation, production sync, sanitation и full catalog audit с доступным историческим baseline (136 исторических public IDs); новых partial records нет. Сегодняшнее сравнение выполнено отдельно по frozen baseline, без additions/removals. Gap review PASS, strict receipt INCOMPLETE без структурных ошибок; recovery, checkpoint и execution-gate regression tests PASS; git diff --check PASS.
- [Боевой сайт](https://vettrialfinder.com/matcher/) фактически вернул HTTP 200 для HTML, JS, JSON. Проверено точное побайтное совпадение deployed HTML с seo/site/matcher/index.html, JS и trials.json с валидированным build; 178 записей. SHA-256 JSON: 67b77e46fa100010ae0337a85528a529b72c5be9a1735cc342be5d9fbef84803. Все шесть workflow data-коммита — success, включая deploy. [Фактический HTTP receipt и workflow](../evidence/recovery-final-production.json).
- Не удалены архивы; первичный проход штатно санитаризировал 20 публично скопированных сторонних строк в 19 evidence-файлах, без удаления. Чужие рабочие файлы не изменялись. Локальная генерация oncology_center_audit.json относится к отдельной care-проверке и не публиковалась.

[Точная сверка ID с frozen baseline и live](../evidence/recovery-final-baseline-identity.json); [обязательные fixtures](../evidence/recovery-final-fixtures.txt), [matcher test](../evidence/recovery-final-matcher.log), [strict independent source cases](../evidence/recovery-final-source-cases.log), [strict receipt validator](../evidence/recovery-final-receipt.log), [gap review validator](../evidence/recovery-final-gap.log).

## Доказательства и журналы
[Исходный отчёт первичного исполнителя](https://github.com/jdizhur-rgb/vet-trial-matcher/blob/2ccc0c7c5fad78491f3786499d5ee88147fe7fdc/research/audit-runs/daily-20261228T031534-0500-11ebcbaf/attempt-11ebcbaf198642dea4cb0a92a9b6aa49/report.md).
[Последняя подтверждённая resumable точка](https://github.com/jdizhur-rgb/vet-trial-matcher/blob/97dc78939556abd3bea8eec88b3b6eb03bbce231/research/audit-runs/daily-20261228T031534-0500-11ebcbaf/segment-39-recovery-final-calendar/checkpoint.json).
- [segment-20-recovery-discovery-01](../segment-20-recovery-discovery-01/report.md)
- [segment-21-recovery-sponsor](../segment-21-recovery-sponsor/report.md)
- [segment-22-recovery-clinical-calendar](../segment-22-recovery-clinical-calendar/report.md)
- [segment-23-recovery-us-rosters](../segment-23-recovery-us-rosters/report.md)
- [segment-24-recovery-calendar-discovery](../segment-24-recovery-calendar-discovery/report.md)
- [segment-25-recovery-illinois](../segment-25-recovery-illinois/report.md)
- [segment-26-recovery-us-primary-sites](../segment-26-recovery-us-primary-sites/report.md)
- [segment-27-recovery-csu-ucd](../segment-27-recovery-csu-ucd/report.md)
- [segment-28-recovery-regional](../segment-28-recovery-regional/report.md)
- [segment-29-recovery-us-legacy](../segment-29-recovery-us-legacy/report.md)
- [segment-30b-recovery-europe-benno](../segment-30b-recovery-europe-benno/report.md)
- [segment-31-recovery-mixed](../segment-31-recovery-mixed/report.md)
- [segment-32-recovery-private-network](../segment-32-recovery-private-network/report.md)
- [segment-33-recovery-ethos-sites](../segment-33-recovery-ethos-sites/report.md)
- [segment-34-recovery-penn-msu-ncsu](../segment-34-recovery-penn-msu-ncsu/report.md)
- [segment-35-recovery-umn-uga-wisc-penn](../segment-35-recovery-umn-uga-wisc-penn/report.md)
- [segment-36-recovery-aunz](../segment-36-recovery-aunz/report.md)
- [segment-37-recovery-us-sponsors](../segment-37-recovery-us-sponsors/report.md)
- [segment-38-recovery-asia](../segment-38-recovery-asia/report.md)
- [segment-39-recovery-final-calendar](../segment-39-recovery-final-calendar/report.md)

## Финальный gate и остановка
Фактическое окончание: **2026-12-28T09:35:47.461752-05:00 ET** (2026-12-28T14:35:47.461752+00:00 UTC), после реального 180-минутного предела, не раньше. Accounting gate: **PASS**, execution: **INCOMPLETE**, clinical reconciliation: **INCOMPLETE**, discovery: **INCOMPLETE**. Ошибки gate: 0, missing_official_routes: {}. Остаток: 408 доступных действий и 41 отдельных календарных проверок; отчёт не объявляет аудит полным. Журнал STOPPED сохраняет подтверждённый snapshot 39, не делает финализированный review единственным resumable снимком. Валидированный итоговый учёт и очередь включены в terminal stop-only CAS при неизменном владельце/parent; не внесено изменений клинического каталога после истечения lease. 
[Часы окончания](../evidence/recovery-terminal-clock.json). [Gate](execution-validation.json).

