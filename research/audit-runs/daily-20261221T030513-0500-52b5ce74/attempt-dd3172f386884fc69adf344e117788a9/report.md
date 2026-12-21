# DAILY GLOBAL WORK AUDIT — итог recovery

## 1. Фактическое выполнение

- Дата: 21 декабря 2026, America/New_York.
- Режим: **DAILY GLOBAL WORK AUDIT**, recovery того же логического запуска, не второй независимый аудит.
- Run ID: `daily-20261221T030513-0500-52b5ce74`.
- Recovery owner: `dd3172f386884fc69adf344e117788a9`.
- Начало recovery: 21 декабря 2026, 06:37:02 EST; жёсткий предел: 09:37:02 EST.
- Окончание: 21 декабря 2026, 09:37:47 EST.
- Итог: **STOPPED / INCOMPLETE — time_limit**. Полнота аудита и `COMPLETE` не заявляются.
- Подтверждённые data/technical изменения опубликованы в `main` и проверены в production; outreach не выполнялся.

## 2. Новые исследования

**0.** В этом recovery не найдено ни одного нового исследования, которое одновременно имело бы достаточный текущий официальный protocol-level источник и прошло бы весь независимый eligibility review. Это не утверждение об отсутствии новых исследований во всём мире: discovery и evidence coverage остались `INCOMPLETE`.

## 3. Что исправлено

- CSU verdinexor-only для собак с опухолью мозга возвращён в matcher по текущей официальной странице; сохранены строгий порог массы **более 10 кг**, отсутствие предыдущей химио-/лучевой терапии, контакт, шесть визитов и опубликованный owner charge $700.
- CSU CAR-T + verdinexor: ошибочный порог `>10 lb` исправлен на официальный `>10 kg`; добавлены независимые boundary regressions.
- CSU metastatic OSA CAR-T: пограничные ровно 20 кг теперь исключаются по текущему AVMA `over 20 kg`; сохранены lung-only metastasis и washout/exclusion criteria.
- Johns Hopkins glioma RT + temozolomide: `10 kg` исправлено на строго **более 10 кг**, обновлены funding/review evidence и boundary tests.
- University of Zurich Lattice/SBRT: добавлен текущий oncology email и обновлена protocol/funding verification.
- Для закрытой Paccal feline HSA cohort добавлены опубликованные результаты Vivesto: 21 кошка, 3 площадки США, 1 complete response, 6 partial responses и 8 stable disease; запись не стала активной возможностью.
- Source inventory, protocol-selection cases, matcher JSON и static build синхронизированы; поисковые snippets нигде не засчитаны как посещения.

## 4. Закрыто или скрыто; новые источники

- Новых скрытий подтверждённых активных trials: **0**.
- Закрытая Paccal feline cohort осталась закрытой; добавлены только результаты.
- Из 99 текущих issue decisions: **79 RESOLVED**, **14 BLOCKED**, **6 OWNER_DECISION**. Остаток клинических вопросов: **20**.
- Новые durable sources: **0**. Discovery выявил 29 leads, но ни один недостаточно подтверждённый lead не был повышен до новой canonical trial record.

## 5. Поиск и охват

- Frozen source inventory: **191**.
- Фактически открывались в этом run: **158/191** источников, 370 прямых URL requests.
- Processing decisions: **163/191**; достаточный текущий content: **128/191**.
- Мировой discovery: **12/12 регионов**, 25 запросов, два прохода current/undated + recent overlap; использованы английский, японский, корейский, португальский, испанский, французский, немецкий, итальянский, арабский, хинди и индонезийский запросы.
- Candidate dispositions: 6 `VERIFIED_EXISTING`, 17 `PENDING_EVIDENCE`, 4 `BLOCKED`, 1 `SOURCE_INDEX_REVIEWED`, 1 `NOT_TREATMENT`.
- Shell/Web fallback использовался только для прямого открытия официального URL; search results применялись для обнаружения маршрута, но не как визит или подтверждение набора.
- `missing_official_routes = {}`.
- Незавершённые разрешённые действия исполнителя: **53 source-level шага**; в strict gap ledger отдельно отражены **28 executor_unfinished**.

## 6. Что осталось нерешённым

| Состояние доказательств | Количество |
|---|---:|
| Достаточный текущий content | 128 |
| Внешний blocker | 35 |
| Executor unfinished | 28 |
| Всего frozen sources | 191 |

