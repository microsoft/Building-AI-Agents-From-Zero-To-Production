# Урок 10: Запуск агентів за розкладом або подією за допомогою рутин (попередня версія)

> **Попередня версія.** Рутини та `azd ai routine` розширення перебувають у попередній версії та можуть змінитися. Цей урок перевірено за Microsoft Learn і в робочій службі 10 грудня 2026 року (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Досі ви запускали кожен агент самостійно. А **рутина** вказує Microsoft Foundry запускати агента, коли спрацьовує тригер: у певний час, за розкладом cron або після надходження події. У цьому уроці ви створите простого агента для «короткого звіту зі стендапу», запустите його за допомогою одноразової рутини та рутини cron, переглянете запуски й видалите все створене.

## Що перевірено

| Частина | Стан |
|------|--------|
| Автономні тести (`tests/test_routines.py`): схема YAML, мінімальний інтервал cron, допоміжна логіка, команди README, відсутність ідентифікаторів | Успішно локально; CI запускає їх під час кожного запиту на злиття |
| Створення агента й рутин за допомогою Python SDK; одноразова рутина та рутина `*/5` cron спрацювали й завершилися; `enable`, `disable`, `dispatch`, `list`, `delete` | Запуск у робочій службі 10 грудня 2026 року |
| `azd ai routine create --file`, `show`, `delete` | Робочий запуск. `list` повернув «Рутин не знайдено», хоча рутини існували; використовуйте SDK `list` (див. [Усунення несправностей](#troubleshooting)) |
| Перегляд відповіді агента для запуску рутини | **Не перевірено.** Запис запуску містить `response_id`, але під час нашої перевірки запит до API Responses повернув помилку 404 |
| Тригери подій (`github_issue`, Teams `custom`) | **Не запускалося.** Для цього потрібне підключення GitHub або Teams; опис наведено лише за матеріалами Learn |
| `azd ai routine update`, а також `create` із `--trigger/--at/--time-zone` прапорцями | **Не запускалося в робочій службі** |

## Цілі навчання

- Пояснити, що таке рутина, а чим вона не є.
- Вибрати тригер (одноразовий, періодичний, подія) і врахувати його обмеження.
- Створити рутину у файлі YAML або через командний рядок чи Python.
- Переглядати історію запусків, призупиняти рутину та **видаляти її** щоб припинити витрачання токенів.

## Вимоги

- Уроки 1–2 (агент із запитом) і, для розміщеного сценарію, [Урок 4](../lesson-4-agentdeployment/README.md) і [Урок 5](../lesson-5-hosted-agents-production/README.md).
- Проєкт Microsoft Foundry із `gpt-5.1` розгортанням у [підтримуваному регіоні](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North чи Norway East).
- Роль **Користувач Foundry** або вища (або вища) у проєкті.
- Python 3.12+, Azure CLI (`az login`) і Azure Developer CLI (`azd`) із розширенням routines: `azd ext install azure.ai.routines`.

> **Вартість.** Рутина продовжує спрацьовувати, і кожне спрацювання запускає модель, доки ви її не видалите. Видаліть усі створені вами рутини. Розділ [Очищення](#clean-up) має бути першим, про що ви подумаєте, а не останнім.

## 1. Що таке рутина

Рутина — це збережене правило: **один тригер** плюс **одна дія**. Коли спрацьовує тригер, Foundry викликає вашого агента з указаними вами вхідними даними. Рутина — це не:

| Це не | Чому |
|-----------|-----|
| Виклик [A2A](../lesson-7-multi-agent-a2a/README.md) виклик | A2A — це виклик одним агентом іншого, поки ви чекаєте. У рутини немає ініціатора: ним стає платформа пізніше. |
| Завдання CI або cron на вашому комп’ютері | Вона працює у Foundry з ідентичністю агента, навіть коли ваш ноутбук вимкнено. |
| Власний цикл розміщеного агента | Розміщений агент запускає ваш код під час виклику. Рутина визначає, *коли* його викликати. Інструмент нагадувань, доступний лише розміщеним агентам, дає агенту змогу планувати виклики самостійно. |

### Тригери

| Тригер `type` | Спрацьовує | Обмеження |
|----------------|-------|--------|
| `schedule` | За 5-польовим виразом cron | Між запусками має минати щонайменше 5 хвилин (служба відхиляє `*/2 * * * *`); `time_zone` обов’язкове (ім’я IANA або Windows) |
| `timer` | Одноразово, у часі ISO 8601 зі зміщенням UTC | Одноразове спрацювання; не повторюється |
| `github_issue` | Коли проблему відкрито або закрито | Потрібне підключення GitHub, власник, репозиторій і `issue_event` |
| `custom` (Teams) | Після нового повідомлення в каналі | Потрібне підключення Teams і відомості про канал |

### Дія, вхідні дані та ідентичність

- Дія — це `invoke_agent_responses_api` (протокол Responses) або `invoke_agent_invocations_api`. Укажіть ціль рівно одним із параметрів `agent_name` або `agent_endpoint_id`. Працюють агенти із запитами та розміщені агенти; агенти робочих процесів не підтримуються.
- `input` — це дані, які отримує агент. Для тригерів подій їх замінює корисне навантаження події.
- За замовчуванням рутина запускається від імені **ідентичності агента**. `authorization.identity: creator` запускає її від вашого імені, але це можна вказати лише під час створення рутини.
- Невдалі виклики повторюються (до 5 спроб). Запуск позначається як завершений, коли кінцева точка агента приймає виклик зі статусом 2xx, а не коли агент завершує свою роботу.

### Файл YAML чи командний рядок?

| Використовуйте | Коли |
|-----|------|
| Файл YAML (`--file`, або `manage_routines.py create FILE`) | Можна перевірити й повторити, додати до системи керування версіями |
| Прапорці (`azd ai routine create --trigger ...`) | Швидкий експеримент |

**Назви полів різняться залежно від інструмента.** У файлах у [`routines/`](../../../lesson-10-routines/routines) використовуються назви у camelCase `azd` очікує (`cronExpression`, `timeZone`, `agentName`). `azd` відхилено snake_case у `--file` у нашій перевірці. У REST API та Python SDK використовується snake_case (`cron_expression`), тож `manage_routines.py` виконує перетворення за вас.

## 2. Створення цільового агента

Приклад агента містить лише інструкції: він перетворює кілька нотаток на короткий звіт зі стендапу з трьох пунктів. Укажіть кінцеву точку, а потім створіть агента.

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

## 3. Попередній перегляд рутини без її запуску

`--dry-run` перевіряє файл (мінімальний інтервал cron, часовий пояс, один тригер, одне поле агента) і виводить тіло запиту SDK. Нічого не створюється.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Одноразовий запуск через п’ять хвилин

`--run-in-minutes` замінює дату-заповнювач у файлі на значення «поточний час плюс N хвилин» у форматі UTC.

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

Одразу після створення `runs` вже відображається один запуск `Running` у стані `queued`. Перевірте ще раз після настання запланованого часу: він стане `Finished` / `completed`, із `attempt_source` `timer_delivery`, `response_id` і `task_id`. У нашій перевірці запуск завершився приблизно через секунду після часу спрацювання.

Запустіть рутину за вимогою за допомогою `dispatch`; вхідні дані застосовуються лише до цього запуску:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Запуск за розкладом, а потім призупинення

Створіть рутину для будніх днів, перегляньте її список, а потім вимкніть і знову ввімкніть її. Вимкнена рутина ніколи не спрацьовує.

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

Два `*.disabled.yaml` файли показують рутини, створені за допомогою `enabled: false`: підсумок п’ятниці та рутина з використанням `authorization.identity: creator`. Створіть їх вимкненими, перегляньте за допомогою `show`, і вмикайте лише тоді, коли це потрібно.

## 6. Те саме за допомогою `azd`

`azd` читає ті самі файли. Для команд потрібна кінцева точка проєкту (`-p`, або `azd ai project set`) і активний сеанс `az` . На повільному комп’ютері перший виклик може завершитися помилкою входу, доки не буде кешовано маркер Azure CLI; виконайте команду `az account get-access-token` один раз і повторіть спробу.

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

Прапорці призначені для швидких експериментів, наприклад `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Тип тригера, тип дії та ідентичність виклику можна встановити лише під час створення; `update` змінює решту. Виконайте `azd ai routine create --help` щоб переглянути повний список.

## Очищення

Спершу видаліть **рутини, а потім агента**. Залишена рутина й далі викликатиме агента, якого вже не існує, або витрачатиме токени, якщо агент існує. Для назв, які не були створені, просто з’явиться повідомлення «не знайдено».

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

`list` перед видаленням агента має показувати, що у вас нічого не залишилося.

## Тестування автономних частин

Із кореневої папки репозиторію виконайте: `python -m unittest discover -v -s tests -p test_routines.py`. Доступ до Azure не потрібен.

## Усунення несправностей

| Ознака | Причина та виправлення |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Інтервал cron менший за 5 хвилин. Використовуйте `*/5` або більший інтервал. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Для команди `azd` create ви вказали snake_case файл. Використовуйте camelCase або створіть його за допомогою `manage_routines.py`. |
| `azd` завершується помилкою `AzureDeveloperCLICredential: exit status 1` | Повільне отримання `az` маркера. Виконайте `az account get-access-token` один раз, а потім повторіть спробу. |
| `azd ai routine list` повідомляє «Рутин не знайдено» | Спостерігалося у версії 1.0.0, коли в службі були рутини. Використовуйте `python manage_routines.py list`. |
| Одноразова рутина не спрацьовує | `at` час минув, не вказано зміщення UTC або рутину вимкнено. |
| Помилка 404 під час отримання `response_id` | запуску. Спостерігалося під час нашої перевірки; натомість перегляньте запис запуску з `runs` . |
| Помилка дозволу | У проєкті потрібна роль «Користувач Foundry» або вища. |

## Наступні кроки

- Перегляд запусків рутин, витрат і помилок у [Уроці 12: Моніторинг у робочому середовищі](../lesson-12-production-monitoring/README.md).
- Порівняння з викликами між агентами в [Уроці 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Джерела

- [Запуск агентів за допомогою рутин (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Інструмент нагадувань для розміщених агентів (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->