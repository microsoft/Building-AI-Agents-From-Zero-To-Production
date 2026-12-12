# Урок 12: Моніторинг агентів у робочому середовищі (трасування, KQL, безперервне оцінювання)

> **Стан:** перевірено 10 грудня 2026 року. Трасування на стороні сервера загальнодоступне; трасування на стороні клієнта
> трасування, безперервне оцінювання та сповіщення про оцінювання — це **(попередня версія)**. Виконані кроки
> для живого проєкту Microsoft Foundry наведено в розділі **Що перевірено**.

[Урок 3](../lesson-3-agent-evals/README.md) навчив вас оцінювати агента до запуску та
познайомив із можливостями спостереження. Цей урок присвячено тому, що відбувається **після запуску**: ви дізнаєтеся, що відчувають реальні користувачі
яка швидкість і вартість роботи та чи погіршується якість — без потреби вручну переглядати журнали.

## Чого ви навчитеся

- Підключати до проєкту Foundry ресурс **Application Insights** на основі робочої області, щоб кожен запуск агента створював трасування.
- Додавати **трасування на стороні клієнта** (попередня версія) щоб ваш власний код і запуск агента використовували один ідентифікатор трасування.
- Запитувати телеметрію за допомогою **KQL**: щоб отримувати дані про нещодавні запуски, процентилі затримки, частоту помилок, використання токенів і вартість.
- Додавати **правило безперервного оцінювання** (попередня версія) щоб автоматично оцінювати вибірку поточних відповідей, а потім переглядати результати.
- Знати, що робить `azd ai agent monitor` і (лише для розміщених агентів) і як використовуються сповіщення.

## Попередні вимоги

