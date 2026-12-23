# Vet Trial Finder — recovery аудита за 23 декабря 2026

Логический run_id: `daily-20261223T030419-0500-1c0c7cc1`. Recovery-attempt начат в 06:36 EST после штатной остановки основного исполнителя в 06:00. Исходный проверенный snapshot восстановлен без изменения прежних дат запросов и клинических решений.

## Состояние в 06:40 EST

Recovery-claim опубликован и проверен на удалённом `main` (`22375a0d93cb346a886bf4db9539e6189bb942ed`). Восстановлены baseline, execution review и working receipt из `segment-21-final-resumable`; обязательный preview реально запущен.

Все 31 источника, у которых к дедлайну не было индивидуального решения, теперь получили честную строку учёта по уже сохранённым прямым попыткам или persisted route restrictions. Ни один search result не засчитан посещением, ни один неуспешный маршрут не назван клинически достаточным. Число отсутствующих source decisions уменьшилось с 31 до 0. Доказательства и конкретные невыполненные шаги сохранены; это не повышает clinical sufficiency.

Текущий preview: **FAIL / INCOMPLETE**. Достаточны 82 из 193 источников; 60 вопросов остаются открытыми или внешне заблокированными (2 resolved, 20 open available, 40 blocked). `missing_official_routes={}`. Остаются проверки сроков набора, разрешённые protocol-level действия и исправление связей индивидуальных gap rows. Каталог и production в этом recovery-блоке не менялись. Outreach отсутствует.

Предыдущий полный отчёт основного исполнителя: [attempt 1 report](../attempt-1c0c7cc14f59404a936fdc01db2dc4d7/report.md).

Работа продолжается; этот checkpoint не является COMPLETE.


## Recovery block R2 — direct official rosters (06:42–06:50 ET)

- **Ohio State:** actual current roster, December 2026 PDF and all seven oncology cards opened. Three exact treatment matches already exist (`osu-oral-melanoma`, `osu-sts-mic-nk`, `osu-osa-ai-sbrt`); four cards are observational/diagnostic or standard-surgery research. New catalog changes: **0**.
- **Oregon State:** one current lymphoma microbiome study, observational sampling during owner-paid standard chemotherapy; exact nonmatchable record already exists. New catalog changes: **0**.
- **Veterinary Cancer Society:** current page is an outbound resource index, not an individual protocol roster; its named resources remain separately accountable sources.
- **MIB Agents:** page became reachable, but it is a directory labeled “Updated March 19, 2024”; its listings cannot independently prove current recruitment and still need primary reconciliation.
- **ANZCVS:** permitted exact route again returned HTTP 500; the known held document-library route was not requested.
- **Selvax:** official page confirms a phase 1/2 “Heeler Study” expected in Q4 2026, but publishes no named university, eligibility, owner contact, costs or live intake. It remains pending evidence and was not activated.

Search-result snippets were not counted as visits. No user-facing data change was justified by this block.


## Recovery block R3 — ORBIT, Ghent and Zurich (2026-12-23T06:54:16.673359-05:00)

- **ORBIT:** direct current Minnesota and Tufts pages confirm the same Phase 2 VSV + anti-PD-1 protocol at two enrolling sites. The existing canonical record was updated with the Tufts site, its 10 kg minimum, local funding limits and `clinicaltrials@tufts.edu`; no duplicate trial was created.
- **Ghent:** the previously timed-out Nanobody fluorescence-guided carcinoma referral page was directly opened and remains recruiting; the exact canonical record already exists.
- **Zurich:** direct PET-CT and post-radiotherapy hormone-monitoring pages are diagnostic/monitoring studies, not new treatment opportunities.

Catalog changes in this block: **UPDATE 1 / NEW 0**.


## Recovery block R4 — Purdue, Penn and Cornell discrepancy (2026-12-23T07:06:06.043286-05:00)

- **Purdue:** current master plus tumor-ablation and bladder pages were opened directly; the named roster maps to existing records. The three ablation trials and cPD-L1 combination are explicitly enrolling; the earlier monotherapy is explicitly completed.
- **Penn:** the official recruiting archive and current index map to existing records. A broad recruiting label was not allowed to override the more specific CAR-iNKT hold evidence.
- **Cornell:** a current page again advertises the implantable epidural-port study for cancer pain. Two inactive duplicate supportive-care records exist; activation/consolidation is left visible for Yulia because this is a medical/editorial scope decision, not a technical data correction.

