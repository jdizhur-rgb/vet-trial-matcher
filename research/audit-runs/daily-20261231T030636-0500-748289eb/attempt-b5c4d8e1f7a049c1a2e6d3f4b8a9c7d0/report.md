# Recovery attempt — daily-20261231T030636-0500-748289eb

Статус: INCOMPLETE / STOPPED.

Recovery lease была взята 2026-12-31T11:37:00.000000+00:00 после остановки плановой попытки на границе 06:00 EST. Последняя подтверждённая точка: research/audit-runs/daily-20261231T030636-0500-748289eb/segment-018-final-accounting/checkpoint.json; execution accounting PASS, clinical execution INCOMPLETE, 1069 общих действий и 61 внешний календарный пробел.

Восстановление того же logical run_id в новый attempt workspace не стартовало. Наблюдаемый сбой среды: shallow clone GitHub оборвался с TLS/SSL error (self-signed certificate / unexpected EOF); после обрыва локальная копия не имела HEAD и не могла прочитать deduplicated baseline/review для запуска preview. Через GitHub API checkpoint и journal читаются, но выполнение audit scripts в рабочей копии невозможно.

Никаких клинических запросов, новых trial-решений, outreach или изменений каталога в этой recovery-попытке не выполнено. Аудит не помечен COMPLETE.
