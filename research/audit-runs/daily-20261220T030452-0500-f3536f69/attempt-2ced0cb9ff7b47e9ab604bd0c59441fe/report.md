# Vet Trial Finder · итог recovery-аудита 20 декабря 2026

**DAILY GLOBAL WORK AUDIT — INCOMPLETE: recovery исчерпал установленное трёхчасовое окно.**  
Run ID: `daily-20261220T030452-0500-f3536f69`  
Recovery attempt: `2ced0cb9ff7b47e9ab604bd0c59441fe`  
Recovery начат: `2026-12-20T06:36:16.365707-05:00`  
Фактическая остановка: `2026-12-20T09:36:19-05:00`  
Последняя подтверждённая стадия: `sources`, checkpoint 21.

Среда и GitHub работали; остановка вызвана не сбоем среды, а исчерпанием реального recovery-deadline при наличии незавершённой доступной работы. `COMPLETE` не заявлен.

## Результат recovery

- Подтверждённый состав источников увеличен с **20 до 90 из 191**.
- Остаток source gap-review сокращён до **101** строки: **97** требуют дальнейшей работы исполнителя, **4** являются внешними блокерами.
- Execution gate: `CHECKPOINT_INCOMPLETE`, структурных ошибок **0**.
- `missing_official_routes`: `{}` — неучтённых обязательных маршрутов gate не обнаружил.
- Доступных следующих действий во всём frozen scope осталось **156**. Поэтому клиническая полнота за день не подтверждена.
- Frozen catalog остался **357** записей, публичная лечебная выдача — **177** записей. Подтверждённых data/technical изменений в recovery-блоках не возникло; deploy не требовался.
- Результаты поиска не засчитывались как посещение источника. Статусы площадок, сроки набора и локальные условия не переносились между центрами без прямого protocol-level подтверждения.
- Outreach не выполнялся. Исторические audit-runs не распаковывались целиком и архивы не удалялись.

## Что фактически проверено в recovery

### Реестры, университеты и центры

- Полностью классифицированы текущие страницы VCS, VSSO, Perseus, Dog Cancer Foundation, Clinaxel, Iowa State, Oregon State, Kansas State, Cornell, NC State, Missouri, Virginia Tech, Ohio State и UT Southwestern VROC.
- Сверены текущие oncology rosters и отдельные протоколы University of Florida, UF Neurology, University of Queensland/UQ VETS, University of Tokyo VMC, Yamaguchi University VMC, JVCS, Oniris, Vetmeduni, TheraJan, VetAgro Sup/CICV и Tottori University.
- Отдельно разобраны VSEC, VCCS Stamford, CASE, BARC, Kamogawa, Hokkaido, Liverpool DOG-FIGhT, UCM, MediPaws, WVRC Waukesha, Metropolitan Veterinary Hospital и Aurelius.
- Диагностические, наблюдательные, outcome- и infrastructure-страницы не превращались в лечебные trials. Исторические страницы без актуального owner intake не использовались как доказательство набора в 2026 году.

### Спонсоры и исследовательские программы

- Сопоставлены Vetigenics VGS-001/VGS-002/CHECKMATE-K9, Vivesto Paccal Vet, Ardent K9-ACV/CD200AR-L, Benno BTX001, CimCure, Vetarys, QBiotics, Selvax, Immuvera NEBULA, EVVIVAX, ProtectVac PT001, CANCV, Akston AKS-619d, ELIAS ECI и VetAgro WOOF-01/F1901.
- CaniVax/CaniVive, CureLab/ElenaVet, ValiRx, VMD Sciences, The Cancer Vet India, COE Estima и Aúna оставлены нематчируемыми там, где нет опубликованного именного протокола, площадки или окна набора.
- MT3, IVRI, Universidad de Chile/ANID, The Kids Perth и Australian Animal Cancer Foundation классифицированы как исторические, административные, доклинические или инфраструктурные источники, а не текущий набор собак.

### Принципиальные сверки

- Не смешаны различные anti-PD-1/PD-L1, vaccine, CAR-T, organoid, bladder, glioma и osteosarcoma ветви только из-за общего спонсора или учреждения.
- Для WOOF-01 двенадцатимесячная длительность набора не превращена в календарный deadline без даты начала.
- Для TheraJan список 12 USDA-approved administration sites не принят автоматически за 12 открытых площадок набора.
- Для VetAgro F1901 подтверждены oral melanoma/oral SCC, intratumoral схема, 10 визитов, шестимесячное наблюдение, площадка, контакты и покрытие расходов.
- Для University of Tokyo отдельно сохранены HS anti-PD-1, organoid-guided therapy, закрытый feline TCC lapatinib, canine bladder IDO1 и polymer-pirarubicin solid-tumor protocols.

## Что осталось

- **97 source-level блоков** всё ещё требуют прямой дочитки официальных roster/leaf/consent/PDF и точного сравнения с каталогом. Среди крупных остатков: AVMA, Auburn, CSU, Johns Hopkins, LSU, Michigan State, Minnesota, Penn, Purdue, Tufts, UC Davis, Georgia, Illinois, BluePearl, Wisconsin, Ethos, OVC, ESVONC/Oncowaf, Utrecht, Zurich, Milan, RVC, NCI и несколько японских/австралийских/европейских источников.
- **4 внешних блокера** остаются видимыми: Anivive (точные fallback-маршруты недоступны/удержаны), Paccal Vet owner site (двойной HTTP 503), Malaysia UPM VCO (таймауты/нет public local intake) и USP FMVZ (сохранённый запрет exact route). Недоступность не выдана за отрицательный результат.
- В clinical queue остаются нерешённые медицинские и редакционные противоречия, включая отдельные локальные статусы/критерии Auburn, Tufts, CSU, Cornell, First Coast, CASE Boulder и UF. Они не решались самовольно.
- До `COMPLETE` нужны оставшаяся source/discovery/clinical обработка, финальные строгие проверки с обязательными архивными regression fixtures, проверенный terminal gate и публикация итогового отчёта в одном CAS.

## Проверенная точка продолжения

Последний опубликованный resumable checkpoint: `segment-recovery-26-metropolitan-roster`. Он содержит рабочие review/receipt/gap/preview с **90/191** достаточными источниками. Gate показывает `CHECKPOINT_INCOMPLETE`, `errors: []`, `missing_official_routes: {}` и 156 доступных действий.

## Техническая проверка перед остановкой

- Обязательные исторические regression fixtures подключены через disk-safe sparse checkout.
- `python scripts/audit_matcher_checks.py` — **PASS**: matcher taxonomy/data, catalog loading, JS/Python selection parity, static build, production sync, routes и архивные regressions.
- Matcher/build показатели: 357 canonical records; 177 public opportunities, из них 171 лечебное исследование и 6 вариантов доступа.
- `python -m unittest discover -s scripts -p 'test_audit*.py'` — **90 tests, OK**.
- Побочный generated-date diff после build-check локально отменён и не публиковался как data-изменение.

Аудит остановлен честно как **INCOMPLETE / time_limit**. Он не отмечен выполненным.
