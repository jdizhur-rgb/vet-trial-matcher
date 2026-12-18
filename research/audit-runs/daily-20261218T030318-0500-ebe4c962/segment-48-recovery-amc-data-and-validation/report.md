# Recovery checkpoint: AMC exact oncology protocols

- Run: `daily-20261218T030318-0500-ebe4c962`
- Attempt: `e68067539d70447691df8c449eafcf26`
- Stage: validation
- Продолжение удалённо подтверждённого segment 47.

## Выполнено

- Прочитаны две отдельные текущие официальные карточки Schwarzman Animal Medical Center, которые оставались в разрешённом follow-up.
- `amc-hsa-doxo-losartan` реактивирован: точная карточка прямо говорит, что набор собак с гистологически подтверждённой splenic HSA после splenectomy сейчас открыт. Все получают doxorubicin и рандомизируются на high-dose losartan immunomodulation или placebo; прежняя химиотерапия HSA и другая опухоль исключают. Бесплатен финальный staging, покрывается 75% стоимости chemotherapy visits.
- Добавлен новый `amc-resiniferatoxin-bladder-tcc`: intravesical resiniferatoxin для собак с bladder TCC и lower-urinary-tract discomfort. Неопубликованные dose/schedule, prior-treatment rules, sedation/anesthesia и финансирование оставлены явными вопросами команде.
- Исправлена regression-ожидаемая численность карточек Schwarzman center: после двух подтверждённых активных протоколов она закономерно выросла с 0 до 2.
- Полный `python scripts/audit_matcher_checks.py` прошёл после исправления: canonical 355, public 177 (170 treatment + 7 access), 1,686 JS-проверок, 21,240 Python disease-checks, static build, loading regression, matcher logic и production-sync; 7,869 внутренних ссылок.
- Execution preview проходит без ошибок: достаточно подтверждены 104 из 189 источников; разрешённый остаток 75; deadline-ledger remainder 0; 85 blocked issues сохранены. Outreach не выполнялся.

## Учёт

Этот checkpoint остаётся `CHECKPOINT_INCOMPLETE`: AMC data-пакет готов к CAS-публикации, но 75 разрешённых source follow-up и 85 унаследованных blocked issues остаются видимыми.
