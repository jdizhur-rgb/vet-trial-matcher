# Ежедневный аудит Vet Trial Finder — 29 декабря 2026

**INCOMPLETE — восстановленный проход остановлен по фактическому deadline, без присвоения COMPLETE.**  
Логический run: daily-20261229T030403-0500-6695aecb.  
Recovery attempt: 4cc7a4d535b344488afebed5ed685914.  
Первичный проход начат 03:04 ET, recovery принял тот же run в 06:35:58 ET; предельное время recovery 09:35:58 ET. Новый независимый audit не запускался. Все ранее сохранённые фактические даты и evidence сохранены.

## Результаты и опубликованные изменения

1. FAM010 / AVMA VCT26005998: подтверждено продление до 28.02.2027, опубликовано основным исполнителем вместе с двумя новыми официальными source inventory (HUJI, UNLPam). [Коммит данных](https://github.com/jdizhur-rgb/vet-trial-matcher/commit/a304fbc1a5cba14cfaec73c38702c7c8eec6582b).
2. Texas A&M, IACUC2019-0407 / StudyPages 524857, mast cell tumor acid-suppressant: на точном источнике подтверждено завершение набора, запись `tamu-mct-acid-suppressant` исключена из публичного подбора, canonical история сохранена. [Коммит](https://github.com/jdizhur-rgb/vet-trial-matcher/commit/d38a5d938de58594fd71681a6f5e47064a4d78a2).
3. Новых протокольных matchable trials с достаточной доказательной базой сегодня не подтверждено. Не активировали недатированные, закрытые, диагностические, preclinical, исторические, коммерческие без trial и спорные дубли.
4. Production сверено после исправления: deploy workflow 52528853214, все 6 jobs, реальные HTTP 200 `/matcher/trials.json`, versioned matcher.js, index.html и проверка SHA256; browser matching Dog/any cancer USA 115, Japan 14; TAMU закрытая запись отсутствует. 177 публичных записей (169 treatment, 8 treatment-access), 360 canonical. [Боевой сайт](https://vettrialfinder.com/matcher/), [production readback](recovery-production-readback-33.json).
5. Повторён обязательный архивный regression suite: nondaily/nonmanual fixtures, DAILY_MATCHER_CHECKS_PASS, 1701 JS checks / 231 criteria, 2040 независимых cases, 21240 Python disease checks, build + production-sync 7978 links. [Лог проверок](matcher-checks-final.log). Sparse checkout не распаковывал исторические daily/manual audit-runs; архивы не удалялись.

## Покрытие — итоговые метрики

- Реальные попытки: **204/204** источников (не приравниваются к достаточному покрытию).
- Достаточные строгие: **98/204**, 106 пробелов: 105 внешних и 1 исполнительский. Обработаны доступные шаги по 203 источникам из 204; strict gate всё ещё INCOMPLETE.
- Доступные действия gate: **69**, включая unaccounted UChile и remaining discovery work. Всего 333 leads: 236 с текущими решениями, 97 остались inherited-only. Полный список в preview, не исключён из отчёта.
- Валидация gap review PASS, inventory validation OK, checkpoint verified, no gate errors; статуса COMPLETE нет.

Все 360 canonical записей календарного прохода обработаны: 256 завершённых, 93 внешних пробела, 11 спорных. Это не значит 360 подтверждений текущего набора. 94 protocol issues в 74 trials: 83 BLOCKED, 11 OWNER_DECISION. Категории внешних protocol issues: recruitment 7, eligibility 15, funding 3, source access 44, sites 12, identity 2.

Gate не финализирован, queue не обновлена. Missing official route — UChile exact `https://medicina.uchile.cl/noticias/245361/tras-una-nueva-alternativa-biotecnologica-para-tratar-el-carcinoma-mamario`: в нынешнем receipt нет настоящей попытки на этот exact URL, route held; фактический независимый UDP LacApta семинар и ANID award получены, не подтверждают набор. Центральная копия 403, обход не выполнялся. Поиск — не посещение. Ошибок в preview нет, но INCOMPLETE требует не обозначать COMPLETE.

## Что ещё проверено

- AVMA: актуальная полная выборка 451 oncology entries (377 Completed, 3 Completed Results, 11 Suspended, 59 Recruiting, 1 Pending). 58 из dedicated recruiting списка поимённо сопоставлены; UW PTCL VCT26005953 в общей выборке Recruiting, отсутствует в dedicated Recruiting, exact page без active badge (17.04.2026–24.04.2028), спор оставлен. 391 nonactive rows не заявлены как индивидуальные посещения; отдельно проверены отсутствующие canonical VCT. COTC034 VCT24005829 NYR центральный; Tufts active funded amputation, UC Davis observational conditional funding, Purdue paused, screening $100; не объединяли локальные условия.
- CSU обследованы 40/40 текущих карточек, 29 canonical индивидуально; девять завершённых AVMA и 12 старых 404 без автоматической смены статуса. UC Davis 36/36 (две страницы), 11 cancer rows/10 canonical; pituitary endocrine VCCT-26-018 операция покрыта, опухолевая злокачественность не подтверждена; отдельный biopsy-only cutaneous lymphoma. Penn current six exact plus HCC, B-cell CAR-T, bendamustine completed; exact independent trials checked. UW, MSU, NCSU, UF, Tufts, Purdue, Ethos, VOS, Illinois, UTSW и прочие primary — детали в source review; не переносили условия одного сайта на другой.
- Особые исследования: Penn glioma schedule/fees конфликт, NCSU IL12 local cutoff elapsed vs registry, WVS/North County VGS002 и ePUSH First Coast Open/Closed, SOLID Akron duplicate, LEAH Ohio не подтверждает CAR-T intake; Akston Purdue AKS619d CLOSED / M029 safety; TheraJan EGFR/HER2 12 approved sites ≠ 10 open, VCCS $995 vs consent $695; QBiotics будущий registration trial; Immuvera NEBULA 30 собак POC без named current sites; CCA старые Immunocidin/MO IL12, SLU old OXC101 vs 2026–30 research, FAPESP NDV-GFP planned 20 dogs, ONVEX planned.
- Европа: восемь DVG PDF реально прочитаны, конфликт Zurich feline FLASH funding, STS intact/no scar vs current local dog/cat/re-excision, January FISS не объединён с ADAM12; MCT camera/PET/HS samples не лечение. ESVONC 31 и Oncowaf 26 поимённых строк; Murdoch coming soon не набор; Benno UCC secondary details vs sponsor first dog early 2027, CRIG feline eVim future. Utrecht PEG-L-asparaginase full June 2024, brain holmium / OSA tissue closed Sep 2024, oral SCC PDT / OSA viral recruitment ended Jan 2026; отдельный injection access. 
- Международные: UCM mammary 2025 уже canonical; CUVS funded curcumin tolerability не anticancer trial; ENVT feline sterilization survey; Clinaxel все опубликованные oncology rows Ended; JASMINE DLBCL paused, nasal RT unnamed; Maeda old FAQ 2021 и 2026 sorafenib results; Vaxleukin-15 commercial approvals not new trials, OnCur Taiwan reported permit and regulator unavailable, 120 LOI не verified sites. PetCura IIT прежний, 9/12 unnamed sites; Dongjun diagnostic page не текущий набор. IVRI DBT job notice; Hifas 30 dog randomized adjunct research no dates, не доказанная эффективность. 
- Secondary VetTrials: все 292 cards, 106 oncology/cancer индивидуально сопоставлены; PetTrialFinder paywall не использовали; VSSO четыре data/outcomes не лечение; PetTrials seven cards, UQ existing, Murdoch checkpoint combination watch. Доказательства полного source processing и individual dispositions в опубликованных checkpoints. Ни сообщений, ни звонков, ни outreach.

## Передать Юле (не изменено автоматически)

- **full_protocol:ncsu-liver-inspire** — Юле: как учитывать опухоли печени >3–8 см и полости в опухоли при расхождении критериев NC State INSPIRE и AVMA?
  - Варианты: Сохранить местные 1–8 см и индивидуальную проверку условий клиникой / Ввести отдельную предварительную проверку для >3–8 см и опухолей с полостями
  - Влияние: Влияет на допуск собак с опухолями больше 3 см и с полостями.
- **full_protocol:csu-brain-cart-verdinexor** — Юле: как отражать доступность для биопсии при необязательной самой процедуре и несовпадающий минимум веса (локально >10 lb, AVMA >10 kg)?
  - Варианты: Retain current >10 kg and neurosurgical prescreen, mark two official conflicts / Use qualified local >10 lb and individual screening for 10 lb–10 kg, explicit conflicting registry and conditional biopsy
  - Влияние: Influences eligibility of dogs between 10 lb and 10 kg and dogs with difficult surgical access; local updated criteria and registry are incompatible.
- **full_protocol:uf-hsa-vaccine** — Which recruitment calendar should be retained when current AVMA header and Schedule contradict each other?
  - Варианты: Retain registry Completed/nonmatchable and report inconsistent UF invitation and study-end label / Represent recruitment as unconfirmed with explicit official conflict; keep out of active matching until a dated correction
  - Влияние: Public availability and interpretation of study-end versus enrollment end.
- **full_protocol:umn-glioma-nanoparticle-gene** — How should randomized surgery+RT arm without nanoparticles be represented?
  - Варианты: Qualify existing nanoparticle description with three registry arms; keep existing conservative selection / Use neutral resection plus randomized nanoparticle and/or SRT description pending institution confirmation
  - Влияние: Owner expectation of actual assigned therapy and protocol description; no assumption about eligibility.
- **full_protocol:umn-glioma-zika-autologous-vax** — Which vaccine schedule may be shown for this exact cohort?
  - Варианты: Keep previously verified local schedule with explicit unresolved registry disagreement / Use qualified wording indicating registry three postoperative doses and prior local pre/post schedule; do not assert a current timeline
  - Влияние: Owner expectation of actual assigned therapy and protocol description; no assumption about eligibility.
- **full_protocol:wisc-ptcl-90y-nm600-rpt** — Юле: сохранять прежний recruiting+prescreen либо временно пометить набор неподтверждённым / скрыть из подбора, пока официальная коллизия не разрешится?
  - Варианты: Retain prior Recruiting with required prescreen and original evidence date / Mark recruitment unconfirmed and temporarily hide from matching until dated local confirmation
  - Влияние: Patient matching availability for exact UW PTCL cohort.
- **full_protocol:illinois-feline-oscc-sbrt-olaparib-bexa** — Юле: оставить противоречивый возраст только во внутренней истории исторического bexagliflozin протокола либо явно убрать возраст из архивной карточки? Текущий metformin отдельный >1 года. Не возобновлять набор без нового exact protocol.
  - Варианты: Keep contradictory age only in internal historical evidence, leave archived nonmatchable record / Explicitly suppress age in public historical record with note on conflicting editions, still nonmatchable
  - Влияние: Historical record presentation only; not a change to active clinical eligibility or metformin cohort.
- **full_protocol:lsu-scc-intratumoral-chemo** — Should the old still-public LSU SCC entry remain matchable pending current intake confirmation, or be temporarily hidden after omission from the current roster?
  - Варианты: Retain current matching with original verification date and required prescreen pending a current invitation / Temporarily hide from matching until current official enrollment is reconfirmed
  - Влияние: Controls whether the currently public LSU candidate appears in patient matching; no clinical enrollment claim is resolved.
- **full_protocol:tamu-feline-small-cell-gi-lymphoma-wart** — Keep the relapsed wording in the public title, or use the broader exact primary title (feline small-cell gastrointestinal lymphoma) while retaining prescreen and prior cohort notes?
  - Варианты: Retain relapsed in title and retain current existing notes/prescreen / Use exact broader StudyPages title without changing eligibility or matching
  - Влияние: Only public title accuracy and readability; no new patient cohort activated.
- **full_protocol:penn-glioma-flash-gilvetmab-2026** — Юле: сохранять три FLASH-сеанса по AVMA и прежней точной Penn карточке или отражать противоречие с текущим обзором Penn, где один сеанс?
  - Варианты: Сохранить три сеанса по точному AVMA и ранее прочитанной индивидуальной Penn карточке / Показывать число сеансов только после уточнения клиникой, сохранив запись исследования
  - Влияние: Меняет ожидаемое число процедур анестезии и визитов.
- **full_protocol:tufts-cotc034-osa-funded-amputation-2026** — Юле: сохранить отдельную UC Davis observational/nonmatchable при условной оплате ампутации, или рассматривать как treatment-access, аналогично Tufts, но с явными местными условиями? Центральный AVMA NYR, Purdue приостановлен.
  - Варианты: Сохранить текущую классификацию: Tufts treatment-access, UC Davis observational/nonmatchable / Пересмотреть UC Davis в отдельный treatment-access с условной оплатой, без объединения местных условий
  - Влияние: Калифорнийские владельцы могут увидеть или не увидеть условно финансируемую ампутацию; Purdue paused не показывать.

В том числе вне inherited clinical issue queue: коммерческие/адъювантные источники CANCV, OnCur, Hifas и ветеринарный endocrine pituitary surgical access; не считать новыми trials до редакционного решения. Benno, FAPESP, Murdoch и остальные сигналы без текущего протокольного набора остаются watch/blocked.

## Полные доказательства, состояние и оставшаяся работа

- [Первичный отчёт](https://github.com/jdizhur-rgb/vet-trial-matcher/blob/3d34139d8d2cd3268cf022c235d16eae88f4ec80/research/audit-runs/daily-20261229T030403-0500-6695aecb/attempt-6695aecb49c4437fb239a1296a2ef9ba/report.md), рабочая база восстановлена в новом attempt.
- [Календарный обзор](deadline-review.json), [source/issue/lead review](execution-review.json), [gap review](gap-review.json), [discovery intake](discovery-intake.json), [receipts](receipt-working.json), [журнал](../../../audit-control/2026-12-29.json).
- [Checkpoint 37, тесты и европейский блок](../segment-37-recovery-source/report.md); [38 — международные source rosters](../segment-38-recovery-source/report.md); [39 — оставшийся широкий source scope](../segment-39-recovery-source/report.md); [последний checkpoint](../segment-42-recovery-source/checkpoint.json), [полный gate preview и список доступных действий](../segment-42-recovery-source/execution-preview.json).
- Остаток по 69 доступным действиям: 58 inherited intake (проверить актуальные разрешённые exact primary/official alternatives), 8 независимых официальных маршрутов для конкретных leads, 1 поимённое сопоставление Langford roster и 2 действия по учёту UChile missing exact route; не путать внешние пробелы с невыполненными проверками. Все machine-readable списки, исходные captures, SHA256, timestamps и промежуточные отчёты сохранены. Gate не закрывался. В последнюю фазу до deadline перечитан уже сохранённый [Langford current roster](../discovery-capture-03.json): OSA — утилизационные опухолевые образцы/генетика, а не назначение иммунотерапии; второй набор — кардиологический. Из перечисленных funded projects — анатомия кошачьей печени на трупном материале и неонкологические исследования, glioblastoma biomarkers — диагностика. Формальное сопоставление с canonical и новая gate disposition не успели попасть в подтверждённый checkpoint, поэтому Langford остаётся среди 69 доступных действий.
