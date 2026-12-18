# Recovery checkpoint: production Frégis и source follow-up 28

- Run: `daily-20261218T030318-0500-ebe4c962`
- Attempt: `e68067539d70447691df8c449eafcf26`
- Stage: publication
- Продолжение удалённо подтверждённого segment 44.

## Выполнено

- Commit `ed19eb0f7118f0267394358183fc3cf80971c13f` опубликован в `main` non-force CAS от подтверждённого единственного parent `9c7dda65d020f65810cb0e9206abc9ba5229ff1d` и прочитан обратно с GitHub.
- Все шесть push-workflow завершились `success`, включая Build and deploy static site, catalog validation, semantic dedupe, link validation и integrity checks.
- Live `matcher/trials.json` побайтно совпадает с локальной production-сборкой: SHA-256 `f2020c093a42c007a9abd2a8d2d0831fdf33dd743b920ccf7a545fdcb85d13de`, 175 записей, новая запись `fr-fregis-hepatic-dissectron-surgery-2026` присутствует ровно один раз.
- Текущая официальная страница VRCCO подтверждает STS T-cell-engager study как Now Enrolling. Она уже представлена единственной активной канонической записью `wsu-sts-local-immunotherapy`; `castr-vrcco-sts-tcell-engager` корректно остаётся скрытым дублем. Устаревший текст Paccal не переоткрывает завершённое исследование.
- Текущая официальная карточка UKRI подтверждает, что ANTIGENESIS/Queen's Belfast до января 2027 разрабатывают доклинический кандидат, готовящийся к будущим pilot studies. Владельческого протокола, клинического набора или площадки сейчас нет; в matcher ничего не добавлено.
- Execution preview проходит без ошибок: достаточно подтверждены 101 из 189 источников; разрешённый остаток 78; deadline-ledger remainder 0; 85 заблокированных issues сохранены. Outreach не выполнялся.

## Учёт

Этот checkpoint остаётся `CHECKPOINT_INCOMPLETE`: подтверждённая Frégis data-правка уже опубликована и проверена в production, но 78 разрешённых source follow-up и 85 унаследованных blocked issues остаются видимыми.
