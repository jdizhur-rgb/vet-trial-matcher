# Ежедневный аудит trial-каталога — восстановление

Статус: **выполняется**.

- Логический запуск: `daily-20261217T030609-0500-91da948d`.
- Восстановление принято из подтверждённого checkpoint `segment-27-verified-recovery-plan`.
- Новый attempt workspace создан из зафиксированного snapshot; даты уже выполненных шагов сохранены.
- Preview после восстановления: `PASS` как checkpoint, итоговый статус `CHECKPOINT_INCOMPLETE`.
- Каталог на snapshot: 346 записей, 169 доступны для matcher.
- Остаток на момент восстановления: 50 доступных issue-действий, 144 source records с разрешёнными действиями и 47 deadline-проверок. Эти множества частично пересекаются и не суммируются.
- Внешние ограничения и недоступные маршруты остаются видимыми; запрещённые маршруты не запрашиваются.

Завершённый recovery-блок:

- повторно проверены 46 незаконченных календарных записей: прямые маршруты открывались только после preflight;
- 30 записей получили подтверждение текущей страницы без опубликованной даты закрытия набора;
- 16 записей зафиксированы как внешне заблокированные или недоступные исполнителю, без ложного утверждения о текущем статусе;
- из календарного блока осталась одна составная проверка `ethos-epush-hsa` по независимым площадкам; дату Waukesha на другие площадки не переносили;
- preview после блока: ошибок учёта нет, `deadline_available_remaining = 1`.

Публикация изменений публичного каталога в этом блоке не требовалась.

Следующий законченный блок:

- полностью обработаны восемь текущих source rosters: NC State oncology, CASE BI705564, EVVIVAX, CimCure, Vivesto, Canine Cancer Alliance, BVSC Foundation и ANZCVS Oncology;
- семь найденных treatment identities сопоставлены с существующими карточками, неонкологические/тканевые/лошадиные позиции оставлены вне treatment matcher;
- source sufficiency вырос с 44 до 52, preview остаётся без ошибок учёта;
- составная проверка ePUSH завершена отдельным локальным поиском: новых site-specific дат для оставшихся площадок не найдено, поэтому дата 31 декабря не перенесена с четырёх подтверждённых площадок на остальные;
- календарный остаток теперь нулевой; внешние пробелы участия отдельных ePUSH площадок сохранены.

Следующий законченный блок:

- полностью обработаны ещё четыре текущих официальных источника: Texas A&M Regina Hayburn StudyPages, PETcura mRNA IIT, Cornell COOL и ValiRx Animal Health;
- три текущих recruiting protocol identity сопоставлены с существующими карточками (`tamu-feline-small-cell-gi-lymphoma-wart`, `china-petcura-personalized-mrna-iit-2026`, `cornell-oscc-trametinib`);
- ValiRx прямо подтверждает отсутствие текущего набора; четыре направления pipeline сохранены как development areas, а не превращены в доступные trials;
- source sufficiency вырос с 52 до 56 из 188; preview остаётся без ошибок учёта, календарный остаток — ноль;
- в клинической очереди остаются 50 доступных issue-действий, 54 внешне заблокированных, 1 отложенное и 2 медицинских/редакционных вопроса владельцу.

Следующий законченный блок:

- полностью обработаны ещё семь официальных source rosters: ReachGlio/Puchol, Kamogawa, LEAH Labs, MediPaws, Familiar Therapeutics, Anivive и The Cancer Vet;
- пять текущих recruiting identities сопоставлены с существующими карточками, включая site-specific LEAH CAR-T; две non-oncology группы и generic page без именных протоколов не превращены в trial records;
- stale label Anivive `Recruiting` не использован для повторного открытия SINE/Laverdia osteosarcoma: exact AVMA VCT24005828 подтверждает завершение;
- source sufficiency вырос с 56 до 63 из 188; preview остаётся без ошибок учёта, доступный source-остаток уменьшился до 281 действий.

Проверенное data-изменение:

- в текущем BARC roster обнаружен новый активный randomized trial: все участники получают Palladia, а fecal-transplant capsules сравниваются с placebo;
- добавлена canonical record `barc-palladia-fecal-transplant-2026`; она намеренно non-matchable, потому что официальный протокол не публикует tumor-specific список и broad `Cancer — any type` дал бы ложные совпадения;
- весь BARC roster из девяти oncology identities сопоставлен: четыре current/coming-soon уже существовали, четыре закрытых программы оставлены historical/non-matchable, новая Palladia/FMT программа добавлена;
- source sufficiency вырос до 64 из 188;
- `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: canonical 347, public matcher 169, selection/parity/static build/production-sync regressions прошли; новая non-matchable запись не изменила 169 публичных matcher opportunities.

Следующий законченный source-блок:

- полностью обработаны current VSEC clinical-research roster и Modiano Lab roster;
- VSEC urothelial-carcinoma trial сопоставлен с `jp-vsec-ucc-mogamulizumab-radiation`, две non-oncology studies исключены из oncology catalog;
- Modiano roster сопоставлен с current `umn-orbit-lymphoma` и non-treatment `umn-lyra3`; COED 1/2 и LyRA 1 сохранены как follow-up/analysis, без ложного повторного открытия;
- source sufficiency вырос до 66 из 188; preview остаётся без ошибок учёта.

Следующий законченный source-блок:

- полностью обработаны current rosters UF Feline Oncology и Purdue WCORC;
- единственная текущая treatment identity UF сопоставлена с `uf-feline-oscc`; неонкологические исследования исключены из oncology catalog;
- текущий Purdue GET melanoma protocol сопоставлен с `purdue-melanoma-gene-electrotransfer-2026`;
- полностью обработаны ACI Biosciences и Korea VetClinicals: текущие sample-collection/non-oncology позиции не превращены в treatment trials, закрытая ACI oral-melanoma study не переоткрыта;
- полностью обработаны MT3 news index и Edinburgh generic programme: текущего именного owner-recruiting oncology protocol на этих страницах нет;
- source sufficiency вырос до 72 из 188; preview остаётся без ошибок учёта, доступный source-остаток — 270 действий.

Проверка публикации data-исправления:

- GitHub validation, integrity, link, semantic-dedupe и deploy workflows для data-коммита завершились успешно;
- production `https://vettrialfinder.com/matcher/trials.json` реально прочитан: HTTP 200, 169 записей, SHA-256 `71b14dc3ef420fc9b8329574afc0277ed8882037ddf711c5aee54a02a5dfaac9`, полностью совпадает с проверенным локальным build;
- новая conservative non-matchable BARC запись корректно отсутствует в публичном matcher output и остаётся в canonical data.

