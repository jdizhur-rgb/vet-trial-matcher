# Daily trial audit — recovery checkpoint 53

Run ID: `daily-20261220T030452-0500-f3536f69`

Status: **INCOMPLETE** — recovery продолжается под действующей lease.

## Завершённый блок

- Vaxcell Bio: текущий Vaxleukin-15 подтверждён как одобренный prescription treatment access для собак с mammary tumour или lymphoma, а не clinical-trial recruitment. Существующая объединённая access-карточка и архивный duplicate согласованы с первичным источником.
- Hifas Vet: sponsor действительно описывает 30-dog randomized double-blind phase II HifasOncoPet study после операции при mammary carcinoma GHM III/stage IV, но текущего owner enrollment route, свободных мест, сроков и условий оплаты не публикует. Lead оставлен видимым, активная карточка не создана.
- PETcura: текущие owner, city и veterinarian routes подтверждают limited recruiting personalized mRNA-LNP IIT в 9 городах/12 partner hospitals, требования к ткани, LNP tolerance check, восемь инъекций, исключения T-cell lymphoma/brain tumours и частичное финансирование. Существующая canonical карточка соответствует; скрытые sponsor-ом имена больниц и точные суммы не выдумывались.

## Контроль

- Полностью сверено источников: **134/191**.
- Осталось source-level gaps: **57**; из них **47** требуют доступной работы исполнителя и **10** являются внешними блокерами.
- `audit_execution_gate.py preview`: `CHECKPOINT_INCOMPLETE`, `errors=[]`.
- `missing_official_routes={}`.
- Архивные audit-runs не распаковывались и не удалялись.

Следующий этап: продолжить прямое чтение оставшихся официальных источников; search-result snippets посещениями не считать.
