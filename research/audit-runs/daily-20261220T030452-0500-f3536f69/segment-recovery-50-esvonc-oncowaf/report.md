# Ежедневный trial audit — recovery checkpoint 50

- Run ID: `daily-20261220T030452-0500-f3536f69`
- Recovery owner: `1b298e384c584a89a248b0dadda0a24e`
- Этап: `sources`
- Статус: `INCOMPLETE`
- Проверено достаточно: `125/191` источников
- Осталось доступных source-level действий: `56`

## Законченный блок

1. Полностью прочитаны текущие dog/cat rosters `europe-esvonc-ongoing-trials` и `europe-oncowaf-clinical-trials`; все видимые строки классифицированы и сопоставлены с отдельными country/centre blocks.
2. Исправлена доказанная ошибка `uk-edinburgh-oral-melanoma-tigilanol-tiglate`: пилот 2024 года отсутствует в обоих текущих списках, поэтому утверждение о current ESVONC listing удалено и matching выключен. Закрытие исследования не заявляется, поскольку ESVONC прямо называет список неполным.
3. Новый anti-vimentin bladder-TCC row зафиксирован как lead, но не опубликован в matcher: текущей агрегированной записи недостаточно без exact current UGent owner protocol.
4. Конфликт Bologna hydroxyapatite vaccine оставлен видимым и `unconfirmed`: ESVONC/Oncowaf показывают запись, а текущий Bologna master помечает named trial `CONCLUSO`.
5. Matcher пересобран: `177` публичных записей; catalog, sanitation, build, selection parity, protocol-source и matcher-logic проверки прошли.

## Audit gate

- execution gate preview: `CHECKPOINT_INCOMPLETE`
- `errors`: `[]`
- `missing_official_routes`: `{}`
- Outreach не выполнялся.

Аудит продолжается в пределах действующей recovery lease и deadline.