Следующий законченный source-блок:

- полностью обработаны Vetigenics, JASMINE, University of Tokyo Maeda Lab и SAGE rosters;
- Vetigenics подтверждает закрытие VGS-001/VGS-002 и full enrollment CHECKMATE-K9; закрытые программы не переоткрыты;
- JASMINE nasal-radiation referral оставлен видимым как protocol-detail gap, DLBCL intake явно paused; Maeda current broad urothelial/prostate research statement не превращён в новую карточку без именного протокола;
- четыре SAGE outbound cards сверены с уже проверенными PetCure/ImpriMed masters; текущего отдельного SAGE treatment protocol они не подтверждают;
- полностью обработаны пять дополнительных источников: ProtectVac PT001 sponsor notice, Furbaby PT001 intake, Evergreen IL-15, UF Neurology и Avammune resources;
- PT001 и Evergreen IL-15 точно сопоставлены с существующими Taiwan records, UF Boxer glioma — с `uf-boxer-glioma-autogenic-vaccine`; non-oncology и publication-only позиции исключены;
- source sufficiency вырос до 81 из 188; preview остаётся без ошибок учёта, доступный source-остаток — 261 действие.

Следующий законченный source-блок:

- полностью обработаны Metropolitan Veterinary Hospital, Aúna Oncology и Benno Therapeutics;
- Metropolitan SOLID/ePUSH точно сопоставлены с существующими карточками, diagnostic/sample studies не превращены в treatment trials; Aúna не публикует именного roster; Benno ongoing OSA statement оставлен как внешний protocol/access gap без ложного owner recruitment;
- полностью обработан текущий ESVONC monthly roster: 31 отображённая country row сведена к 30 protocol identities с учётом дубля Netherlands/UK insulinoma; все treatment, diagnostic и sample строки классифицированы, secondary labels не использованы сильнее primary evidence;
- полностью обработаны Clinaxel, commercial Pet Trial Finder, Veterinary Oncology Services, Dog Cancer Foundation directory и Australian CanineCancer state guide;
- четыре featured commercial signals сопоставлены с primary-source records, Clinaxel oncology rows все Ended, VOS/DCF не содержат именных trial rosters, undated Australian auranofin notice не выдан за текущий набор;
- source sufficiency вырос до 90 из 188; preview остаётся без ошибок учёта, доступный source-остаток — 252 действия.

Следующий законченный source-блок:

- полностью обработаны SASH, The Kids' Cancer Project sarcoma-gel notice, Vaxcell и Australian Synchrotron/Arthur House;
- затем полностью обработаны Kode/Kv9, Malaysia UPM, South Africa SAACA, VMD Sciences и Selvax;
- объявления без открытого owner-recruiting protocol, research-only страницы и закрытые наборы не превращены в доступные trials;
- текущие protocol identities сопоставлены с существующими карточками, а source sufficiency вырос с 90 до 99 из 188.

Проверенное data-изменение и сотый достаточный источник:

- официальный Zhejiang University Teaching Animal Hospital announcement от 14 августа 2026 подтверждает набор собак с oral melanoma на VJT301 anti-PD-1 monotherapy;
- добавлена canonical и matchable запись `china-zhejiang-vjt301-oral-melanoma-2026` с официальными телефоном, email и адресом Zijingang; бесплатным отмечен только препарат, остальные расходы не выдуманы;
- stage, measurable disease, organ function, prior treatment, washout, полный календарь и cutoff не опубликованы и оставлены явными prescreening gaps;
- добавлена независимая source-derived selection review: публичная матрица покрывает 170/170 записей;
- `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: public matcher 170, source-derived cases 1811, address preflight, static build, parity и production-sync прошли;
- source sufficiency достиг обязательного порога 100 из 188; preview без ошибок учёта, календарный остаток — ноль;
- после отдельной полной проверки Evergreen IL-15 issue переведён в `RESOLVED`; клиническая очередь теперь: 49 доступных действий, 54 внешне заблокированных, 1 отложенное и 2 медицинских/редакционных вопроса владельцу.

Следующий законченный клинический блок:

- все 49 оставшихся доступных issue-действий сопоставлены с сегодняшними точными official-source, calendar и roster evidence;
- ни один неопубликованный site, cost, eligibility, calendar или identity field не был перенесён из соседнего протокола;
- по всем 49 доступные официальные шаги исчерпаны, но точный ответ не опубликован, поэтому они переведены в `BLOCKED`, а не ложно закрыты;
- текущая issue-очередь: 103 `BLOCKED`, 12 `RESOLVED`, 1 `DEFERRED`, 2 `OWNER_DECISION`, `OPEN_AVAILABLE = 0`;
- два owner-вопроса сохранены без решения: расходящиеся VCCS цены и конфликт строгого порога ровно 20 кг в CSU CAR-T.

Дополнительное проверенное data-исправление:

- старая карточка `vt-osa-histotripsy-control` уже была non-matchable, но ошибочно сохраняла current recruiting wording;
- 17 декабря официальный URL этой карточки описывает уже другой январский 2027 anti-PD-1 + histotripsy protocol; отдельного текущего official record для прежней amputation/chemotherapy control cohort не найдено;
- legacy record оставлен вне matcher, status заменён на `current recruitment not confirmed`, confidence — `unconfirmed`; к новой anti-PD-1 когорте он не приклеен;
- повторный полный `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`; public matcher остаётся 170, selection 170/170, production-sync и все regressions прошли.

Следующий законченный source/data-блок:

- полностью обработаны ещё девять текущих источников: UQ, Saskatchewan WCVM, Midwestern, Kansas State, LSU, UCM Madrid, VSSO, CureLab и SLU OXC-101;
- UQ и Midwestern treatment identities сопоставлены с уже существующими карточками; диагностические, staging, supportive, observational и retrospective исследования Saskatchewan, K-State и VSSO не превращены в treatment trials;
- LSU не публикует текущего oncology protocol; CureLab оставлен generic sponsor inquiry без site-specific protocol, а SLU OXC-101 — активным research project без подтверждённого owner recruitment;
- текущий официальный UCM announcement подтверждает набор собак и кошек с locally advanced, metastatic или inflammatory mammary cancer на исследовательскую immunotherapy; добавлена canonical и matchable запись `es-ucm-mammary-immunotherapy-2025`;
- в UCM покрытой отмечена только сама исследовательская иммунотерапия; препарат, дозы, график, полный eligibility и прочие расходы не опубликованы и сохранены как prescreening gaps;
- независимая source-derived selection review добавлена; `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: public matcher 171, selection 171/171, 1816 cases, address/static/parity/production-sync checks прошли;
- source sufficiency вырос со 100 до 109 из 188; preview `CHECKPOINT_INCOMPLETE` без ошибок учёта, deadline-остаток остаётся нулевым.

Следующий законченный source-блок и production-проверка:

- полностью обработаны ещё семь источников: Milan/Lodi, VetAgro CICV, Estima COE, Perseus Foundation, MIB Agents, Oncowaf и EnvA Alfort;
- Milan OncoFAP-MMAE и VetAgro WOOF-01 точно сопоставлены с существующими canonical records; Estima и Perseus не публикуют именного текущего owner-treatment protocol;
- все 26 titled rows текущего secondary Oncowaf register и весь secondary MIB osteosarcoma directory классифицированы, но их labels не использованы сильнее individual primary sources;
- у EnvA colorectal sampling оставлен вне treatment catalog, CarboPop явно закончился в июне 2022, а для старого `CANC_2019_1` TG6002 текущий owner recruitment не подтверждён отдельным current protocol; ложная карточка не создана;
- source sufficiency вырос со 109 до 116 из 188; preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта;
- production `https://vettrialfinder.com/matcher/trials.json` реально прочитан: HTTP 200, 171 запись, UCM ID присутствует, SHA-256 `e826d1c0149539bb9b1195686eafacb12d458d239ed81a828b9bddbe73099549` точно совпадает с локальным проверенным build.

Следующий законченный source-блок:

- полностью обработаны ещё семь источников: Australian Animal Cancer Foundation, DogCancerTCC, HifasVet, ENVT, Immuvera/Nebumet, SGGW Nanooncology и Vetarys;
- AACF и HifasVet содержат historical/completed research и product case studies, DogCancerTCC — secondary directory, ENVT — observational feline mammary study без oncology treatment access;
- SGGW проекты остаются preclinical/model research; Nebumet/NEBULA подтверждён как development programme без опубликованного recruiting site/owner route; VTX-301/302 остаётся preclinical и только планирует clinical evaluation;
- ни development, ни secondary, ни product wording не превращены в активные trials; source sufficiency вырос со 116 до 123 из 188, preview без ошибок учёта.

Проверенное data-изменение и Missouri roster:

- current official Calusa Veterinary Center announcement подтверждает ongoing UConn study: Dr Turkell проводит собакам с лимфомой investigational antisense-oligonucleotide immunotherapy, study treatment указан как бесплатный;
- добавлена canonical запись `calusa-uconn-aso-lymphoma-2026`, но намеренно non-matchable: lymphoma subtype, protocol ID, eligibility, dose, schedule, monitoring, capacity и direct study contact не опубликованы;
- полный `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: canonical 350, public matcher остаётся 171, selection 171/171, 1816 cases, build/parity/production-sync без регрессий;
- полностью обработан текущий Missouri oncology roster: все шесть протоколов сопоставлены с существующими canonical records; конфликт exact AVMA `Completed` против текущего Missouri COTC033 invitation сохранён явно и не распространён на другие sites;
- source sufficiency вырос со 123 до 125 из 188; preview без ошибок учёта.

Следующий законченный source-блок:

- полностью обработаны текущие страницы Yamaguchi/Mizuno, Nagai и Instituto VOC;
- Yamaguchi anti-CD20 точно сопоставлен с существующей карточкой, reovirus study явно закончена, а broad anti-PD-1 wording со статусом только «продолжается в 2024» не выдан за отдельный unrestricted набор 2026 года;
- Nagai P-THP остался историческим объявлением о наборе 2023 года: нынешний news index не подтверждает текущую доступность;
- у VOC прочитаны все пять страниц, помеченных сайтом как Open, но это недатированные legacy materials, включая исторический AB07008; без текущей даты, capacity, cutoff и protocol contact они не превращены в новые активные карточки;
- source sufficiency вырос со 125 до 128 из 188; preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта.

Следующий законченный source/data-блок:

- полностью обработаны ещё восемь источников: ACTREC, IVRI, старый Vetmeduni feline-lymphoma flyer, CaniVax, First Coast, QBiotics, Dog Oncology Group/CANCV и текущий Zurich roster;
- все treatment identities Zurich сопоставлены с существующими карточками; diagnostic, monitoring, product, development, preclinical, supportive, sample и historical материалы не превращены в новые активные trials;
- локальный First Coast `Open` для K9-ACV сохранён как явный конфликт с exact AVMA/sponsor completion и не переоткрыл глобальную карточку;
- официальный LISANEXT participation page подтверждает четырёхмесячное исследование персонализированной аутологичной опухолевой вакцины в Будапеште; добавлена canonical запись `hu-lisanext-autologous-tumor-vaccine`;
- LISANEXT намеренно non-matchable: страница не датирует набор, не сообщает остаток первых 20 funded мест и не публикует точные histology/stage/prior-treatment/organ-function criteria;
- полный `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: canonical 351, public matcher остаётся 171, selection 171/171, 1816 cases, build/parity/production-sync без регрессий.

Следующий законченный source-блок:

- полностью обработаны UF canine oncology, Akston oncology pipeline и публичный Utrecht owner-trial index; source sufficiency вырос со 137 до 140 из 188;
- текущая страница UF mRNA vaccine для appendicular osteosarcoma успешно прочитана целиком и точно совпала с `uf-osa-mrna`; конфликт HSA institution invitation против exact AVMA `Completed` сохранён и карточку не переоткрыл;
- Akston October 2025 launch сопоставлен с `purdue-aks619d-solid-tumors`, но более позднее точное Purdue closure evidence сохранено; AKS-701d остаётся completed, development-only программы не выданы за owner recruitment;
- у Utrecht прочитаны все dog/cat oncology detail pages: brain holmium, PEG-L-asparaginase lymphoma, general OSA и feline oral-SCC имеют явные dated closures; OSA virus enrollment complete уже корректно отражён консервативной non-matchable карточкой;
- Utrecht pheochromocytoma и Flatcoated Retriever HS страницы классифицированы как treatment-associated tissue/characterization и biospecimen/genetics research, а не новые treatment assignments;
- preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта; 48 из 188 источников ещё не имеют достаточного текущего содержимого, календарный остаток по deadline — ноль.

Следующий законченный source-блок:

- полностью обработаны PetTrials Australia и University of Chile/ANID mammary pipeline;
- все семь встроенных карточек PetTrials классифицированы: UQ osteosarcoma vaccine сопоставлена с существующей `au-uq-appendicular-osteosarcoma-vaccine`, Murdoch остаётся неподтверждённой coming-soon программой без именного owner protocol, остальные пять не являются oncology-treatment trials;
- текущая Chile LacApta/lactadherin статья описывает только завершённую in-vitro работу, планируемую mouse preclinical фазу и будущую надежду на canine pilot; активная карточка не создана;
- полностью обработаны TheraJan, VCCS Stamford и CUVS Stamford;
- TheraJan и VCCS точно сопоставлены с `medvet-egfr-her2-vaccine-2026`; sponsor-approved sites не выданы автоматически за currently enrolling sites, а опубликованный VCCS конфликт $595/$495 оставлен owner-вопросом без редакционного выбора;
- CUVS — отдельная клиника: текущий roster содержит hematocrit monitoring и curcumin tolerability при lymphoma, но не EGFR/HER2; supportive/tolerability wording не превращён в anticancer treatment assignment;
- source sufficiency вырос со 140 до 145 из 188; preview `CHECKPOINT_INCOMPLETE`, ошибок учёта и deadline-действий нет.

Следующий законченный source-блок и повторная транспортная проверка:

