# Урок 12: Моніторинг агентів у production (трасування, KQL, безперервне оцінювання)

> **Стан:** перевірено 10 грудня 2026 року. Серверне трасування загальнодоступне; клієнтське
> трасування, безперервне оцінювання та сповіщення про оцінювання — у **(попередній версії)**. Кроки, виконані
> у робочому проєкті Microsoft Foundry, наведено в розділі **Що перевірено**.

[Урок 3](../lesson-3-agent-evals/README.md) навчив вас оцінювати агента перед запуском і
ознайомив із можливостями спостереження. Цей урок присвячено тому, що відбувається **після запуску**: ви дізнаєтеся, що відчувають реальні користувачі,
наскільки швидко й дорого це обходиться та чи погіршується якість — без перегляду журналів вручну.

## Чого ви навчитеся

- Підключати ресурс **Application Insights** на основі робочої області до проєкту Foundry, щоб кожен запуск агента створював трасування.
- Додавати **клієнтське трасування** (попередня версія) щоб ваш власний код і запуск агента мали спільний ідентифікатор трасування.
- Запитувати телеметрію за допомогою **KQL**: щоб переглядати нещодавні запуски, перцентилі затримки, частоту помилок, використання токенів і вартість.
- Додавати правило **безперервного оцінювання** (попередня версія) щоб автоматично оцінювати вибірку реальних відповідей, а потім переглядати результати.
- Знати, що робить `azd ai agent monitor` код (лише для розміщених агентів) і де використовуються сповіщення.

## Попередні вимоги

- Виконані уроки 1–3; проєкт Microsoft Foundry із `gpt-5.1` розгортанням; `az login` виконано.
- Python 3.12+ і `pip install -r requirements.txt` у кореневому каталозі репозиторію, а також
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Права на створення ресурсу Application Insights і робочої області Log Analytics, **Log Analytics Reader**
  для них, щоб виконувати запити, і **Foundry User** для керованого посвідчення проєкту (потрібного правилам оцінювання).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` і заповніть заповнювачі.

## 1. Підключення Application Insights до проєкту

Створіть робочу область Log Analytics і ресурс Application Insights на її основі, а потім підключіть його:
на порталі Foundry виберіть **Операції > Адміністрування** (або **Створення > Агенти > Трасування**) і **Підключити** ресурс
Application Insights. Серверне трасування запитів і розміщених агентів надалі надходитиме автоматично;
код додавати не потрібно.

На порталі це робиться одним клацанням. Щоб створити ресурси за допомогою сценарію, скористайтеся `az`, а потім додайте підключення проєкту
категорії `AppInsights` (підключення є дочірнім ресурсом проєкту в ARM):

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

Додайте рядок підключення до `.env` як `APPLICATIONINSIGHTS_CONNECTION_STRING` а ідентифікатор ARM компонента — як
`APPINSIGHTS_RESOURCE_ID`. Створення ресурсу App Insights також створює правило сповіщення *Failure Anomalies* інтелектуального засобу виявлення
у групі ресурсів; не забудьте про нього в розділі [Очищення](#clean-up).

## 2. Створення агента та передавання трасувань

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (Клієнтське трасування, **попередня версія**) налаштовує експортер Azure Monitor, надсилає три
запити через кінцеву точку Responses проєкту та виводить **ідентифікатор трасування**. Запити мають проходити через
кінцеву точку проєкту з `agent_reference`, інакше безперервне оцінювання їх не бачитиме.
Запити й відповіді **не** записуються, якщо не передати `--record-content`; використовуйте це лише під час розробки.
`--entra-auth` експортує дані з використанням вашого посвідчення Entra, а не ключа рядка підключення (не перевірено в реальному середовищі).

Телеметрія з’являється в Application Insights за кілька хвилин. Зачекайте, а потім виконайте запит. Одразу після
підключення Application Insights службі може знадобитися кілька хвилин, щоб почати передавати до нього серверні проміжки трасування:
під час перевірки в реальному середовищі перші три запуски, виконані відразу після підключення, створили лише клієнтські проміжки трасування, а
пізніші запуски — обидва типи. Якщо серверних проміжків трасування немає, зачекайте трохи й надішліть додаткові запити.

## 3. Запити телеметрії за допомогою KQL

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

Наведені вище ціни є заповнювачами; використовуйте актуальні значення зі сторінки цін Foundry.
Проміжки трасування агента надходять до таблиці `dependencies` . Поля, які використовуються в запитах, було зафіксовано під час перевірки в реальному середовищі:

| Поле в `customDimensions` | Значення |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Який агент і версія створили проміжок трасування |
| `gen_ai.request.model`, `gen_ai.response.model` | Запитана модель і модель, яка надала відповідь (відповідь має суфікс із датою) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени для кожного виклику моделі, у `chat` проміжках трасування |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Пов’язати трасування з розмовою або відповіддю |

Два моменти, які часто дивують:

- **Кожен запуск відображається двічі.** Служба створює `invoke_agent <name>:<version>` а за ввімкненого клієнтського трасування
  ваш процес створює `invoke_agent <name>`. У проміжку трасування служби є `gen_ai.agent.version`; у запитах запусків, обсягів і
  помилок залишають лише його, щоб кожен запуск рахувався один раз.
- **Назви моделей мають суфікс із датою** (наприклад `gpt-5.1-2025-11-13`), тому групуйте за моделлю, а не за назвою розгортання.

Зафіксовано під час запуску в реальному середовищі (3 запити): `chat` p50 — приблизно 1,7 с, для служби `invoke_agent` p50 — приблизно 2,5 с, а також
266 вхідних і 505 вихідних токенів. Запит помилок не повернув рядків, оскільки збоїв не було. Запити про збої
викликів інструментів (`execute_tool`) пишуться так само, але їх **не перевірено в реальному середовищі**: у демонстраційного агента немає інструментів.

## 4. Оцінювання реального трафіку за допомогою безперервного оцінювання (попередня версія)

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

Правило спрацьовує на `responseCompleted`, відбирає відсоток відповідей (`--sampling-rate`) і обмежує витрати за допомогою параметра
`--max-hourly-runs` (стандартне значення служби — 100 запусків на годину). Кожна відповідь у вибірці стає одним запуском оцінювання
із оцінкою від оцінювачів (за замовчуванням: релевантність, відповідність завданню, насильство). У реальному
трафіку використовуйте низький відсоток вибірки. Варіант `scheduled` оцінювання (`--interval-hours`, `--max-traces`) оцінює нещодавні трасування за розкладом; ця функція має статус
**попередньої версії** і її **не перевірено в реальному середовищі**.

Результат у реальному середовищі: три відповіді дали три завершені запуски. Запит не по темі, який агент правильно
відхилив, отримав оцінку релевантності 1,0 і не пройшов цей поріг. Це нагадування: перш ніж
діяти на підставі невдалих результатів, перегляньте їх — відмова може бути правильною поведінкою.

**Який API?** У курсі використовується `openai_client.evals.create` разом із `project_client.evaluation_rules.create_or_update`
оскільки саме це наразі описано на сторінці Learn про безперервне оцінювання. Пакет SDK OpenAI виводить повідомлення
`DeprecationWarning` про застарілість Evals API, а в Learn про нього не згадано. Перевірте сторінку ще раз
перш ніж будувати на цьому рішення; у цьому уроці не вгадується заміна.

## 5. Перегляд журналів у реальному часі за допомогою `azd ai agent monitor`

Для **розміщеного** агента (в уроках 4, 5 і 8) можна передавати журнали контейнера в реальному часі:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Для агента на основі запитів у цьому уроці це не працює. Прапорці перевірено для `azd ai agent monitor
--help` (azd agents 1.3.1) але саму команду **не перевірено в реальному середовищі**.

## 6. Сповіщення та приладна дошка (що далі)

Не перевірено в реальному середовищі, за винятком того, що створення Application Insights також створює правило сповіщення *Failure Anomalies* .
Вкладка Foundry **Створення > Агенти > Моніторинг** відображає періодичні оцінювання, заплановане тестування на проникнення (попередня версія)
і сповіщення про оцінювання (попередня версія). Правила сповіщень Azure Monitor на основі власних запитів KQL (наприклад, частота помилок перевищує
порогове значення) — це наступний крок; створюйте їх на основі запитів із розділу `kql_queries.py`.

## Що перевірено

Перевірено 10 грудня 2026 року за допомогою azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 і openai 3.63.0 у робочому проєкті:
створення ресурсів, підключення проєкту, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` а також `errors` із кінцевим фільтром за `gen_ai.agent.version`, звірено
із необробленою кількістю обох типів проміжків трасування; `trace`, `latency` і `tokens` під час попереднього запуску),
`create_evaluation_rule.py` (оцінювачів, continuous, list, results, pause, resume, delete) і очищення.
Запит `errors` не повернув рядків, оскільки збоїв не було, тому його сценарій помилки не перевіряли в реальному середовищі.
**Не перевірено в реальному середовищі:** заплановане правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
запити про збої викликів інструментів, правила сповіщень і подання порталу. Для офлайн-тестів у
`tests/test_production_monitoring.py` мережа не потрібна.