Catalog changes in this block: **NEW 0 / UPDATE 0**.


## Recovery block R5 — Penn, MSU and unresolved LSU (2026-12-23T07:09:59.796076-05:00)

- Full-protocol reviews closed with direct official pages: **Penn feline OSCC** and **MSU CHOP/LOPP T-cell lymphoma**.
- The complete current MSU oncology roster now maps to five existing canonical records; protocol-specific gaps for other MSU studies stay open separately.
- **LSU SCC remains unresolved:** the current hospital roster omits it, while an official May 2026 article calls it ongoing. Search output was not treated as a visit, and no unsupported status change was made.

Catalog changes in this block: **NEW 0 / UPDATE 0**.


## Recovery block R6 — MSU exact protocols (2026-12-23T07:14:05.039941-05:00)

- The exact current MSU protocol for **metastatic feline mammary carcinoma** was opened and fully reconciled, including eligibility, imaging/treatment schedule, funded items, owner-paid unrelated care and contact.
- Exact current CMP-002 and histiocytic-sarcoma quasiorganelle pages were also opened and preserved as direct protocol evidence; no search-only result was treated as a visit.

Catalog changes in this block: **NEW 0 / UPDATE 0**. One full-protocol issue was resolved.


## Recovery block R7 — CSU and production readback (2026-12-23T07:18:18.841255-05:00)

- The full-protocol issue for **CSU engineered T cells in soft-tissue sarcoma** was resolved: the current institutional roster and detailed registry purpose establish the active cohort as STS despite the legacy title mentioning osteosarcoma.
- The **CSU glioma CAR-T/verdinexor** issue remains open because two current CSU pages materially disagree on mandatory biopsy and whether the owner pays $1,000. No cheaper interpretation was silently selected.
- Production readback succeeded: live `matcher/trials.json` has **180 records**, exactly matches the generated local SHA-256, and ORBIT now includes both Minnesota and Tufts.

Catalog changes in this block: **NEW 0 / UPDATE 0**. One issue resolved; one institutional discrepancy remains explicit.


## Recovery block R8 — WSU site reactivation (2026-12-23T07:23:57.205865-05:00)

- Direct HTTPS reads of the current WSU clinical-studies roster and exact participant protocol confirmed that **Pullman is actively enrolling** the same multicenter local T-cell-engager STS study already represented by record `wsu-sts-local-immunotherapy`.
- The canonical record was updated rather than duplicated: WSU and VRCCO remain separate active sites with their own tumor-size criteria, funding and contacts. The hidden VRCCO duplicate stays hidden.
- The source-derived selection signature and focused multicenter regression were updated. Matcher JS/Python selection, logic, loading, production-sync, evidence-key and full static-site gates all pass, including the required historical fixtures.

Catalog changes in this block: **NEW 0 / UPDATE 1** (`wsu-sts-local-immunotherapy`). Production verification is pending publication of this candidate.


## Recovery block R9 — Ethos exact protocols and WSU production (2026-12-23T07:31:42.249076-05:00)

- Production now serves the exact post-R8 matcher artifact: SHA-256 `7a4300a6f64c43be3186c6a39c8f615b917f8471ef32834b6e31708d8e45c500`; the WSU record contains both Pullman and Bend.
- Actual current Ethos and Metropolitan pages fully resolved SOLID-Relapse. Atlantic and SAGE were removed from that protocol because the current sponsor roster no longer lists them; Akron and Cleveland remain independently confirmed.
- ePUSH remains open only for roster reconciliation. MIMIC remains open because two simultaneous official Ethos pages conflict on eligible cancer scope and whether care is subsidized or fully funded; no medical/funding expansion was inferred.

Catalog changes in this block: **NEW 0 / UPDATE 1** (`ethos-solid-relapse`).


## Recovery block R10 — University of Tokyo IDO1 (2026-12-23T07:37:10.293504-05:00)