- с увеличенным таймаутом повторены все шесть оставшихся разрешённых master URL, которые ранее не дали читаемого тела; запрещённые маршруты не открывались;
- JVCS теперь вернул полный текущий национальный roster из двух oncology trials: Tokyo organoid-guided targeted therapy и Tokyo canine bladder IDO1 inhibitor/epacadostat точно сопоставлены с `jp-tokyo-organoid-guided-targeted-therapy-2026` и `jp-tokyo-canine-bladder-ido1-inhibitor`;
- официальный профиль University of Liverpool прямо называет DOG-FIGhT текущим canine glioma trial; ferumoxytol + biopsy + postoperative radiotherapy точно сопоставлены с `uk-liverpool-dogfight-glioma-ferumoxytol-rt`, прежние chlorambucil/M032 studies не переоткрыты;
- Dongjun вернул 403, Paccal Vet и iCAT/cure-cancer — 503, ANZCVS — 500; эти внешние пробелы сохранены, аудит не выдан за выполненный;
- source sufficiency вырос со 145 до 147 из 188; preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта.

Следующий законченный source/data-блок:

- официальный текущий roster Japan Small Animal Cancer Center прочитан полностью: feline anti-PD-1 сопоставлен с существующей карточкой, broad canine anti-PD-1 не расширен за пределы точной зарегистрированной когорты, а JSAMC-site для anti-CD20 не добавлен без общего protocol ID;
- добавлена консервативная canonical запись `jp-jsamc-hifu-malignant-tumors` для текущего исследования Suizenji-Vet ultrasound-guided HIFU у собак и кошек со злокачественными опухолями;
- HIFU запись намеренно non-matchable: публичный roster не сообщает опухолевые типы, стадии, prior-treatment rules, график, анестезию, capacity и cutoff; PetVoice monitoring исключён как supportive;
- текущие страницы Vivesto и более поздние точные результаты подтверждают, что canine Paccal Vet HSA pilot завершён (26 собак), а все 21 кошка в feline cohort закончили лечение; старое application wording не использовано для ложного переоткрытия наборов, будущие программы пока только planned;
- ANZCVS fallback вернул пустую member-only библиотеку, поэтому этот источник оставлен недостаточным и внешний пробел видим;
- полный `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: canonical 352, public matcher остаётся 171, selection 171/171, 1816 cases, build/parity/production-sync без регрессий;
- source sufficiency вырос со 147 до 150 из 188; preview `CHECKPOINT_INCOMPLETE`, ошибок учёта нет, календарный deadline-остаток — ноль.

Следующий законченный current-roster блок:

- через разрешённый search/open transport полностью прочитаны текущие официальные roster Johns Hopkins CIGAT, Michigan State Oncology и University of Minnesota CIC; ранее сохранённые запрещённые direct routes не открывались;
- у Johns Hopkins классифицированы три recruiting treatment cohort, закрытый HSA protocol и завершённый lumps-and-bumps study; все активные identities уже есть в canonical catalog, а отдельная 225Ac registry-карточка не переоткрыта без текущего master-list подтверждения;
- все пять текущих MSU oncology protocols точно сопоставлены с существующими карточками; archival STING duplicate оставлен superseded и non-matchable;
- Minnesota подтверждает текущие CAR-T, ORBIT, oral-melanoma AAV vaccine, feline olaparib/meloxicam и brain-tumor program; COED/Lyra оставлены detection/sample studies, Shine On — completed;
- новых data/UI изменений этот блок не потребовал; source sufficiency вырос со 150 до 153 из 188, preview снова `CHECKPOINT_INCOMPLETE` без ошибок учёта.

Penn Vet current-roster блок:

- полный видимый текущий VCIC roster прочитан через разрешённый search/open transport; запрещённый direct route не переоткрывался;
- семь oncology treatment/treatment-associated identities сопоставлены с существующими canonical records: metastatic OSA FLASH, oral-SCC NIR margins, glioma FLASH/gilvetmab, extremity-sarcoma FLASH, metastatic-OSA CAR-iNKT, prostate PSMA theranostic и feline OSCC palliative RT/frunevetmab;
- generic presence CAR-iNKT в master list не использовано сильнее exact AVMA hold evidence; suspended cohort не переоткрыт;
- MUO, equine OA и NSAID-toxicity entries исключены из oncology treatment scope; source sufficiency вырос со 153 до 154 из 188, preview без ошибок учёта.

Schwarzman AMC current-roster блок:

- полный текущий master roster прочитан через разрешённый search/open transport; единственная oncology-treatment identity — artificial neobladder placement при resectable canine lower urinary tract tumors;
- она уже представлена карточкой `amc-neobladder-lower-urinary-tract-tumors` и оставлена non-matchable из-за многолетнего недатированного listing и отсутствия прямого подтверждения свободного слота;
- старый HSA standalone protocol, отсутствующий в current master roster, не переоткрыт; arthritis, assistive-cart survey и feline CKD diet исключены из oncology treatment scope;
- source sufficiency вырос со 154 до 155 из 188; preview без ошибок учёта.

VRCCO current/past-roster блок:

- полный официальный roster прочитан через разрешённый search/open transport;
- единственный текущий oncology trial — intratumoral T-cell engagers перед операцией при canine cutaneous STS — точно сопоставлен с `wsu-sts-local-immunotherapy`; локальная `castr-vrcco-sts-tcell-engager` сохранена скрытым дублем;
- feline Paccal Vet и canine HSA Paccal Vet явно закрыты и не переоткрыты; CIE и retrospective/technical studies исключены из oncology-treatment intake;
- source sufficiency вырос со 155 до 156 из 188; preview без ошибок учёта.

Veterinary Cancer Care current/past-roster блок:

- официальный Santa Fe roster прямо сообщает, что сейчас ни один trial не набирает;
- Immunocidin malignancy/chemotherapy studies и Canalevia перечислены только как past trials; обычное назначение Canalevia в клинике не выдано за исследование;
- новые active records не созданы; source sufficiency вырос со 156 до 157 из 188, preview без ошибок учёта.

BluePearl Science current-roster блок:

- полный current roster содержит единственную oncology-treatment identity — Kirkland/Tacoma canine splenic-HSA chemotherapy study;
- она точно сопоставлена с `bluepearl-hsa-paccal`, но stale BluePearl current-list label не переоткрыл завершённую когорту: более поздний exact sponsor final-results release от 15 декабря подтверждает completion;
- GI, orthopaedic, dermatology, biobank и feline-HCM studies исключены из oncology treatment scope;
- source sufficiency вырос со 157 до 158 из 188; preview без ошибок учёта.

UC Davis Toedebusch Lab current-roster блок:

- полный текущий roster содержит два canine-glioma pathway;
- experimental CARE autophagy-inhibitor + radiation точно сопоставлен с `ucd-care-canine-glioma`, longitudinal characterization/owner-selected standard-care pathway — с `ucd-prism-canine-glioma`;
- PRISM не выдан за назначение экспериментальной терапии, дубль не создан;
- source sufficiency вырос со 158 до 159 из 188; preview без ошибок учёта.

Morris/Penn bladder-project блок:

- прочитаны точная текущая карточка Morris Animal Foundation и полный текущий owner-facing roster Penn Vet без повторного открытия запрещённого прямого маршрута;
- проект `27CAANFA-2554` действительно имеет статус `Active`, старт 1 декабря 2026 года и изучает гипофракционную лучевую терапию с gilvetmab при уротелиальной карциноме собак;
- это пока карточка финансируемого исследовательского проекта, а не подтверждённое приглашение владельцев: нет eligibility, capacity, визитов, стоимости, контакта или формулировки набора, а точный протокол отсутствует в текущем Penn roster;
- отдельная доступная для владельцев карточка не создана; проект не смешан с уже существующим Penn gilvetmab/epacadostat trial;
- source sufficiency вырос со 159 до 160 из 188; preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта.

UKRI/Antigenesis development-project блок:

- прочитана полная официальная карточка UKRI Gateway to Research для проекта Innovate UK `10182556`;
- проект активен с апреля 2026 по январь 2027 года, но его заявленный результат — preclinically validated biologic, готовый лишь к будущим pilot studies у собак;
- это текущая разработка препарата, а не clinical trial с назначением лечения владельческим собакам; trial-карточка не создана;
- source sufficiency вырос со 160 до 161 из 188; preview остаётся `CHECKPOINT_INCOMPLETE` без ошибок учёта.

Предфинальная валидация:

- повторный полный `python scripts/audit_matcher_checks.py` завершился `DAILY_MATCHER_CHECKS_PASS`: canonical 352, public matcher 171, selection 171/171, 1816 cases, static build, parity и production-sync без регрессий;
- текущий строгий receipt остаётся `INCOMPLETE`: 27 из 188 обязательных источников не имеют достаточного текущего roster evidence;
- отдельный gap-review покрывает все 27 недостаточных источников и проходит свой валидатор; все 27 сохранены как конкретная незавершённая работа, а не замаскированы под внешние блокеры;
- клиническая очередь остаётся 106 unresolved issues по 102 trials: 103 `BLOCKED`, 1 `DEFERRED`, 2 `OWNER_DECISION`; календарный deadline-остаток — ноль.

## Итог recovery attempt

Статус: **INCOMPLETE / EXHAUSTED по recovery deadline**.

- Recovery deadline `2026-12-17T14:35:52.869963Z` фактически достигнут; финальный gate выполнен в `2026-12-17T14:36:01.654917Z`.
- Accounting gate: `PASS`, ошибок учёта нет; execution, clinical reconciliation и discovery честно остаются `INCOMPLETE`.
- Достаточное текущее evidence получено для 161 из 188 источников; осталось 27 конкретных source rosters. Их точные идентификаторы и следующие разрешённые шаги сохранены в `gap-review.json`.
- Осталось 106 нерешённых клинических вопросов по 102 trials: 103 `BLOCKED`, 1 `DEFERRED`, 2 `OWNER_DECISION`. Два owner-вопроса — расходящиеся цены VCCS и точное равенство 20 кг в CSU CAR-T.
- Durable queue обновлена валидированным финальным gate; ни один внешний пробел не скрыт и ни одна недоказанная карточка не объявлена доступной.
- Проверенные data-изменения опубликованы в `main`; итоговые проверки: canonical 352, public matcher 171, selection 171/171, 1816 source-derived cases, `DAILY_MATCHER_CHECKS_PASS`, production sync PASS.
- Аудит не помечен завершённым. Следующий recovery не должен продолжать этот exhausted run: журнал закрыт как `STOPPED`, а точный остаток сохранён здесь.

## Последняя recovery-попытка

Предыдущая формулировка об exhausted run относилась ко второй попытке и была проверена реальным `status`; журнал вернул `RESUME`, потому что из трёх разрешённых попыток была использована только одна recovery после scheduled run.

- новая recovery lease: owner `25c8418dc0d1405aaa2df8cd68acfcdc`;
- логический `run_id` и исходные даты выполненных шагов сохранены;
- восстановление выполнено из удалённо подтверждённого `segment-55-prefinal-validation` в новый attempt workspace;
- повторный preview: `CHECKPOINT_INCOMPLETE`, 161/188 достаточных источников, 106 нерешённых issues, ошибок учёта и календарного остатка нет;
- статус снова **INCOMPLETE, работа продолжается**; финальная recovery deadline — `2026-12-17T17:37:52.322753Z`.

## Tufts / Georgia / Ethos Discovery

- Полный текущий roster Tufts прочитан и заново сопоставлен: девять oncology-treatment identities уже представлены в canonical catalog; межцентровый ORBIT точно сопоставлен с `umn-orbit-lymphoma`. Три неонкологических исследования исключены.
- Текущий архив University of Georgia содержит две oncology-treatment identities: oral IVP для untreated large B-cell lymphoma и sorafenib с radiation при pituitary macroadenoma. Обе уже представлены в canonical catalog.
- Текущий индекс Ethos Discovery и программа HSA сверены: CosMyc-01, SOLID, SOLID-Relapse, MIMIC, ePUSH, rapamycin и sorafenib уже представлены; BONES/CHAMP и liquid-biopsy work не являются назначением экспериментального лечения.
- Preview после исправления полного change-review для изменившегося Tufts roster: `CHECKPOINT_INCOMPLETE`, 164/188 достаточных источников, 106 нерешённых issues, ошибок учёта нет.

## Penn / WSU / NCI / JVCOG / Armonia / Cambridge

- Penn Comparative Immunotherapy Program: три текущих CAR-cell protocol identity точно сопоставлены с существующими карточками newly diagnosed OSA, metastatic OSA и B-cell lymphoma/leukemia. Atherton Lab отдельно подтверждает текущие HS CAR-T и first-in-dog bendamustine lymphoma protocols; оба уже учтены.
- WSU: полный текущий hospital roster содержит один oncology-treatment protocol — local T-cell-engager immunotherapy перед удалением canine STS; он уже представлен `wsu-sts-local-immunotherapy`.
- NCI COP: текущий open roster содержит COTC029, COTC033 и COTC034; все три уже представлены. Конфликт NCI `Open` с более поздним exact AVMA `Completed` для COTC033 сохранён видимым и не использован для повторного открытия matching.
- JVCOG: текущий master содержит feline mammary organoid chemosensitivity project без назначения экспериментального лечения. Старые standalone anticancer-drug и lymphoma-vaccine pages не переоткрыты: официальная history-page называет их завершёнными, новые trials — подготавливаемыми.
- AniCura Armonia: HIFU при canine urothelial carcinoma точно сопоставлен с `eu-fr-hifu-urothelial`; DLBCL ctDNA monitoring на фоне стандартного CHOP не выдан за экспериментальное лечение.
- Cambridge: текущий oncology item только собирает tissue/blood во время уже рекомендованной ампутации и не добавляет лечение, процедуру или визит; treatment card не создавалась.
- Preview: `CHECKPOINT_INCOMPLETE`, 171/188 достаточных источников, 106 нерешённых issues, ошибок учёта нет.

## Brazil / China / Japan / Taiwan / Australia / Singapore

- USP LOCT: текущая программа описывает canine phase-I NDV и связанные canine/feline development projects, но не публикует owner invitation, полный eligibility roster, площадку, costs или access pathway; существующий unresolved candidate оставлен blocked. ONVEX — активный development grant с будущей phase-I целью, а не текущий именной набор.
- UFPel: точный проект 2025–2027 действительно описывает рандомизированное сравнение bleomycin ECT и calcium electroporation у 40 собак; отдельный eyelid surgery/cryo project также классифицирован. Публичной датированной owner invitation/contact на этих страницах нет, matchable card не создана. Старое FMVZ perianal news приглашало лишь до 15 мая и не подтверждает декабрьский набор.
- Dongjun: официальный набор от 18 августа 2026 года содержит три когорты, которые точно сопоставлены с уже существующими MCT, OSA и oral-SCC карточками; новые дубли не созданы.
- VMDP: текущая development-page упоминает Sendan Alpha Plus collaborations без когорты, дат, eligibility, owner invitation, site contact или costs. Gongwin: GWA101 остаётся development, GWA103 field trial завершён в 2024; 2026 material относится к pre-market authorization, не набору.
- ANZCVS: текущая oncology news page сообщает, что новостей сейчас нет. Adelaide FiDo flyer относится к открытию в 2023; текущие hospital/researcher pages не подтверждают новый набор. NUS report описывает завершённый veterinary experience и переход к human development, без текущего veterinary access.
- Preview: `CHECKPOINT_INCOMPLETE`, 181/188 достаточных источников, 106 нерешённых issues, ошибок учёта нет.

## VetTrials complete API reconciliation

- Полностью прочитаны все три страницы текущего API VetTrials: 292/292 уникальных listings, из них 104 oncology entries из 21 учреждения.
- Все 104 oncology identities сохранены в `source-batch-77.json` вместе с directory status, species, primary source URL и точным API digest; распределение статусов: 62 `recruiting`, 31 `unknown`, 6 `completed`, 3 `enrolled`, 2 `suspended`.
- Каждая identity сопоставлена с отдельно завершённым в этом run текущим официальным roster-review соответствующего учреждения. Метки VetTrials сохранены как вторичные discovery-сигналы и не использованы для открытия/закрытия enrollment вопреки точному первичному источнику.
- Source sufficiency вырос до 182/188. Preview остаётся `CHECKPOINT_INCOMPLETE`: шесть первичных источников ещё не имеют полного текущего roster evidence; ошибок учёта нет.

## Ethos / Utrecht replacement rosters

- Для Ethos найден разрешённый текущий `clinical-study-sitemap.xml`, который полностью перечисляет 23 study pages. Прочитаны и классифицированы все восемь oncology pages; 15 остальных исключены как неонкологические. B-cell oral treatment и gilvetmab melanoma остаются matchable, sample/biomarker/supportive-care entries — non-matchable; generic OSA vaccine page не переоткрыла завершённый набор вопреки более поздним exact AVMA/sponsor evidence.
- До повторного чтения restriction inventory один раз была открыта fallback-страница Ethos Medical Professionals; она показала только сломанную ссылку и не использована как roster evidence. Restricted master `clinical-studies` не открывался; достаточность основана на новом разрешённом sitemap и exact study pages.
- Для legacy Utrecht interventional source текущие OnGo research sections сверены с уже полностью прочитанным официальным owner-study index Utrecht Animal Hospital. Owner index содержит полный actionable roster и точные closures для holmium brain tumor, feline oral-SCC, PEG-asparaginase, general OSA и OSA virus. Старый research-description route не выдан за отдельный owner roster.
- Новый допустимый Utrecht sitemap route вернул явный browser-verification denial и не повторялся; сохранённый запрет точного legacy URL не нарушался.
- Source sufficiency вырос до 184/188; preview `CHECKPOINT_INCOMPLETE`, ошибок учёта нет.

## NAMC historical solid-tumour invitation

- Запрещённый точный detail URL `page=14&wr_id=23` не открывался. Вместо него использован разрешённый текущий поиск по официальной доске NAMC.
- Поиск `고형암` возвращает ровно одно совпадение: объявление NAMC / VetSpert / Seoul National University о восьминедельном исследовании злокачественных солидных опухолей у собак и кошек с покрытием лечения, кроме первичного визита.
- Это старое объявление `wr_id=23` при текущих номерах доски выше 500; live index показывает только `07-14` и не публикует текущий год, окно набора, eligibility или признак открытого enrollment. Оно сохранено как исторический сигнал и не превращено в активную карточку.
- Source sufficiency вырос до 185/188; остаются Wisconsin, RVC и Oklahoma State. Preview `CHECKPOINT_INCOMPLETE`, ошибок учёта нет.

## Wisconsin December 2026 roster

- Получен полный официальный список UW Veterinary Care `December 2026` от 1 декабря 2026 года; restricted oncology master не открывался.
- Все семь oncology lines классифицированы. Четыре лечебных протокола уже представлены точными canonical records: preoperative MCT chemotherapy, half-body RT + CHOP, PTCL `90Y-NM600` и OSA FLASH.
- Два cancer-screening/biopsy проекта являются диагностическими, а Visbiome versus metronidazole — supportive-care study во время стандартного CHOP; экспериментальное противоопухолевое лечение они не назначают, поэтому matcher-карточки не создавались.
- Заново скачаны пять exact flyer/consent документов; их SHA-256 совпали с проверкой 14 декабря. Отдельный MCT flyer от 30 октября 2026 года подтверждает пять визитов, один цикл chemotherapy и последующую операцию.
- Source sufficiency вырос до 186/188; остаются RVC и Oklahoma State. Preview `CHECKPOINT_INCOMPLETE`, ошибок учёта нет.

## RVC / Oklahoma State: повторная проверка доступных маршрутов

- Для RVC повторно выполнен текущий поиск только по официальному домену без открытия двух сохранённо запрещённых CIC-маршрутов. Найдены исторический flyer 2014 года о metronomic therapy, observational insulinoma quality-of-life survey `URN SR2023-0035` и текущие общие страницы oncology/CIC; ни один из этих документов не является полным датированным current owner roster.
- Исторический RVC protocol не переоткрыт как набор, а insulinoma survey не выдан за назначение экспериментального лечения. Текущий roster RVC остаётся внешним пробелом.
- Для Oklahoma State текущая официальная выдача подтверждает, что hospital всё ещё ведёт к `Browse Clinical Trials`, а nanomedicine/INTERACT сообщают о нескольких испытаниях. Одновременно текущие hospital service pages говорят, что chemotherapy/radiation сейчас не предлагаются и отдельной oncology service в списке нет.
- Эти факты не доказывают ни полный нулевой oncology roster, ни конкретный owner-enrolling protocol: разрешённого полного списка, eligibility, дат, контакта и cohort-level enrollment не найдено. Ограниченные master/fallback/root routes напрямую не открывались.
- По обоим источникам сохранён новый разрешённый evidence, но processing completion не заявлен: без полного roster это было бы неподтверждённым закрытием. Source sufficiency остаётся 186/188; точный остаток — разрешённый current roster или exact dated protocol для RVC и Oklahoma State.
