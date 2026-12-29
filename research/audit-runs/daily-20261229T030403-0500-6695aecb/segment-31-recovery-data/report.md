# 29 декабря 2026 — recovery checkpoint 31: исправление набора TAMU и тесты

run_id daily-20261229T030403-0500-6695aecb.

**INCOMPLETE** (продолжение ежедневного аудита, тот же run_id). Подтверждённое data-исправление: Texas A&M IACUC 2019-0407 CA, точный institution-linked StudyPages 524857, finished recruitment. Исключена из публичной выдачи запись tamu-mct-acid-suppressant, историческая запись сохранена. Прежний источник: статья TAMU 2024; актуальная точная страница исследования содержит 2022–2024 study dates, признак завершённого набора (не новый cutoff). В архиве историческое финансирование $1000; точное старое описание компенсации 50% счета, не переносим в текущий набор. Проверка источника 13:04 UTC.

Состав: 360 canonical, 177 public (169 treatment + 8 access), ровно минус одна закрытая запись, 0 новых IDs. Первоначальная регрессия MCT содержала жёстко утверждённую активную запись TAMU; после подтверждения закрытия исправлена ожидаемая выдача и добавлен отдельный запрет утечки закрытого протокола. Все тесты повторены: PASS, в том числе каталог, загрузка Japan 14 / USA 115, JS 1701 checks/231 criteria, Python 21240 disease checks, 202 retained independent reviews / 2040 cases, сборка static + обязательные архивные fixtures, matcher logic, production sync 7978 internal links. Исходный FAIL и полное PASS сохранены. Из пользовательского текста и UI ничего не изменялось. Live production ещё не проверен после данного коммита, проверим отдельно.

Календарный проход завершён как проверка доступных действий: 258 complete / 93 external / 9 disputed, 0 executor unfinished. Gate preview 0 ошибок, 289 оставшихся шагов sources/discovery; 204/204 реальные direct attempts, 72 strict; 83 BLOCKED / 10 OWNER_DECISION. Chile missing_official_routes остаётся. Без outreach.