- The current University of Tokyo page, current JVCS listing and exact JVCS-CT001 investigator PDF were actually opened/read. They agree on one active canine bladder-cancer epacadostat protocol through 18 October 2027.
- Exact eligibility, 14-day washouts, Monday attendance, owner-paid routine testing, study-paid drug limits and contact were reconciled. The existing matcher record already contained the strict protocol facts; its verification date was refreshed without broadening eligibility.

Catalog changes in this block: **NEW 0 / UPDATE 1** (`jp-tokyo-canine-bladder-ido1-inhibitor`, verification refresh).


## Recovery block R11 — Gamgee funding correction (2026-12-23T07:38:33.604372-05:00)

- The current sponsor trial page still recruits Australian dogs with mast-cell cancer only; it publishes no clinic roster or complete cost allocation.
- Gamgee's dated company announcement confirms that the investigational vaccine itself is supplied at no cost. The catalog now says **partially funded** and leaves biopsy, sequencing, ordinary veterinary care and travel visibly unconfirmed. No osteosarcoma cohort or unnamed site was inferred.

Catalog changes in this block: **NEW 0 / UPDATE 1** (`au-gamgee-personalized-mrna-vaccine`). The full-protocol issue remains open for named sites and complete cost/eligibility allocation.


## Recovery block R12 — LSU contradiction and Hokkaido external gap (2026-12-23T07:42:58.199439-05:00)

- **LSU SCC remains unresolved:** the actual current hospital roster omits it, while LSU's actual May 12 article explicitly calls it ongoing. A search result reproduces a detailed exact protocol, but the page did not open and direct HTTPS returned 503; it was not counted as a visit and no status/funding claim was changed.
- **Hokkaido anti-PD-L1 remains current:** the actual current hospital page confirms recruitment, lung-metastatic oral melanoma scope, repeated visits/testing and investigator contact. Because that exact official notice does not publish strict eligibility or cost allocation and links no fuller current protocol, the remaining gap is now classified as externally **BLOCKED**, with a dated recheck instead of a fictitious immediate action.

Catalog changes in this block: **NEW 0 / UPDATE 0**. The block improves source accounting without hiding either external gap.


## Recovery block R13 — OncoFAP closure and two scope gaps (2026-12-23T07:48:19.666478-05:00)

- **OncoFAP-MMAE closed for matching:** a newer dated University of Milan report (July 10, 2026) says the Phase I-II study finished after eight treated dogs. The older undated participant page remains online but does not establish a later cohort. Historical protocol and funded procedures remain documented; the current matcher record is removed.
- **Gamgee requires Yulia's decision:** two actual current sponsor pages conflict. The trial landing page is MCT-only, while the sponsor's vaccine guide explicitly accepts registrations for MCT and osteosarcoma. No automatic broadening was made.
- **Yamaguchi anti-CD20 externally blocked:** current pages confirm the program and contact, while the exact historical protocol confirms the B-cell/CHOP/rescue identity. Current strict eligibility, exact sites and owner costs are not publicly provided.

Catalog changes in this block: **NEW 0 / UPDATE 1** (`eu-it-unimi-oncofap-mmae`, closed/inactive). Historical selection fixtures are retained and now verify that the inactive record never matches.


## Recovery block R26 — current protocol reconciliation (2026-12-23T08:25:21.688596-05:00)

- Illinois: opened the current master plus exact JEN-101/radiation, SBRT/hydrogel, Z-007 and feline OSCC PDFs. The generic OSA umbrella record is now explicitly historical; the old bexagliflozin feline watch record remains distinct and inactive from the current metformin protocol.
- CSU: current roster again lists the intranodal B-cell lymphoma study. The record now says that, but stays hidden because the linked detail page was inaccessible and current strict eligibility/costs are not public.
- Virginia Tech lymphoma ctDNA and Cornell feline GI lymphoma cfDNA: project identity is current, but current owner intake/cost allocation is not publicly established; both are external evidence blockers, not live matches.
- Penn historical anti-PD1 UC and the distinct current radiation/gilvetmab trial were reconciled. Purdue biodynamic-imaging OSA recruitment, criteria and $1,000 credit were reverified.

Catalog changes in this block: **NEW 0 / UPDATE 2**. Deadline review: 6 additional rows completed and 3 moved to evidence-complete external blockers.


