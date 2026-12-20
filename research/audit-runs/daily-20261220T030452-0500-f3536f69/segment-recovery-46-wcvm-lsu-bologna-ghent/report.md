# Ежедневный trial audit — recovery checkpoint 46

- Run ID: `daily-20261220T030452-0500-f3536f69`
- Recovery owner: `1b298e384c584a89a248b0dadda0a24e`
- Этап: `sources`
- Статус: `INCOMPLETE`
- Проверено достаточно: `120/191` источников
- Осталось доступных source-level действий: `61`

## Законченный блок

1. `canada-saskatchewan-wcvm-research-requests`: три текущих oncology requests классифицированы как imaging/planning/observational, а не назначенное противоопухолевое лечение.
2. `usa-lsu-vet-clinical-trials`: текущий roster не содержит именной SCC intake, тогда как майская новость называет исследование ongoing. Неоднозначность сохранена в существующем `OWNER_DECISION`; BARC не смешан с LSU.
3. `italy-bologna-oncology-clinical-trials`: официальный roster прямо помечает все три протокола `CONCLUSO`.
4. `belgium-ghent-small-animal-clinical-research`: сверены current master и все oncology owner/vet pages. Обнаружен отдельный подтверждённый Nanobody fluorescence-guided surgery protocol для собак с карциномами головы/шеи; он добавлен как `be-ghent-nanobody-fluorescence-guided-carcinoma-surgery`, отдельно от существующего FLIM/indocyanine-green study.

## Data и тесты

- `trials_base.json`: 358 уникальных записей, 178 активных.
- Обновлены source-derived selection cases и production matcher payload.
- `validate_trials_catalog.py`: PASS.
- `validate_catalog_sanitation.py`: новых partial records нет.
- `build_matcher_data.py --check`: PASS.
- matcher selection/protocol-source/logic tests: PASS; independent review `178/178`, pending `0`.

## Audit gate

- execution gate preview: `CHECKPOINT_INCOMPLETE`
- `errors`: `[]`
- `missing_official_routes`: `{}`
- Outreach не выполнялся.

Аудит продолжается в пределах действующей recovery lease и deadline.
