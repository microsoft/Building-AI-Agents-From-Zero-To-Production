# Урок 10: Запускайте агентів за розкладом або подією за допомогою процедур (попередня версія)

> **Попередня версія.** Процедури та `azd ai routine` розширення доступні в попередній версії й можуть змінитися. Цей урок перевірено за Microsoft Learn і робочою службою 10 грудня 2026 року (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Досі ви запускали кожен запуск агента самостійно. A **процедура** вказує Microsoft Foundry викликати агента для вас, коли спрацьовує тригер: у певний час, за розкладом cron або після надходження події. У цьому уроці ви створите простого агента «дайджест щоденної наради», запустите його за допомогою одноразової процедури та процедури cron, переглянете запуски й видалите все.

## Що перевірено

| Частина | Стан |
|------|--------|
| Офлайн-тести (`tests/test_routines.py`): схема YAML, мінімальний інтервал cron, допоміжна логіка, команди README, без ідентифікаторів | Локально проходять; CI запускає їх під час кожного запиту на злиття |
| Створення агента й процедур за допомогою Python SDK; одноразова процедура та процедура `*/5` cron спрацювали й завершилися; `enable`, `disable`, `dispatch`, `list`, `delete` | Запуск у робочому середовищі 10 грудня 2026 року |
| `azd ai routine create --file`, `show`, `delete` | Запуск у робочому середовищі. `list` повернув «Процедур не знайдено», хоча процедури існували; скористайтеся SDK `list` (див. [Усунення несправностей](#troubleshooting)) |
| Перегляд відповіді агента для запуску процедури | **Не перевірено.** Запис запуску містить `response_id`, але запит до нього через Responses API під час нашого тесту повернув 404 |
| Тригери подій (`github_issue`, Teams `custom`) | **Не запускали.** Потрібне підключення до GitHub або Teams; описано лише за матеріалами Learn |
| `azd ai routine update`, а також `create` з `--trigger/--at/--time-zone` прапорцями | **Не запускали в робочому середовищі** |

## Цілі навчання

- Пояснити, що таке процедура, а чим вона не є.
- Вибрати тригер (одноразовий, періодичний, подієвий) і враховувати його обмеження.
- Створити процедуру у файлі YAML або за допомогою командного рядка чи Python.
- Переглядати історію запусків, призупиняти процедуру та **видаляти її** щоб припинити витрачання токенів.

## Попередні вимоги

- Уроки 1–2 (агент із підказкою) і, для розміщеного варіанта, [урок 4](../lesson-4-agentdeployment/README.md) і [урок 5](../lesson-5-hosted-agents-production/README.md).
- Проєкт Microsoft Foundry із `gpt-5.1` розгортанням у [підтримуваному регіоні](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North чи Norway East).
- Роль **Користувач Foundry** або вище (або вище) у проєкті.
- Python 3.12+, Azure CLI (`az login`) і Azure Developer CLI (`azd`) із розширенням routines: `azd ext install azure.ai.routines`.

> **Вартість.** Процедура спрацьовує знову й знову, а кожне спрацювання запускає модель, доки ви її не видалите. Видаліть кожну створену процедуру. Розділ [Очищення](#clean-up) має бути першим у ваших думках, а не останнім.

## 1. Що таке процедура

Процедура — це збережене правило: **один тригер** плюс **одна дія**. Коли тригер спрацьовує, Foundry викликає вашого агента з указаними вами вхідними даними. Процедура — це не:

| Це не | Чому |
|-----------|-----|
| Виклик [A2A](../lesson-7-multi-agent-a2a/README.md) виклик | A2A — це коли один агент викликає інший, поки ви чекаєте. У процедури немає викликача: ним згодом стає платформа. |
| Завдання CI або cron на вашому комп’ютері | Вона виконується у Foundry з ідентичністю агента, навіть коли ваш ноутбук вимкнено. |
| Власний цикл розміщеного агента | Розміщений агент запускає ваш код під час виклику. Процедура визначає, *коли* його викликати. Інструмент нагадувань, доступний лише для розміщених агентів, дозволяє агенту планувати виклики самостійно. |

### Тригери

| Тригер `type` | Спрацьовує | Обмеження |
|----------------|-------|--------|
| `schedule` | За виразом cron із 5 полів | Щонайменше 5 хвилин між запусками (служба відхиляє `*/2 * * * *`); `time_zone` обов’язкова (назва IANA або Windows) |
| `timer` | Одноразово, у часі ISO 8601 зі зсувом UTC | Одноразове спрацювання; не повторюється |
| `github_issue` | Коли проблему відкривають або закривають | Потрібне підключення до GitHub, власник, репозиторій і `issue_event` |
| `custom` (Teams) | Після нового повідомлення в каналі | Потрібне підключення до Teams і відомості про канал |

### Дія, вхідні дані та ідентичність

- Дія — це `invoke_agent_responses_api` (протокол Responses) або `invoke_agent_invocations_api`. Укажіть ціль рівно одним із параметрів `agent_name` або `agent_endpoint_id`. Агенти з підказками та розміщені агенти працюють; агенти робочих процесів — ні.
- `input` — це те, що отримує агент. Для тригерів подій його замінює корисне навантаження події.
- За замовчуванням процедура виконується з **ідентичністю агента**. `authorization.identity: creator` виконує її від вашого імені, але це можна задати лише під час створення процедури.
- Невдалі виклики повторюються (до 5 спроб). Запуск позначається як завершений, коли кінцева точка агента приймає виклик зі статусом 2xx, а не коли агент завершує свою роботу.

### Файл YAML чи командний рядок?

| Використовуйте | Коли |
|-----|------|
| Файл YAML (`--file`, або `manage_routines.py create FILE`) | Можна перевіряти й повторно використовувати, додавати до системи керування версіями |
| Прапорці (`azd ai routine create --trigger ...`) | Швидкий експеримент |

**Назви полів відрізняються залежно від засобу.** Файли в [`routines/`](../../../lesson-10-routines/routines) використовують назви у форматі camelCase `azd` очікує (`cronExpression`, `timeZone`, `agentName`). `azd` відхилено snake_case у `--file` під час нашого тесту. REST API та Python SDK використовують snake_case (`cron_expression`), тому `manage_routines.py` перетворює їх автоматично.

## 2. Створення цільового агента

Приклад агента містить лише інструкції: він перетворює кілька нотаток на дайджест щоденної наради з трьох пунктів. Укажіть кінцеву точку, а потім створіть агента.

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

## 3. Попередній перегляд процедури без її запуску

`--dry-run` перевіряє файл (мінімальний інтервал cron, часовий пояс, один тригер, одне поле агента) і виводить тіло запиту SDK. Нічого не створюється.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Запуск один раз через п’ять хвилин

`--run-in-minutes` замінює дату-заповнювач у файлі значенням «поточний час плюс N хвилин» у UTC.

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

Одразу після створення `runs` вже показує один запуск `Running` у фазі `queued`. Перевірте знову після настання заданого часу: він переходить у стан `Finished` / `completed`, із `attempt_source` `timer_delivery`, значенням `response_id` і значенням `task_id`. У нашому тесті запуск завершився приблизно через секунду після часу спрацювання тригера.

Запустіть процедуру на вимогу за допомогою `dispatch`; вхідні дані застосовуються лише до цього запуску:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Запуск за розкладом, а потім призупинення

Створіть процедуру для будніх днів, виведіть її список, а потім вимкніть і знову ввімкніть її. Вимкнена процедура ніколи не спрацьовує.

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

Два `*.disabled.yaml` файли показують процедури, створені за допомогою `enabled: false`: підсумок тижня в п’ятницю та процедуру з використанням `authorization.identity: creator`. Створіть їх вимкненими, перегляньте за допомогою `show`, і вмикайте лише за потреби.

## 6. Те саме за допомогою `azd`

`azd` читає ті самі файли. Для команд потрібна кінцева точка проєкту (`-p`, або `azd ai project set`) і активний сеанс `az` . На повільному комп’ютері перший виклик може завершитися помилкою входу, доки не буде кешовано маркер Azure CLI; виконайте `az account get-access-token` один раз і повторіть спробу.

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

Прапорці призначені для швидких експериментів, наприклад `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Тип тригера, тип дії та ідентичність виклику можна задати лише під час створення; `update` змінює решту. Виконайте `azd ai routine create --help` щоб переглянути повний список.

## Очищення

Спершу видаліть **процедури, а потім агента**. Залишена процедура продовжить викликати агента, якого вже не існує, або витрачати токени, якщо він існує. Для назв, які не були створені, просто відображається повідомлення «не знайдено».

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

`list` перед видаленням агента має показувати, що ваших процедур немає.

## Перевірка офлайн-компонентів

У корені репозиторію виконайте: `python -m unittest discover -v -s tests -p test_routines.py`. Доступ до Azure не потрібен.

## Усунення несправностей

| Ознака | Причина та виправлення |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Інтервал cron менший за 5 хвилин. Використовуйте `*/5` або більший інтервал. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ви передали команді `azd` створення файл snake_case . Використовуйте camelCase або створіть його за допомогою `manage_routines.py`. |
| `azd` завершується помилкою `AzureDeveloperCLICredential: exit status 1` | Повільне отримання `az` маркера. Виконайте `az account get-access-token` один раз, а потім повторіть спробу. |
| `azd ai routine list` показує «Процедур не знайдено» | Спостерігалося у версії 1.0.0, коли у службі були процедури. Скористайтеся `python manage_routines.py list`. |
| Одноразова процедура не спрацьовує | `at` має минулу дату, не містить зсуву UTC або процедура вимкнена. |
| 404 під час отримання `response_id` | У нашому тесті спостерігалося; натомість прочитайте запис запуску з `runs` . |
| Помилка дозволів | Вам потрібна роль «Користувач Foundry» або вище в проєкті. |

## Наступні кроки

- Переглядайте запуски процедур, витрати й помилки в [Урок 12: моніторинг у робочому середовищі](../lesson-12-production-monitoring/README.md).
- Порівняйте з викликами між агентами в [Урок 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Джерела

- [Запуск агентів за допомогою процедур (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Інструмент нагадувань для розміщених агентів (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->