## Recovery block R27 — current programs and historical watches (2026-12-23T08:32:07.555219-05:00)

- Reviewed exact official CSU glioma/BARC, UC Davis, Missouri, Wisconsin, Kyrexa, SLU, Utrecht, Ljubljana, Bari, Zurich, CimCure, Oniris, Nicosia, Vivesto, VRCCO, Frégis, Akston/Purdue and PETcura pages.
- Corrected two misleading classifications: Zurich sinonasal radiotherapy is a current service/access signal, not a currently listed sinonasal trial; Frégis Dissectron/CUSA liver surgery is a current owner-paid treatment service, not an experimental study.
- PETcura's current limited multicenter enrollment was reverified at protocol level, including nine cities, specimen/laboratory requirements, exclusions, dosing course and split funding.
- Historical pilots and completed projects were closed out without hiding unresolved external gaps. Eight rows remain explicit external-evidence blockers because current capacity/intake/cost details are not published.

Catalog changes in this block: **NEW 0 / UPDATE 2 / VERIFY 1**. Deadline review: 14 additional rows completed and 8 moved to evidence-complete external blockers.


## Recovery block R28 — final deadline rows (2026-12-23T08:38:21.649720-05:00)

- Cornell's current participation page confirms the feline GI lymphoma dietary study as supportive/nutrition research, not an anticancer treatment match.
- MediPaws Sydney explicitly remains actively enrolling University of Melbourne project 35274; major eligibility and the free-vaccine/owner-paid-standard-care split were reverified. Zhejiang's official VJT301 recruitment announcement was also reverified.
- The Wisconsin pevonedistat protocol and Turin CSPG4 protocol were read in full, but neither publishes a current December 2026 capacity statement. UGA, UNAM, JSAMC and UFPel exact routes failed to open; their search results were not counted as visits. SLU and Calusa/UConn still lack an opened owner-facing protocol with sufficient current details.

Catalog changes in this block: **NEW 0 / VERIFY 2**. Deadline review now has **0 executor-unfinished rows**; the remaining unknown facts are explicit external evidence blockers, not silently completed clinical checks.


## Recovery block R29 — four open protocol issues (2026-12-23T08:41:13.346084-05:00)

- CSU CAR-T/verdinexor: the current institutional page still conflicts with the current registry copy on mandatory biopsy/radiation and $1,000 versus full coverage. No dated supersession exists; the strict disclosure remains and the factual gap is externally blocked.
- Ethos MIMIC: two current official pages still conflict on OSA-only versus broader malignancies and subsidized versus fully funded care. Both list San Marcos and Houston; the narrower scope remains in use and the conflict is blocked pending a superseding protocol.
- Gamgee: the current sponsor guide explicitly accepts MCT and osteosarcoma registrations while the actual enrollment page remains MCT-only. This is a medical/editorial scope choice for Yulia; no silent expansion was made.
- KV9: the existing feline-access hold remains. No unequivocal current approval/site evidence was found, so the dog-only scope is preserved and the factual gap is blocked.

After this block, **OPEN_AVAILABLE = 0**. One explicit owner decision remains; the other three conflicts are externally blocked with no permitted immediate step left.


## Recovery block R30 — source-level closure reconciliation (2026-12-23T08:45:30-05:00)

- Closed six already-performed source follow-ups without converting external gaps into verified facts: Minnesota ORBIT, VRCCO, SLU OXC-101, both Ethos source inventories, and Penn urothelial gilvetmab/radiation.
- Minnesota and Tufts official ORBIT pages were independently opened and compared; their site-specific weight thresholds differ, while restricted unpublished Minnesota protocols remain an explicit external gap.
- The current VRCCO page confirms the active soft-tissue-sarcoma T-cell-engager study already represented by the merged multicenter record. Penn's current roster separately confirms radiation plus gilvetmab and keeps it distinct from the historical anti-PD-1 pilot.
- The earlier exact SLU OXC-101 project ended in December 2025; the current catalogue publishes no patient-level intake protocol. The two current Ethos MIMIC pages remain mutually inconsistent on cancer scope and funding, so that conflict remains BLOCKED.

After this block, source rows with a still-permitted action decreased from **64 to 58**. Gate preview remains structurally valid with **errors = 0**, **missing_official_routes = {}**, 12 resolved issues, 49 externally blocked issues and one owner decision.


