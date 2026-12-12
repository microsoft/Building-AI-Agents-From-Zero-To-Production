# Урок 12. Мониторинг агентов в рабочей среде (трассировка, KQL, непрерывная оценка)

> **Статус:** проверено 10 декабря 2026 г. Трассировка на стороне сервера доступна всем; на стороне клиента
> трассировка, непрерывная оценка и оповещения об оценке доступны в **(предварительной версии)**. Шаги, выполненные
> в работающем проекте Microsoft Foundry, перечислены в разделе **Что проверено**.

[В уроке 3](../lesson-3-agent-evals/README.md) вы научились оценивать агента до запуска и
познакомились с наблюдаемостью. В этом уроке речь пойдёт о том, что происходит **после запуска**: вы узнаете, что испытывают реальные пользователи,
как быстро и дорого всё обходится, а также ухудшается ли качество, — без необходимости вручную просматривать журналы.

## Чему вы научитесь

- Подключать ресурс **Application Insights** на основе рабочей области к проекту Foundry, чтобы каждый запуск агента создавал трассировки.
- Добавлять **трассировку на стороне клиента** (в предварительной версии) чтобы ваш код и запуск агента использовали один и тот же идентификатор трассировки.
- Запрашивать телеметрию с помощью **KQL**: для анализа недавних запусков, процентилей задержки, частоты ошибок, использования токенов и стоимости.
- Добавлять правило **непрерывной оценки** (в предварительной версии) чтобы автоматически оценивалась выборка реальных ответов, а затем просматривать результаты.
- Понимать, для чего предназначен `azd ai agent monitor` и (только для размещённых агентов) и где применяются оповещения.

## Предварительные требования

- Пройдены уроки 1–3; есть проект Microsoft Foundry с `gpt-5.1` развёртыванием; `az login` выполнено.
- Python 3.12+ и `pip install -r requirements.txt` в корне репозитория, а также
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Права на создание ресурса Application Insights и рабочей области Log Analytics, **роль Log Analytics Reader**
  для них, чтобы выполнять запросы, и роль **Foundry User** для управляемого удостоверения проекта (— она нужна правилам оценки).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и заполните заполнители.

## 1. Подключение Application Insights к проекту

Создайте рабочую область Log Analytics и ресурс Application Insights на основе рабочей области, затем подключите его:
на портале Foundry выберите **Эксплуатация > Администрирование** (или **Создание > Агенты > Трассировки**) и **Подключить** ресурс
Application Insights. Трассировки запросов для агентов на основе промптов и размещённых агентов будут поступать автоматически;
добавлять код не нужно.

На портале это делается одним щелчком. Чтобы выполнить настройку с помощью скрипта, создайте ресурсы с помощью `az`, затем добавьте подключение проекта
категории `AppInsights` (это подключение является дочерним ресурсом проекта в ARM):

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