Strict receipt остаётся `INCOMPLETE`: 68 evidence coverage gaps при **0 structural errors**. Gap review прошёл validator: 63 source gaps, из них 35 внешних и 28 незавершённых исполнителем. Доступный остаток gate — 53 шага. Из 20 клинических вопросов 14 заблокированы внешним доступом/неопубликованными сведениями, 6 требуют решения Юли:

1. UF feline OSCC: считать `Limited Enrollment` доступным набором или только предварительным prescreening.
2. Portugal chemodectoma: как трактовать противоречивые критерии размера `<1 cm` и `>5 cm`.
3. NDSR osteosarcoma: сохранить закрытым по текущей точной NDSR page (`recruitment concluded`) либо учитывать альтернативное current presentation.
4. UF HSA vaccine: сохранить closed по последнему exact AVMA либо открыть по текущей локальной UF protocol page с явным конфликтом.
5. UF OSA cementoplasty after SBRT: индивидуальная page говорит `Currently Enrolling`, текущий oncology roster — `Closed Enrollment`.
6. Cornell cancer-pain epidural: выбрать одну surviving canonical card либо документировать разные scopes двух записей с одинаковым fingerprint.

Ни один из этих шести медицинских/редакционных конфликтов не решён самовольно. Никакого outreach не выполнялось.

## 7. Каталог до → после

| Метрика | До recovery | После |
|---|---:|---:|
| Canonical records | 358 | 358 |
| Public matchable / active-access | 178 | 179 |
| Active treatment trials | не зафиксировано отдельной baseline-метрикой | 172 |
| Other treatment access | не зафиксировано отдельной baseline-метрикой | 7 |
| Frozen audit sources | 191 | 191 |

Рост public matcher на одну запись — возвращённый по текущему официальному протоколу CSU verdinexor-only trial; новых canonical records не добавлено.

## 8. Технический результат и даты источников

- Реальные shell/Git/Python/disk preflight: PASS; sparse disk-safe checkout соблюдён, historical daily archives не разворачивались и не удалялись.
- Обязательные archival regression fixtures: 110 non-daily/non-manual наборов; `audit-runs` 263 МБ, свободно 13 ГБ.
- `python scripts/audit_matcher_checks.py`: **PASS** — build, loading, JS/Python matcher selection, source-derived cases, static build, Europe controller regressions и production-sync.
- Unit tests: checkpoint 11/11, recovery 3/3, execution gate 48/48, gap review 9/9 — **PASS**.
- Catalog validation: **PASS**, 358 unique canonical, 179 public, 172 active treatment, 7 other treatment access.
- Strict receipt: **INCOMPLETE**, 68 coverage gaps, 0 structural errors.
- Gap-review validator: **PASS**, 63 gaps.
- Production: `https://vettrialfinder.com/matcher/` HTTP 200; `trials.json` HTTP 200, 179 записей; local/production SHA-256 совпал: `86e17dcaa262d888ab74e52b7eca91d776997146ea419bd3afb4302129c75c98`.
- Remote `main` перед terminal CAS: `a2c75f570d623c532c77756f6d4a0c4511a64e89`; checkpoint `segment-44-validation` и его report/source inventory прочитаны обратно по SHA.
- Даты: previous inventory dates были 19–20 декабря 2026; после фактических визитов 156 строк получили persisted date 21 декабря. Две неуспешные попытки не были выданы за успешную проверку; 33 источника не открывались в этом recovery/run receipt и их даты не обновлялись без визита.
- Accounting gate: **PASS**, ошибок 0; execution `INCOMPLETE`, stop reason `time_limit`; clinical reconciliation `INCOMPLETE`, discovery `INCOMPLETE`, queue accounting сохранён.

## Артефакты

- `receipt-final.json` — полный per-source receipt.
- `gap-review.json` — внешние пробелы отдельно от незавершённой работы исполнителя.
- `execution-validation.json` — terminal gate.
- `evidence/final-matcher-checks-20261221.log` — полный matcher/build validation.
- `evidence/strict-receipt-validation-20261221.json` и `evidence/gap-review-validation-20261221.json` — валидаторы evidence coverage.
- Последний подтверждённый resumable checkpoint: `segment-44-validation/checkpoint.json`.