## Recovery block R31 — R30 source-mapping correction (2026-12-23T08:51:30-05:00)

- Corrected two source-review text assignments caused by non-unique placeholder wording in the local R30 edit: the Penn finding is now attached only to the Morris/Penn source, and the VRCCO finding only to the VRCCO source.
- Restored the unchanged restricted-route findings for `br-usp-fmvz-clinical-recruitment-news` and `usa-nci-comparative-oncology-trials`.
- No catalog, matcher, clinical decision, issue state or source action count changed. This is an accounting-only correction; R30 remains an immutable historical checkpoint and R31 supersedes its working ledger.


## Recovery block R32 — exhausted official source routes (2026-12-23T08:54:00-05:00)

- Closed six source-level searches whose permitted official and independent routes had already been exhausted: Adelaide/FIDO, ANZCVS, Selvax, ACTREC, The Cancer Vet and UPM Malaysia.
- None was promoted to a current trial. Adelaide redirects to a general page; ANZCVS returned HTTP 500; Selvax names a study but not its university or intake details; ACTREC and The Cancer Vet publish no named patient protocol; UPM's overview is dated 2015.
- All remaining facts stay explicit external gaps. No search result was counted as an official visit, no outreach occurred and no absence/closure was inferred from a missing page.

Source rows with a still-permitted action decreased from **58 to 52**.


## Recovery block R33 — non-protocol source closures (2026-12-23T08:57:00-05:00)

- Closed six already-reviewed source searches that did not publish a current owner-facing treatment protocol: IVRI staffing/historical projects, VSSO retrospective data collection, Immuvera development documents, SGGW preclinical research, Auna's general study explainer and VOS routine commercial care.
- No trial was activated or removed. Published research and commercial service were not misclassified as enrollment, and unresolved unpublished/current-capacity facts remain external gaps.

Source rows with a still-permitted action decreased from **52 to 46**.


## Production readback R34 (2026-12-23T08:55:37-05:00)

- Direct HTTPS read of `https://vettrialfinder.com/matcher/trials.json` succeeded with **179** public records.
- Production SHA-256 `a9905012b5e7cce2da0435b40ef25bf3883511320a505d3119b04d476c19e4d9` is byte-identical to the locally generated matcher artifact.
- Frégis is correctly exposed as an owner-paid current surgical service rather than an experimental recruiting trial. The Melbourne/MediPaws HSA vaccine record carries the December 23 verification and the free-vaccine/owner-paid-standard-care split.
- Zurich sinonasal and Cornell dietary GI-lymphoma rows are correctly absent from the public matcher artifact because they are nonmatchable/supportive records.


## Recovery block R35 — strict receipt/inventory reconciliation (2026-12-23T09:02:00-05:00)

- Corrected the working receipt's attempted-source total from 160 to the actual **163** and attached the already-saved direct official routes/timestamps for MSU, Penn and WSU.
- Mechanically synchronized only the five persisted audit fields (`last_audit_run_id`, sufficiency, processing completion and two checked timestamps) for opened sources into `data/source_inventory.json`.
- `validate_source_inventory.py` passes for all **193** sources. Strict receipt validation now has **0 accounting errors**; it remains honestly **INCOMPLETE** with **107 coverage gaps**.

This clears bookkeeping drift but does not claim clinical completeness or reduce any external gap.

The mandatory full matcher regression suite passed after the inventory synchronization, including archived historical fixtures, source-derived selection, Python/JavaScript parity, production sync and matcher logic (**179 public records; 21,480 parity checks**).


## Recovery block R36 — current UTSW, NC State and BluePearl rosters (2026-12-23T09:05:00-05:00)

- Opened the current official UTSW roster and Study 5 PDF, NC State oncology roster plus exact XCSgel/PIVOT-C/UCC/mammary pages, and BluePearl's complete current list plus exact Paccal HSA page.
- NC State XCSgel, PIVOT-C and mammary INSPIRE remain current through 2027. The UCC page remains linked but still publishes the expired September 30, 2026 cutoff; it stays nonmatchable without an inferred extension.
- BluePearl calls Paccal fully funded and active until 2026, while the later sponsor result says the dog study completed. UTSW's master says dogs and cats for Study 5 while its exact brochure describes dogs. Both conflicts remain externally blocked.