Поместите строку подключения в `.env` как `APPLICATIONINSIGHTS_CONNECTION_STRING` а идентификатор ARM компонента — в
`APPINSIGHTS_RESOURCE_ID`. При создании ресурса App Insights также создаётся правило оповещения интеллектуального детектора *Failure Anomalies* (аномалии сбоев)
в группе ресурсов; не забудьте удалить его при [очистке](#clean-up).

## 2. Создание агента и отправка трассировок

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (трассировку на стороне клиента **в предварительной версии**) настраивает экспортёр Azure Monitor, задаёт три
вопроса через конечную точку Responses проекта и выводит **идентификатор трассировки**. Запросы необходимо отправлять через конечную точку
проекта с параметром `agent_reference`, иначе непрерывная оценка не сможет их увидеть.
Промпты и ответы **не** записываются, если не передать `--record-content`; используйте это только при разработке.
`--entra-auth` экспортирует данные с вашим удостоверением Entra, а не с ключом строки подключения (не проверено в работающей среде).

Телеметрия появится в Application Insights через несколько минут. Подождите, а затем выполните запрос. Сразу после
подключения Application Insights службе может потребоваться несколько минут, чтобы начать отправлять туда серверные интервалы трассировки:
при проверке в работающей среде первые три запуска, отправленные сразу после подключения, создали только клиентские интервалы трассировки, а
в более поздних запусках появились оба типа. Если серверных интервалов трассировки нет, подождите немного и отправьте ещё несколько вопросов.

## 3. Запрос телеметрии с помощью KQL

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

Приведённые выше цены — заполнители; используйте актуальные значения со страницы цен Foundry.
Интервалы трассировки агентов записываются в таблицу `dependencies` . Поля, используемые в запросах, были обнаружены при проверке в работающей среде:

| Поле в `customDimensions` | Значение |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Какой агент и версия создали интервал трассировки |
| `gen_ai.request.model`, `gen_ai.response.model` | Модель, вызванная для обработки запроса, и модель, которая ответила (в ответе к названию модели добавлена дата) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токены для каждого вызова модели, в `chat` интервалах трассировки |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Связывает трассировку с беседой или ответом |

Есть два момента, которые часто удивляют:

- **Каждый запуск отображается дважды..** Служба создаёт интервал трассировки `invoke_agent <name>:<version>` и, при включённой трассировке на стороне клиента,
  ваш процесс создаёт `invoke_agent <name>`. В интервале службы есть `gen_ai.agent.version`; в запросах о запусках, объёме и
  ошибках оставляют только его, чтобы каждый запуск учитывался один раз.
- **В названиях моделей есть суффикс с датой** (например, `gpt-5.1-2025-11-13`), поэтому группируйте по модели, а не по имени развёртывания.

В работающей среде наблюдались (3 вопроса:): `chat` p50 около 1,7 с, для службы — `invoke_agent` p50 около 2,5 с, а также
266 входных и 505 выходных токенов. Запрос ошибок не вернул строк, поскольку сбоев не было. Запросы о сбоях вызовов
инструментов (`execute_tool`) составляются аналогично, но их **не проверяли в работающей среде**: , поскольку у демонстрационного агента нет инструментов.

## 4. Оценка реального трафика с помощью непрерывной оценки (предварительная версия)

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

Правило запускается для `responseCompleted`, выбирает процент ответов (`--sampling-rate`) и ограничивает стоимость с помощью
`--max-hourly-runs` (значение службы по умолчанию — 100 запусков в час). Каждый ответ, попавший в выборку, становится одним запуском оценки
с результатом, выставленным оценщиками (по умолчанию: релевантность, соблюдение задачи, насилие). В реальном трафике используйте низкую долю выборки. Вариант
оценки `scheduled` оценивает недавние трассировки по расписанию; эта функция (`--interval-hours`, `--max-traces`) находится в предварительной версии
**и** не проверялась в работающей среде **.**.

Результат в работающей среде: три ответа дали три завершённых запуска. Запрос не по теме, который агент правильно
отклонил, получил оценку релевантности 1,0 и не прошёл этот порог. Это напоминание о том, что прежде чем
принимать меры, нужно изучить ошибки: отказ может быть правильным поведением.

**Какой API??** В курсе используется `openai_client.evals.create` и `project_client.evaluation_rules.create_or_update`
, поскольку именно это описано на текущей странице Learn о непрерывной оценке. SDK OpenAI выводит сообщение
`DeprecationWarning` о том, что API Evals устарел, а в Learn о нём не упоминается. Перед созданием решения
перепроверьте страницу; в этом уроке замена не предлагается.

## 5. Просмотр журналов в реальном времени с помощью `azd ai agent monitor`

Для **размещённого** агента из (уроков 4, 5 и 8) можно передавать журналы контейнеров в режиме реального времени:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Для агента на основе промптов из этого урока это не работает. Флаги проверены с помощью `azd ai agent monitor
--help` (azd agents 1.3.1) , но команда **не проверялась в работающей среде**.

## 6. Оповещения и панель мониторинга (что дальше)

Не проверено в работающей среде, за исключением того, что при создании Application Insights также создаётся правило оповещения *Failure Anomalies* .
Вкладка **Создание > Агенты > Мониторинг** в Foundry показывает периодические оценки, запланированное тестирование на уязвимости (в предварительной версии)
и оповещения об оценке (в предварительной версии). Следующий шаг — настроить правила оповещений Azure Monitor на основе собственных запросов KQL (например, если частота ошибок превышает
пороговое значение) ; создавайте их на основе запросов из раздела `kql_queries.py`.

## Что проверено

Проверено 10 декабря 2026 г. с помощью azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0 на работающем проекте:
создание ресурсов, подключение проекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` а также `errors` с последним фильтром по `gen_ai.agent.version`, проверены
сравнением с общим количеством обоих типов интервалов трассировки; `trace`, `latency` и `tokens` в более раннем запуске),
`create_evaluation_rule.py` (оценщики, continuous, list, results, pause, resume, delete) и очистка.
Запрос `errors` не вернул строк, поскольку сбоев не было, поэтому сценарий обработки сбоев не проверялся в работающей среде.
**Не проверено в работающей среде:** правило по расписанию, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
запросы о сбоях вызовов инструментов, правила оповещений и представления портала. Для автономных тестов из
`tests/test_production_monitoring.py` подключение к сети не требуется.

## Очистка

Удаляйте в следующем порядке. Сначала запланированные правила, чтобы прекратить начисление платы:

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

## Устранение неполадок

| Проблема | Решение |
|---|---|
| Запросы не возвращают строки | Подождите несколько минут после запуска; проверьте временной диапазон и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Медленная машина; задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Запуски оценки завершаются с ошибкой | Вызывайте агента через конечную точку Responses проекта с параметром `agent_reference`. |
| Доступ к правилу оценки запрещён | Назначьте управляемому удостоверению проекта роль **Foundry User** для ресурса Foundry. |
| Запрос запрещён | Добавьте роль **Log Analytics Reader** (и Privileged Monitoring Data Reader для защищённых таблиц). |
| HTTP 429 от API запросов | Вспомогательная программа выполняет экспоненциальную задержку и повторяет запрос; сократите временной диапазон. |
| Количество выглядит удвоенным | Вы учитываете клиентские и серверные интервалы трассировки; примените фильтр по `gen_ai.agent.version`. |

## Источники

- [Настройка трассировки агентов Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Трассировка на стороне клиента (предварительная версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Непрерывная и запланированная оценка (предварительная версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Панель мониторинга агентов](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Дальнейшие шаги

- Используйте эти сигналы, чтобы улучшить агента в [уроке 9](../../../lesson-9-agent-optimizer).
- Внедряйте выпуски на основе результатов оценки и выполняйте развёртывание безопасно в [уроке 13](../../../lesson-13-agent-cicd).
- Запланируйте периодические запуски или запуски по событиям в [уроке 10: процедуры](../lesson-10-routines/README.md) (предварительная версия).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->