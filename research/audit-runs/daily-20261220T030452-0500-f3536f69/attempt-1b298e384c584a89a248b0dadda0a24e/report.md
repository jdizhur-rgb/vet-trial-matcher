# Vet Trial Finder · итог recovery-аудита 20 декабря 2026

**DAILY GLOBAL WORK AUDIT — INCOMPLETE: recovery остановлен из-за подтверждённого сбоя executor.**

Run ID: `daily-20261220T030452-0500-f3536f69`  
Recovery attempt: `1b298e384c584a89a248b0dadda0a24e`  
Recovery начат: `2026-12-20T14:37:33.574192+00:00`  
Terminal STOPPED записан: `2026-12-20T17:30:14.225Z`  
Последняя подтверждённая стадия: `validation`, checkpoint 58.

`COMPLETE` не заявлен.

## Диагноз

Во время обязательного ожидания recovery deadline exec transport разорвался. Повторный запуск shell не состоялся: `exec-server connection attempt failed`, gateway вернул `HTTP 502 Bad Gateway`, среда стала `offline`. GitHub продолжал работать. Последний checkpoint был опубликован и удалённо проверен до сбоя. Отчёт и STOPPED journal опубликованы через GitHub API одним non-force compare-and-swap от свежего единственного parent.

## Итог recovery

- Достаточная source-level проверка увеличена с **90 до 143 из 191** источников.
- Осталось **48 source-level gaps**: **39** требуют дальнейшей работы исполнителя, **9** являются внешними блокерами.
- Последний execution preview: `CHECKPOINT_INCOMPLETE`, `errors: []`, `missing_official_routes: {}`.
- Terminal execution gate после потери shell запустить было невозможно; PASS не заявлен.
- В clinical queue осталось **98** открытых вопросов по **93** trial records: 37 `OPEN_AVAILABLE`, 54 `BLOCKED`, 7 `OWNER_DECISION`; 1 текущий вопрос закрыт.
- После подтверждённых изменений production содержит **358 canonical records** и **178** публичных возможностей: 171 treatment + 7 access.
- Все 183 discovery queries имеют evidence refs; все 133 discovered URLs получили disposition.
- Search result не считался посещением. Outreach не выполнялся. Архивы не удалялись и исторические audit-runs целиком не распаковывались.

## Подтверждённые изменения данных

Изменения опубликованы коммитом `fd30cd973148f2180ab2034410993b70177062f4` и проверены в production.

1. **Ghent University:** добавлено действующее исследование Nanobody fluorescence-guided surgery для операбельных карцином головы/шеи у собак с точными site, contacts, eligibility, intervention и ограниченным подтверждённым funding.
2. **Utrecht:** свежая owner page подтверждает, что исходная cohort full, но oncolytic-virus treatment продолжается как long-term research. Карточка возвращена только как `other treatment access`, не как открытый trial.
3. **Edinburgh:** oral melanoma / tigilanol tiglate консервативно исключён из matcher. Страница 2024 года существует, но текущий набор не подтверждён; отсутствие в non-exhaustive ESVONC/Oncowaf lists не названо доказанным закрытием.
4. **Zurich:** feline STS ADAM12, heart-base SBRT monitoring и oral vinorelbine перепроверены по текущим официальным страницам; обновлены только фактические verification/review dates.
5. Обновлены independent protocol-selection cases и matcher regression для подтверждённого Utrecht access.

## Источники и PetTrials

Recovery закрыл 53 дополнительных source-level блока после checkpoint 26, включая UC Davis, iCAT, Illinois, Tufts, CSU, Mars programs, LEAH, Anivive, VaxCell, HIFAS da Saúde, PetCura, Utrecht, Zurich, Edinburgh, ESVONC, Oncowaf и Australia PetTrials.

Для PetTrials Australia перечислены все 7 встроенных карточек и обе oncology entries. UQ osteosarcoma vaccine совпадает с уже подтверждённой canonical записью. Murdoch `Immunotherapy for Solid Tumours in Dogs` оставлен secondary lead и не добавлен: связанная официальная Murdoch page не содержит названного protocol, recruitment, eligibility, funding или owner intake.

## Вопросы, оставленные Юле

- Auburn palbociclib: единый экран или раздельные гистологии/HS branch;
- Tufts FAP CAR-T: 11 kg против 22 lb;
- CSU glioma CAR-T: 10 lb против 10 kg;
- Cornell oral SCC trametinib: confirmed diagnosis против prescreening;
- ePUSH First Coast: AVMA site против локальной страницы `Closed`;
- ORBIT Tufts/UMN: отдельная фаза или единый protocol;
- SOLID first-line: вернуть только CASE Boulder или сохранить паузу.

Они не решались самовольно.

## Тесты и production до сбоя

- `audit_matcher_checks.py` — **PASS**.
- Catalog loading regression — **PASS**: USA 115, Japan 14.
- Source-derived selection — **PASS**: 178/178 public reviewed, 200 retained reviews, 1860 cases.
- Selection parity — **PASS**: 358 canonical, 178 public, 1697 checks, 229 criteria; 21,360 disease parity checks.
- Static build — **PASS**: 45 страниц из 171 treatment opportunities.
- Production sync — **PASS**: 178 matcher IDs, 7,835 internal links.
- Audit unit tests — **90 tests, OK**.
- Обязательные nondaily/nonmanual архивные regression fixtures подключены через sparse checkout.
- Шесть GitHub Actions runs для data commit завершились `success`.
- Live production проверен реальным UI: USA 115, Japan 14; Ghent и Utrecht присутствуют, Edinburgh отсутствует.
- Source inventory, catalog sanitation, gap review и `git diff --check` — **PASS**.
- Строгий receipt validator остаётся **INCOMPLETE**: 51 coverage gap и 376 несовпадений working receipt с persisted daily state. Working receipt не выдан за завершённый audit.

## Остаток и точка продолжения

Нужно дочитать 39 доступных source blocks, сохранить 9 внешних блокеров, разобрать 37 `OPEN_AVAILABLE` issues и получить 7 решений Юли. Затем повторить strict receipt/gap validation, архивные regressions, production verification и terminal gate.

Опубликованный resumable checkpoint `segment-recovery-58-pettrials-validation` содержит baseline, working review, receipt, gap review и preview с **143/191** достаточными источниками. Аудит остановлен честно как **INCOMPLETE / runtime_failure** и не отмечен выполненным.