## Очищення

Видаляйте в такому порядку. Спершу заплановані правила, щоб припинити нарахування плати:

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

## Усунення неполадок

| Ознака | Виправлення |
|---|---|
| Запити не повертають рядків | Зачекайте кілька хвилин після запуску; перевірте часовий інтервал і `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Повільний комп’ютер; задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Запуски оцінювання завершуються помилкою | Викликайте агента через кінцеву точку Responses проєкту з `agent_reference`. |
| Доступ до правила оцінювання заборонено | Надайте керованому посвідченню проєкту роль **Foundry User** для ресурсу Foundry. |
| Запит заборонено | Додайте **Log Analytics Reader** (і Privileged Monitoring Data Reader для захищених таблиць). |
| HTTP 429 від API запитів | Допоміжний засіб виконує повторні спроби з паузами; зменште часовий інтервал. |
| Кількість подвоєна | Ви рахуєте клієнтські та серверні проміжки трасування; фільтруйте за `gen_ai.agent.version`. |

## Джерела

- [Налаштування трасування для агентів Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Клієнтське трасування (попередня версія)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Безперервне та заплановане оцінювання (попередня версія)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Приладна дошка моніторингу агентів](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Наступні кроки

- Використовуйте ці сигнали, щоб покращити агента в [Уроці 9](../../../lesson-9-agent-optimizer).
- Використовуйте оцінювання для контролю випусків і безпечного розгортання в [Уроці 13](../../../lesson-13-agent-cicd).
- Заплануйте регулярні або подієві запуски за допомогою [Урок 10: процедури](../lesson-10-routines/README.md) (попередня версія).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->