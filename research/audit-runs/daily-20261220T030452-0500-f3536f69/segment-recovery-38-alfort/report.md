# Ежедневный аудит — recovery checkpoint 38

- Логический run_id: `daily-20261220T030452-0500-f3536f69`
- Recovery owner: `1b298e384c584a89a248b0dadda0a24e`
- Этап: `sources`
- Проверено источников с достаточным содержимым: **101 из 191**
- Незавершённые source-level блоки исполнителя: **85**
- Внешние блокеры: **5**
- Доступные оставшиеся действия gate: **144**
- `missing_official_routes`: **пусто**

## Законченный блок

Полностью прочитан текущий официальный oncology-раздел EnvA/Alfort. Он содержит диагностический colorectal sampling project, treatment protocol TG6002 (`CANC_2019_1`) и завершённый CarboPop (`CANC_2019_2`).

TG6002 публикует protocol-level eligibility и схему, но study/ethics identifiers относятся к 2017/2019, поле окончания говорит только «не определено», а свежего enrollment window и подтверждения мест нет. CarboPop прямо завершён в июне 2022 года; colorectal project не назначает лечение. Поэтому TG6002 передан Юле как status/editorial ambiguity и не добавлен автоматически как активная matcher-карта.

Gap review валиден; execution preview — `CHECKPOINT_INCOMPLETE` без ошибок.
