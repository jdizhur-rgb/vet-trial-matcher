# Recovery checkpoint: AMC production и Midwestern

- Run: `daily-20261218T030318-0500-ebe4c962`
- Attempt: `e68067539d70447691df8c449eafcf26`
- Stage: publication
- Продолжение удалённо подтверждённого segment 48.

## Выполнено

- AMC data-пакет опубликован в `main` commit `f405e06013f966f36cf4aecca5e20595a374eaf0` через non-force CAS и прочитан обратно.
- Все шесть push-workflow завершились `success`. Live `matcher/trials.json` побайтно совпадает с локальной сборкой: SHA-256 `0fa7c9655204c6db31d1f7b3fdfc88096a78273552c0f7eaef5864bd655d4e47`, 177 записей. `amc-hsa-doxo-losartan` и `amc-resiniferatoxin-bladder-tcc` присутствуют в live-каталоге.
- Текущий официальный Midwestern Glendale roster подтверждает активный Canine Cancer Chemotherapy Study, уже представленный канонической записью. Отдельный fluorescence tumor-imaging study официально помечен Completed (24 апреля 2018) и является диагностическим сопровождением плановой операции, а не лечением; он не добавлялся.
- Execution preview проходит без ошибок: достаточно подтверждены 105 из 189 источников; разрешённый остаток 74; deadline-ledger remainder 0; 85 blocked issues сохранены. Outreach не выполнялся.

## Учёт

Этот checkpoint остаётся `CHECKPOINT_INCOMPLETE`: подтверждённые AMC изменения опубликованы и проверены в production, но 74 разрешённых source follow-up и 85 унаследованных blocked issues остаются видимыми.
