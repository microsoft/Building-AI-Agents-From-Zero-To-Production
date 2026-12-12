# Урок 10: Запуск агентов по расписанию или событию с помощью рутин (предварительная версия)

> **Предварительная версия.** Рутины и расширение `azd ai routine` находятся в предварительной версии и могут измениться. Этот урок проверен по Microsoft Learn и работающему сервису 10 декабря 2026 года (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

До этого момента вы запускали каждый запуск агента самостоятельно. A **рутина** указывает Microsoft Foundry вызывать агента при срабатывании триггера: в заданное время, по расписанию cron или при поступлении события. В этом уроке вы создадите простого агента «дайджест ежедневной встречи», запустите его с помощью разовой рутины и рутины cron, изучите запуски и удалите всё созданное.

## Что проверено

| Часть | Статус |
|------|--------|
| Автономные тесты (`tests/test_routines.py`): схема YAML, минимальный интервал cron, вспомогательная логика, команды README, отсутствие идентификаторов | Проходят локально; CI запускает их при каждом запросе на включение изменений |
| Создание агента и рутин с помощью Python SDK; разовая рутина и рутина `*/5` cron сработали и завершились; `enable`, `disable`, `dispatch`, `list`, `delete` | Проверено в работающем сервисе 10 декабря 2026 года |
| `azd ai routine create --file`, `show`, `delete` | Работающий сервис. `list` вернул «Рутины не найдены», хотя рутины существовали; используйте SDK `list` (см. [Устранение неполадок](#troubleshooting)) |
| Чтение ответа агента для запуска рутины | **Не проверено.** Запись о запуске содержит `response_id`, но в нашем тесте запрос к нему через Responses API вернул ошибку 404 |
| Триггеры событий (`github_issue`Teams `custom`) | **Не запускалось.** Для них требуется подключение GitHub или Teams; описание приведено только на основе Learn |
| `azd ai routine update`, а также `create` с `--trigger/--at/--time-zone` флагами | **Не проверено в работающем сервисе** |

## Цели обучения

- Объяснить, что такое рутина и чем она не является.
- Выбрать триггер (разовый, периодический, событийный) и учитывать его ограничения.
- Записать рутину в файл YAML или создать её из командной строки либо с помощью Python.
- Просмотреть историю запусков, приостановить рутину и **удалить её** , чтобы она перестала расходовать токены.

## Предварительные требования

- Уроки 1–2 (агент с подсказкой) и, для размещённого варианта, [Урок 4](../lesson-4-agentdeployment/README.md) и [Урок 5](../lesson-5-hosted-agents-production/README.md).
- Проект Microsoft Foundry с `gpt-5.1` развёртыванием в [поддерживаемом регионе](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North или Norway East).
- Роль **Foundry User** или выше (или выше) для проекта.
- Python 3.12+, Azure CLI (`az login`) и Azure Developer CLI (`azd`) с расширением routines: `azd ext install azure.ai.routines`.

> **Стоимость.** Рутина продолжает срабатывать, и при каждом срабатывании запускается модель, пока вы её не удалите. Удалите все созданные вами рутины. Раздел [Очистка](#clean-up) должен быть первым, о чём вы думаете, а не последним.

## 1. Что такое рутина

Рутина — это сохранённое правило: **один триггер** плюс **одно действие**. При срабатывании триггера Foundry вызывает вашего агента с сохранёнными вами входными данными. Рутина — это не:

| Это не | Почему |
|-----------|-----|
| Вызов [A2A](../lesson-7-multi-agent-a2a/README.md) вызов | A2A — это когда один агент вызывает другой, пока вы ждёте. У рутины нет вызывающей стороны: ею позднее становится платформа. |
| Задание CI или cron на вашем компьютере | Рутина выполняется в Foundry, от имени агента, даже когда ваш ноутбук выключен. |
| Собственный цикл размещённого агента | Размещённый агент выполняет ваш код при вызове. Рутина определяет, *когда* его вызывать. Инструмент напоминаний, доступный только размещённому агенту, позволяет агенту планировать вызовы самостоятельно. |

### Триггеры

| Триггер `type` | Срабатывает | Ограничения |
|----------------|-------|--------|
| `schedule` | По выражению cron из 5 полей | Между запусками должно пройти не менее 5 минут (сервис отклоняет `*/2 * * * *`); `time_zone` обязательное (имя IANA или Windows) |
| `timer` | Один раз, в указанное время ISO 8601 с часовым смещением UTC | Однократное срабатывание; повторов нет |
| `github_issue` | При открытии или закрытии задачи | Требуется подключение GitHub, владелец, репозиторий и `issue_event` |
| `custom` (Teams) | При новом сообщении в канале | Требуется подключение Teams и данные канала |

### Действие, входные данные и идентификатор

- Действие — это `invoke_agent_responses_api` (протокол Responses) или `invoke_agent_invocations_api`. Укажите цель ровно одним из параметров `agent_name` или `agent_endpoint_id`. Подходят агенты с подсказками и размещённые агенты; агенты рабочих процессов не поддерживаются.
- `input` — это то, что получает агент. Для триггеров событий вместо него используются данные события.
- По умолчанию рутина выполняется от имени **идентификатора агента**. `authorization.identity: creator` выполняет её от вашего имени, но задать это можно только при создании рутины.
- Неудачные вызовы повторяются (до 5 раз). Запуск считается завершённым, когда конечная точка агента принимает вызов и возвращает статус 2xx, а не когда агент заканчивает работу.

### Файл YAML или командная строка?

| Используйте | Когда |
|-----|------|
| Файл YAML (`--file`, или `manage_routines.py create FILE`) | Удобно проверять и повторять, можно хранить в системе контроля версий |
| Флаги (`azd ai routine create --trigger ...`) | Быстрый эксперимент |

**Названия полей различаются в разных инструментах.** В файлах в [`routines/`](../../../lesson-10-routines/routines) используются имена в camelCase `azd` ожидает (`cronExpression`, `timeZone`, `agentName`). `azd` отклонён snake_case в `--file` в нашем тесте. В REST API и Python SDK используются snake_case (`cron_expression`), поэтому `manage_routines.py` преобразует их за вас.

## 2. Создание целевого агента

Пример агента содержит только инструкции: он преобразует несколько заметок в дайджест ежедневной встречи из трёх пунктов. Укажите конечную точку, затем создайте агента.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Предварительный просмотр рутины без её запуска

`--dry-run` проверяет файл (минимальный интервал cron, часовой пояс, один триггер, одно поле агента) и выводит тело запроса SDK. Ничего не создаётся.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Разовый запуск через пять минут

`--run-in-minutes` заменяет дату-заполнитель в файле на время «сейчас плюс N минут» в UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Сразу после создания `runs` уже отображается один запуск, `Running` в фазе `queued`. Проверьте ещё раз после наступления заданного времени: статус изменится на `Finished` / `completed`, появится `attempt_source` `timer_delivery`, `response_id` и `task_id`. В нашем тесте запуск завершился примерно через секунду после времени срабатывания.

Запустите рутину по требованию с помощью `dispatch`; входные данные применяются только к этому запуску:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Запуск по расписанию с последующей приостановкой

Создайте рутину для будних дней, просмотрите её, а затем отключите и снова включите. Отключённая рутина никогда не срабатывает.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Два `*.disabled.yaml` файла показывают рутины, созданные с помощью `enabled: false`: итоги за пятницу и рутина с использованием `authorization.identity: creator`. Создайте их отключёнными, просмотрите с помощью `show`, и включайте только тогда, когда это необходимо.

## 6. То же самое с помощью `azd`

`azd` читает те же файлы. Для команд нужна конечная точка проекта (`-p`, а также `azd ai project set`) и выполненный вход в `az` сеанс. На медленном компьютере первый вызов может завершиться ошибкой входа, пока не будет кэширован токен Azure CLI; выполните `az account get-access-token` один раз и повторите попытку.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Флаги предназначены для быстрых экспериментов, например `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Тип триггера, тип действия и идентификатор вызывающей стороны можно задать только при создании; `update` изменяет остальные параметры. Выполните команду `azd ai routine create --help` для просмотра полного списка.

## Очистка

Сначала удалите **рутины, затем агента**. Оставшаяся рутина продолжит вызывать несуществующего агента или расходовать токены, если агент существует. Для имён, которые не были созданы, просто отобразится сообщение «не найдено».

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` перед удалением агента не должно показывать ничего вашего.

## Проверка автономных компонентов

Из корневого каталога репозитория выполните: `python -m unittest discover -v -s tests -p test_routines.py`. Доступ к Azure не требуется.

## Устранение неполадок

| Симптом | Причина и решение |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Интервал cron меньше 5 минут. Используйте `*/5` или больше. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | В команду `azd` создания передан файл snake_case . Используйте camelCase или создайте рутину с помощью `manage_routines.py`. |
| `azd` завершается ошибкой `AzureDeveloperCLICredential: exit status 1` | Медленное получение `az` токена. Выполните `az account get-access-token` один раз, затем повторите попытку. |
| `azd ai routine list` показывает «Рутины не найдены» | Наблюдалось в версии 1.0.0, хотя в сервисе были рутины. Используйте `python manage_routines.py list`. |
| Разовая рутина не срабатывает | `at` время указано в прошлом, отсутствует смещение UTC или рутина отключена. |
| Ошибка 404 при получении `response_id` | запуска наблюдалась в нашем тесте; прочитайте запись о запуске через `runs` вместо этого. |
| Ошибка разрешений | Для проекта необходима роль Foundry User или выше. |

## Что дальше

- Просматривайте запуски рутин, затраты и сбои в [Урок 12: мониторинг в рабочей среде](../lesson-12-production-monitoring/README.md).
- Сравните с вызовами между агентами в [Урок 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Источники

- [Запуск агентов с помощью routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Инструмент напоминаний для размещённых агентов (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->