Source rows with a still-permitted action decreased from **46 to 43**. No catalog change was justified.


## Recovery block R37 — Hopkins, Penn Atherton and Wisconsin (2026-12-23T09:10:00-05:00)

- Opened the current Johns Hopkins CIGAT roster: osteosarcoma, brain-cancer and Kubanda mammary cohorts are recruiting; HSA is closed and lumps-and-bumps is complete.
- Opened both the current Penn Cancer Center roster and Atherton laboratory page; both independently confirm STEAP1-positive histiocytic-sarcoma CAR-T, including hemophagocytic exclusion, study-funded manufacture/treatment/monitoring and owner-paid screening.
- Wisconsin's exact September 2025 roster and named 2026 protocol documents do not establish a complete December 2026 roster. That capacity gap remains externally blocked.

Source rows with a still-permitted action decreased from **43 to 40**. No catalog change was required because the canonical rows already preserve these status distinctions.


## Recovery block R38 — UGA B-cell lymphoma IVP (2026-12-23T09:12:00-05:00)

- Direct HTTPS read of the exact official UGA page confirms that the oral investigational veterinary product study for untreated primary large B-cell lymphoma is **currently OPEN**.
- Reverified age/weight and treatment-naïve criteria, daily home dosing, 84-day follow-up schedule, contacts and the covered initial screening/follow-up/IVP limits.
- Refreshed the existing canonical record `uga-bcell-ivp`; no duplicate was created and the investigational product identity was not guessed.

Catalog changes: **NEW 0 / UPDATE 1**. Source rows with a still-permitted action decreased from **40 to 39**.

Production readback completed at **09:11:41 ET**: live matcher JSON has 179 records and is byte-identical to the local artifact (SHA-256 `5ab4270ecf751700ed11feac3b17c9aebfbbd81bd820c21da44b8e5a429c5796`). The live `uga-bcell-ivp` record contains the December 23 verification and 84-day protocol details.


## Терминальная контрольная точка recovery — 23 декабря 2026, 09:36:42 ET

Статус попытки: **STOPPED / INCOMPLETE** по фактическому лимиту времени. Это не `COMPLETE`: recovery-дедлайн `2026-12-23T14:36:25.648929+00:00` достигнут, а внешние пробелы и одна редакционно-медицинская развилка остаются. Логический `run_id` сохранён: `daily-20261223T030419-0500-1c0c7cc1`.

- Источники: 193 в receipt; 163 реально открыты; 93 дали достаточный контент.
- Строгая проверка receipt: 0 ошибок учёта, 107 видимых coverage gaps.
- Оставшаяся очередь: 39 действий по источникам и 133 действий по leads.
- Issues: 12 `RESOLVED`, 49 `BLOCKED`, 1 `OWNER_DECISION`.
- Deadline review: 291 `completed`, 67 `external_blocker`, 0 `executor_unfinished`.
- `missing_official_routes = {}`; поисковая выдача не засчитывалась как посещение официальной страницы.
- Полный regression suite прошёл, включая обязательные архивные fixtures и 21 480 Python/JavaScript parity checks.
- Production проверен напрямую: 179 записей, локальный и live SHA-256 совпадают — `5ab4270ecf751700ed11feac3b17c9aebfbbd81bd820c21da44b8e5a429c5796`.
- Никакого outreach не выполнялось.

За recovery подтверждены и опубликованы технические/data-изменения по ORBIT, WSU, Ethos, Tokyo, OncoFAP, Zurich, Frégis, Cornell, Melbourne/MediPaws и UGA; спорные статусы и пользовательские формулировки не расширялись без основания. Последнее live-изменение — актуализация открытого UGA B-cell lymphoma IVP protocol.

### Решение Юли по Gamgee

Текущая enrollment-страница принимает только MCT, а актуальный sponsor guide называет MCT и osteosarcoma. Нужен выбор:

1. оставить запись только MCT до появления фактической OSA enrollment-страницы; или
2. добавить OSA только как prescreen с явным предупреждением о конфликте источников того же спонсора.

До решения сохранён более узкий вариант MCT-only.
