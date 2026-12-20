# Урок 10. Запуск агентов по расписанию или событию с помощью routines (предварительная версия)

> **Предварительная версия.** Routines и расширение `azd ai routine` находятся в предварительной версии и могут измениться. Этот урок проверен по Microsoft Learn и работающему сервису 10 декабря 2026 года (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

До этого момента вы запускали каждый сеанс агента самостоятельно. A **routine** указывает Microsoft Foundry запускать агента при срабатывании триггера: в заданное время, по расписанию cron или при поступлении события. В этом уроке вы создадите простого агента для дайджеста ежедневной встречи, запустите его с помощью одноразовой routine и routine cron, изучите запуски и удалите всё созданное.

## Что проверено

| Раздел | Статус |
|------|--------|
| Автономные тесты (`tests/test_routines.py`): схема YAML, минимальный интервал cron, логика вспомогательных функций, команды README, отсутствие идентификаторов | Локально пройдены; CI запускает их при каждом pull request |
| Создание агента и routines с помощью Python SDK; одноразовая routine и `*/5` routine cron сработали и завершились; `enable`, `disable`, `dispatch`, `list`, `delete` | Запуск в рабочей среде 10 декабря 2026 года |
| `azd ai routine create --file`, `show`, `delete` | Рабочий запуск. `list` вернуло «Routines не найдены», хотя routines существовали; используйте SDK, чтобы `list` (см. [Устранение неполадок](#troubleshooting)) |
| Чтение ответа агента для запуска routine | **Не проверено.** Запись запуска содержит `response_id`, но при попытке получить его через Responses API в нашем тесте вернулась ошибка 404 |
| Триггеры событий (`github_issue`, Teams `custom`) | **Не запускалось.** Для них требуется подключение GitHub или Teams; описание приведено только на основе Learn |
| `azd ai routine update`, а также `create` с `--trigger/--at/--time-zone` флагами | **Не запускалось в рабочей среде** |

## Цели обучения

- Объяснять, что такое routine и чем она не является.
- Выбирать триггер (одноразовый, повторяющийся или событийный) и учитывать его ограничения.
- Записывать routine в файл YAML или создавать её из командной строки либо с помощью Python.
- Просматривать историю запусков, приостанавливать routine и **удалять её** , чтобы она перестала расходовать токены.

## Предварительные требования

- Уроки 1–2 (агент с промптом) и, для размещённого сценария, [урок 4](../lesson-4-agentdeployment/README.md) и [урок 5](../lesson-5-hosted-agents-production/README.md).
- Проект Microsoft Foundry с `gpt-5.1` развёртыванием в [поддерживаемом регионе](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North или Norway East).
- Роль **Foundry User** или выше (на проекте) .
- Python 3.12+, Azure CLI (`az login`) и Azure Developer CLI (`azd`) с расширением routines: `azd ext install azure.ai.routines`.

> **Стоимость.** Routine продолжает срабатывать, и при каждом срабатывании запускается модель, пока вы её не удалите. Удаляйте все созданные вами routines. Раздел [Очистка](#clean-up) должен быть у вас на виду с самого начала, а не в конце.

## 1. Что такое routine

Routine — это сохранённое правило: **один триггер** плюс **одно действие**. Когда срабатывает триггер, Foundry вызывает агента, передавая ему сохранённые вами данные. Routine — это не:

| Это не | Почему |
|-----------|-----|
| Вызов [A2A](../lesson-7-multi-agent-a2a/README.md) — это | вызов |
| одного агента другим, пока вы ждёте. У routine нет вызывающего: им становится платформа, позднее. | Задание CI или cron на вашем компьютере |
| Оно выполняется в Foundry с идентификатором агента, даже если ваш ноутбук выключен. | Собственный цикл размещённого агента *Размещённый агент запускает ваш код при вызове. Routine определяет,* когда |

### его вызвать. Инструмент напоминаний, доступный только размещённым агентам, позволяет агенту планировать вызовы самостоятельно.

| Триггеры `type` | Триггер | Срабатывает |
|----------------|-------|--------|
| `schedule` | Ограничения | По пяти полям выражения cron (Интервал между запусками — не менее 5 минут `*/2 * * * *`); `time_zone` При открытии или закрытии issue (Сервис отклоняет) |
| `timer` | требуется | имя часового пояса IANA или Windows |
| `github_issue` | Один раз, в указанное время ISO 8601 со смещением UTC | Однократное срабатывание; повторов нет `issue_event` |
| `custom` (Teams) | При открытии или закрытии issue | Требуется подключение GitHub, владелец, репозиторий и |

### При новом сообщении в канале

- Требуется подключение Teams и сведения о канале `invoke_agent_responses_api` (Действие, входные данные и идентификатор) Действие — это `invoke_agent_invocations_api`протокол Responses `agent_name` или `agent_endpoint_id`. Укажите целевой объект ровно одним из значений
- `input` или
- . Подходят агенты с промптами и размещённые агенты; агенты workflow не поддерживаются. **— это данные, которые получает агент. Для триггеров событий они заменяются полезной нагрузкой события.**. `authorization.identity: creator` По умолчанию routine запускается с
- идентификатором агента (запускает её от вашего имени, но указать это можно только при создании routine.)При сбое отправки выполняется до 5 повторных попыток

### . Запуск помечается как завершённый, когда конечная точка агента принимает вызов с кодом состояния 2xx, а не когда агент завершает свою работу.

| Файл YAML или командная строка? | Используйте |
|-----|------|
| Когда (`--file`Файл YAML `manage_routines.py create FILE`) | его можно проверять и использовать повторно, а также хранить в системе контроля версий |
| Флаги (`azd ai routine create --trigger ...`) | подходят для быстрого эксперимента |

**Названия полей различаются в зависимости от инструмента.** В файлах [`routines/`](../../../lesson-10-routines/routines) используются имена в camelCase `azd` ожидает (`cronExpression`, `timeZone`, `agentName`). `azd` отклонён snake_case в `--file` в нашем тесте. REST API и Python SDK используют snake_case (`cron_expression`), поэтому `manage_routines.py` выполняет преобразование за вас.

## 2. Создание целевого агента

В примере агенту заданы только инструкции: он преобразует несколько заметок в дайджест встречи из трёх пунктов. Укажите конечную точку, а затем создайте агента.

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

## 3. Предварительный просмотр routine без отправки

`--dry-run` проверяет файл (минимальный интервал cron, часовой пояс, один триггер и одно поле агента) и выводит тело запроса SDK. Ничего не создаётся.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Однократный запуск через пять минут

`--run-in-minutes` заменяет дату-заполнитель в файле на значение «текущее время плюс N минут» в UTC.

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

Сразу после создания `runs` уже показывает один запуск, `Running` находящийся в состоянии `queued`. Проверьте ещё раз после наступления заданного времени: состояние станет `Finished` / `completed`, появится `attempt_source` `timer_delivery`, `response_id` и `task_id`. В нашем тесте запуск завершился примерно через секунду после времени срабатывания триггера.

Запустить routine по запросу можно с помощью `dispatch`; указанные входные данные применяются только к этому запуску:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Запуск по расписанию и приостановка

Создайте routine для будних дней, выведите её список, затем отключите и снова включите. Отключённая routine не срабатывает.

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

В двух `*.disabled.yaml` файлах показаны routines, созданные с помощью `enabled: false`: одна для итогов недели в пятницу, другая использует `authorization.identity: creator`. Создайте их отключёнными, просмотрите с помощью `show`, а включайте только тогда, когда это действительно нужно.

## 6. То же самое с помощью `azd`

`azd` читает те же файлы. Для команд требуются конечная точка проекта (`-p`, либо `azd ai project set`) и выполненный вход в `az` сеанс. На медленном компьютере первый вызов может завершиться ошибкой входа, пока не будет кэширован токен Azure CLI; выполните `az account get-access-token` один раз и повторите попытку.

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

Флаги предназначены для быстрых экспериментов, например `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Тип триггера, тип действия и идентификатор отправителя можно задать только при создании; `update` позволяет изменить остальные параметры. Полный список см. в `azd ai routine create --help` .

## Очистка

Сначала удалите **routines, затем агента**. Оставшаяся routine продолжит вызывать уже несуществующего агента или расходовать токены, если агент всё ещё существует. Для имён, которые не были созданы, просто выводится сообщение «не найдено».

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

`list` Перед удалением агента команда

## должна показывать, что ваших объектов не осталось.

Проверка автономных компонентов `python -m unittest discover -v -s tests -p test_routines.py`В корне репозитория выполните:

## . Доступ к Azure не требуется.

| Устранение неполадок | Проблема |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Причина и решение `*/5` Интервал cron меньше 5 минут. Укажите |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | или больше. `azd` В команду snake_case создания был передан `manage_routines.py`. |
| `azd` файл. Используйте camelCase или создайте его с помощью `AzureDeveloperCLICredential: exit status 1` | Завершилось ошибкой `az` из-за задержки получения токена. Выполните `az account get-access-token` один раз, затем повторите попытку. |
| `azd ai routine list` Появляется сообщение «Routines не найдены» | Наблюдалось в версии 1.0.0, когда в сервисе были routines. Используйте `python manage_routines.py list`. |
| Одноразовая routine не срабатывает | `at` — возможно, заданное время уже прошло, отсутствует смещение UTC или routine отключена. |
| Ошибка 404 при получении `response_id` | запуска. Наблюдалось в нашем тесте; вместо этого прочитайте запись запуска из `runs` . |
| Ошибка доступа | Вам нужна роль Foundry User или выше в проекте. |

## Следующие шаги

- Отслеживайте запуски routines, расходы и сбои в [уроке 12: мониторинг в рабочей среде](../lesson-12-production-monitoring/README.md).
- Сравните с вызовами между агентами в [уроке 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Источники

- [Запуск агентов с помощью routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Инструмент напоминаний для размещённых агентов (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->