- Завершені уроки 1–3; проєкт Microsoft Foundry із `gpt-5.1` розгортанням; `az login` завершено.
- Python 3.12+ і `pip install -r requirements.txt` у кореневій папці репозиторію, а також
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- дозвіл на створення ресурсу Application Insights і робочої області Log Analytics, **Log Analytics Reader**
  для виконання запитів і **Foundry User** для керованого посвідчення проєкту (необхідного для правил оцінювання).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` і заповнення заповнювачів.

## 1. Підключення Application Insights до проєкту

Створіть робочу область Log Analytics і ресурс Application Insights на її основі, а потім підключіть його:
на порталі Foundry виберіть **Операція > Адміністратор** (або **Створення > Агенти > Трасування**) і **Підключити** ресурс
Application Insights. Після цього трасування запитів і розміщених агентів на стороні сервера передаватиметься автоматично;
код додавати не потрібно.

На порталі це робиться одним клацанням. Щоб виконати це за допомогою сценарію, створіть ресурси за допомогою `az`а потім додайте підключення до проєкту
категорії `AppInsights` (підключення є дочірнім елементом проєкту в ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Укажіть рядок підключення в `.env` як `APPLICATIONINSIGHTS_CONNECTION_STRING` а ідентифікатор ARM компонента — як
`APPINSIGHTS_RESOURCE_ID`Під час створення ресурсу App Insights також створюється правило *Failure Anomalies* інтелектуального засобу виявлення
сповіщень у групі ресурсів; не забудьте про нього в розділі [Очищення](#clean-up).

## 2. Створення агента та передавання трасувань

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (трасування на стороні клієнта, **попередня версія**) налаштовує експортер Azure Monitor, ставить три
запитання через кінцеву точку Responses проєкту та виводить **ідентифікатор трасування**. Запити мають надходити через
кінцеву точку проєкту з параметром `agent_reference`інакше безперервне оцінювання не зможе їх побачити.
Запити й відповіді **не** записуються, якщо не передати `--record-content`; використовуйте це лише під час розробки.
`--entra-auth` експортує дані з вашим посвідченням Entra замість ключа рядка підключення (не перевірено в робочому середовищі).

Телеметрія з’явиться в Application Insights за кілька хвилин. Зачекайте, а потім виконайте запит. Одразу після
підключення Application Insights службі може знадобитися кілька хвилин, щоб почати передавати до нього проміжки трасування на стороні сервера:
під час перевірки в робочому середовищі перші три запуски одразу після підключення створили лише проміжки на стороні клієнта, а
у пізніших запусках з’явилися обидва типи. Якщо проміжки на стороні сервера відсутні, зачекайте трохи й надішліть ще кілька запитань.

## 3. Запити до телеметрії за допомогою KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Наведені вище ціни є заповнювачами; використовуйте актуальні дані зі сторінки цін Foundry.
Проміжки агента зберігаються в таблиці `dependencies` . Поля, які використовуються в запитах, перевірено під час запуску в робочому середовищі:

| Поле в `customDimensions` | Значення |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Який агент і версія створили проміжок |
| `gen_ai.request.model`, `gen_ai.response.model` | Модель, до якої звернулися, і модель, яка відповіла (відповідь містить суфікс із датою) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени для кожного виклику моделі, у `chat` проміжках |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Зв’язування трасування з розмовою або відповіддю |

Два моменти, які часто дивують:

- **Кожен запуск відображається двічі.** Служба створює `invoke_agent <name>:<version>` а з трасуванням на стороні клієнта
  ваш процес створює `invoke_agent <name>`. Проміжок служби має значення `gen_ai.agent.version`; у запитах щодо запусків, обсягу та
  помилок залишають лише його, щоб кожен запуск підраховувався один раз.
- **Назви моделей містять суфікс із датою** (наприклад `gpt-5.1-2025-11-13`), тому групуйте за моделлю, а не за назвою розгортання.

Зафіксовано під час запуску в робочому середовищі (3 запитання): `chat` p50 — близько 1,7 с, служба `invoke_agent` p50 — близько 2,5 с, а також
266 вхідних і 505 вихідних токенів. Запит про помилки не повернув рядків, оскільки збоїв не було. Запити щодо
помилок виклику інструментів (`execute_tool`) побудовано аналогічно, але їх **не перевірено в робочому середовищі**: у демонстраційного агента немає інструментів.

## 4. Оцінювання поточного трафіку за допомогою безперервного оцінювання (попередня версія)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Правило запускається для `responseCompleted`, вибирає відсоток відповідей (`--sampling-rate`) і обмежує витрати за допомогою параметра
`--max-hourly-runs` (типове значення служби — 100 запусків на годину). Кожна вибрана відповідь стає одним запуском оцінювання
який оцінюють засоби оцінювання (типові: релевантність, дотримання завдання, насильство). У реальному
трафіку використовуйте низьку частоту вибірки. Варіант `scheduled` оцінювання (`--interval-hours`, `--max-traces`) оцінює нещодавні трасування за розкладом; він має статус
**попередньої версії** і його **не перевірено в робочому середовищі**.

Результат у робочому середовищі: три відповіді створили три завершені запуски. Запит не за темою, який агент правильно
відхилив, отримав оцінку релевантності 1,0 і не пройшов цей поріг. Це нагадування: перш ніж
діяти на основі невдалих результатів, перегляньте їх — відмова може бути правильною поведінкою.

**Який API?** У курсі використовується `openai_client.evals.create` і `project_client.evaluation_rules.create_or_update`
оскільки саме цей варіант описано на сторінці Learn про безперервне оцінювання. SDK OpenAI виводить повідомлення
`DeprecationWarning` про застарілий API Evals, а на Learn про нього не згадується. Перевірте сторінку ще раз
перш ніж використовувати цей підхід; у цьому уроці заміну не припускають.

## 5. Перегляд поточних журналів за допомогою `azd ai agent monitor`

Для **розміщеного** агента (з уроків 4, 5 і 8) можна передавати журнали контейнера в реальному часі:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Для агента із запитами це не працює. Прапорці перевірено для `azd ai agent monitor
--help` (azd agents 1.3.1) але команду **не перевірено в робочому середовищі**.

## 6. Сповіщення та інформаційна панель (що далі)

Не перевірено в робочому середовищі, за винятком того, що під час створення Application Insights також створюється правило *Failure Anomalies* .
Вкладка Foundry **Створення > Агенти > Моніторинг** відображає регулярні оцінювання, заплановане тестування на проникнення (попередня версія)
і сповіщення про оцінювання (попередня версія). Правила сповіщень Azure Monitor на основі власних запитів KQL (наприклад, частота помилок перевищує
порогове значення) — це наступний крок; створіть їх на основі запитів у розділі `kql_queries.py`.

## Що перевірено

Перевірено 10 грудня 2026 року за допомогою azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 і openai 3.63.0 у живому проєкті:
створення ресурсів, підключення проєкту, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` і `errors` із завершальним фільтром для `gen_ai.agent.version`, перевірено
за необробленим підрахунком обох типів проміжків; `trace`, `latency` і `tokens` під час попереднього запуску),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) і очищення.
Запит `errors` не повернув рядків, оскільки збоїв не було, тож шлях обробки помилок не перевірено в реальному середовищі.
**Не перевірено в робочому середовищі:** заплановане правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
запити щодо помилок виклику інструментів, правила сповіщень і подання порталу. Для автономних тестів у
`tests/test_production_monitoring.py` мережа не потрібна.

## Очищення

Видаляйте в такому порядку. Спочатку заплановані правила, щоб припинити нарахування плати:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Усунення несправностей

| Ознака | Виправлення |
|---|---|
| Запити не повертають рядків | Зачекайте кілька хвилин після запуску; перевірте часовий проміжок і `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Повільний комп’ютер; задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Запуски оцінювання завершуються помилкою | Викликайте агента через кінцеву точку Responses проєкту з параметром `agent_reference`. |
| У дозволі для правила оцінювання відмовлено | Надайте керованому посвідченню проєкту роль **Foundry User** для ресурсу Foundry. |
| Запит заборонено | Додайте роль **Log Analytics Reader** (і Privileged Monitoring Data Reader для захищених таблиць). |
| HTTP 429 від API запитів | Допоміжна функція повторює спроби з паузами; зменште часовий проміжок. |
| Кількість подвоюється | Ви рахуєте проміжки клієнта та служби; відфільтруйте за `gen_ai.agent.version`. |

## Джерела

- [Налаштування трасування для агентів Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Трасування на стороні клієнта (попередня версія)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Безперервне та заплановане оцінювання (попередня версія)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Інформаційна панель моніторингу агентів](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Наступні кроки

- Скористайтеся цими сигналами, щоб покращити агента в [уроці 9](../../../lesson-9-agent-optimizer).
- Контролюйте випуски за допомогою оцінювань і безпечно розгортайте в [уроці 13](../../../lesson-13-agent-cicd).
- Заплануйте регулярні або подієві запуски в [уроці 10: процедури](../lesson-10-routines/README.md) (попередня версія).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->