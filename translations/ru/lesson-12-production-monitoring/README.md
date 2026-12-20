# Урок 12: Мониторинг агентов в рабочей среде (трассировка, KQL, непрерывная оценка)

> **Статус:** проверено 10 декабря 2026 г. Трассировка на стороне сервера общедоступна; трассировка на стороне клиента
> трассировка, непрерывная оценка и оповещения об оценке доступны в **(предварительной версии)**. Выполненные шаги
> для действующего проекта Microsoft Foundry перечислены в разделе **Что проверено**.

[Урок 3](../lesson-3-agent-evals/README.md) научил вас оценивать агента перед запуском и
познакомил с наблюдаемостью. В этом уроке речь идет о том, что происходит **после запуска**: вы узнаете, что испытывают реальные пользователи
насколько быстро и дорого это обходится, а также снижается ли качество — без ручного чтения журналов.

## Чему вы научитесь

- Подключать ресурс **Application Insights** на основе рабочей области к проекту Foundry, чтобы для каждого запуска агента создавались трассировки.
- Добавлять **трассировку на стороне клиента** (предварительная версия) чтобы ваш код и запуск агента использовали один идентификатор трассировки.
- Запрашивать телеметрию с помощью **KQL**: и получать сведения о недавних запусках, перцентилях задержки, частоте ошибок, использовании токенов и стоимости.
- Добавлять правило **непрерывной оценки** (предварительная версия) чтобы автоматически оценивалась выборка ответов в рабочей среде, а затем просматривать результаты.
- Знать, что делает `azd ai agent monitor` и (только для размещенных агентов) и как используются оповещения.

## Предварительные требования

- Пройдены уроки 1–3; есть проект Microsoft Foundry с `gpt-5.1` развертыванием; `az login` готово.
- Python 3.12+ и `pip install -r requirements.txt` в корне репозитория, а также
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- права на создание ресурса Application Insights и рабочей области Log Analytics, **роль «Читатель Log Analytics»**
  в этих ресурсах для выполнения запросов, а также роль **«Пользователь Foundry»** для управляемого удостоверения проекта (— она требуется правилам оценки).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и заполните заполнители.

## 1. Подключение Application Insights к проекту

Создайте рабочую область Log Analytics и ресурс Application Insights на ее основе, а затем подключите его:
на портале Foundry выберите **«Эксплуатация» > «Администрирование»** (или **«Создание» > «Агенты» > «Трассировки»**) и **«Подключить»** ресурс
Application Insights. После этого трассировки на стороне сервера для агентов с подсказками и размещенных агентов будут передаваться автоматически;
добавлять код не нужно.

На портале это делается одним щелчком. Чтобы выполнить настройку с помощью скрипта, создайте ресурсы с помощью `az`, а затем добавьте подключение проекта
с категорией `AppInsights` (подключение является дочерним элементом проекта в ARM):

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

Поместите строку подключения в `.env` как `APPLICATIONINSIGHTS_CONNECTION_STRING` а идентификатор ARM компонента укажите как
`APPINSIGHTS_RESOURCE_ID`. При создании ресурса App Insights также создается правило *Failure Anomalies* интеллектуального детектора
оповещений в группе ресурсов; не забудьте о нем при [очистке](#clean-up).

## 2. Создание агента и отправка трассировок

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (трассировка на стороне клиента, **предварительная версия**) настраивает экспортер Azure Monitor, задает три
вопроса через конечную точку Responses проекта и выводит **идентификатор трассировки**. Запросы должны проходить через
конечную точку проекта с параметром `agent_reference`, иначе непрерывная оценка не сможет их увидеть.
Подсказки и ответы **не** записываются, если не указать `--record-content`; используйте этот параметр только при разработке.
`--entra-auth` экспортирует данные с помощью удостоверения Entra вместо ключа строки подключения (не проверено в рабочей среде).

Телеметрия появится в Application Insights через несколько минут. Подождите и только потом выполняйте запрос. Сразу после
подключения Application Insights службе может потребоваться несколько минут, чтобы начать передавать туда серверные спаны:
при проверке в рабочей среде первые три запуска, отправленные сразу после подключения, создали только клиентские спаны, а
более поздние запуски создали спаны обоих типов. Если серверные спаны отсутствуют, подождите немного и отправьте еще несколько вопросов.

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

Указанные выше цены — заполнители; используйте актуальные значения со страницы цен Foundry.
Спаны агента попадают в таблицу `dependencies` . Поля, используемые в запросах и наблюдавшиеся при реальном запуске:

| Поле в `customDimensions` | Значение |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Какой агент и версия создали спан |
| `gen_ai.request.model`, `gen_ai.response.model` | Запрошенная и ответившая модели (в ответе есть суффикс с датой) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токены для каждого вызова модели, в `chat` спанах |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Связывает трассировку с беседой или ответом |

Два момента, которые часто удивляют:

- **Каждый запуск появляется дважды.** Служба создает спан `invoke_agent <name>:<version>` и, при включенной трассировке на стороне клиента,
  ваш процесс создает спан `invoke_agent <name>`. У серверного спана есть `gen_ai.agent.version`; запросы о запусках, объеме и
  ошибках учитывают только его, чтобы каждый запуск считался один раз.
- **К именам моделей добавляется суффикс с датой** (например, `gpt-5.1-2025-11-13`), поэтому группируйте по модели, а не по имени развертывания.

Наблюдалось при реальном запуске: (3 вопроса): `chat` p50 около 1,7 с, серверная `invoke_agent` p50 около 2,5 с, а также
266 входных и 505 выходных токенов. Запрос об ошибках не вернул строк, так как сбоев не было. Запросы об ошибках вызовов
инструментов (`execute_tool`) строятся аналогично, но **не проверены в рабочей среде**: у демонстрационного агента нет инструментов.

## 4. Оценка трафика в рабочей среде с помощью непрерывной оценки (предварительная версия)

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

Правило срабатывает для `responseCompleted`, берет выборку ответов (`--sampling-rate`) и ограничивает расходы с помощью
`--max-hourly-runs` (по умолчанию служба допускает 100 запусков в час). Каждый выбранный ответ становится одним запуском оценки
, который оценивается средствами оценки (по умолчанию: релевантность, следование заданию, насилие). Используйте низкую долю выборки для реального
трафика. Вариант `scheduled` оценивает (`--interval-hours`, `--max-traces`) недавние трассировки по расписанию; функция находится в
**предварительной версии** и **не проверена в рабочей среде**.

Результат в рабочей среде: три ответа создали три завершенных запуска. Запрос не по теме, который агент правильно
отклонил, получил оценку релевантности 1,0 и не прошел этот порог. Это напоминание: прежде чем
действовать на основании результатов, изучайте сбои — отказ может быть правильным поведением.

**Какой API?** В курсе используется `openai_client.evals.create` вместе с `project_client.evaluation_rules.create_or_update`
, поскольку именно этот вариант сейчас описан на странице Learn о непрерывной оценке. Пакет SDK OpenAI выводит сообщение
`DeprecationWarning` о том, что API Evals устарел, а в Learn он не упоминается. Перепроверьте страницу
прежде чем использовать это решение; в этом уроке мы не будем гадать о замене.

## 5. Просмотр журналов в реальном времени с помощью `azd ai agent monitor`

Для **размещенного** агента (из уроков 4, 5 и 8) можно передавать журналы контейнера в режиме реального времени:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Для агента с подсказками из этого урока это не работает. Флаги проверялись для `azd ai agent monitor
--help` (azd agents 1.3.1) , но команда **не проверена в рабочей среде**.

## 6. Оповещения и панель мониторинга (что дальше)

Не проверено в рабочей среде; исключение — создание Application Insights, которое также создает правило оповещений *Failure Anomalies* .
Вкладка Foundry **«Создание» > «Агенты» > «Мониторинг»** показывает повторяющиеся оценки, запланированное тестирование на проникновение (предварительная версия)
и оповещения об оценке (предварительная версия). Правила оповещений Azure Monitor на основе собственных запросов KQL (например, частота ошибок выше
порогового значения) — следующий шаг; создайте их на основе запросов в разделе `kql_queries.py`.

## Что проверено

Проверено 10 декабря 2026 г. с azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0 на действующем проекте:
создание ресурсов, подключение проекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` и `errors` с итоговым фильтром по `gen_ai.agent.version`, сверенным
с необработанным подсчетом спанов обоих типов; `trace`, `latency` и `tokens` в более раннем запуске),
`create_evaluation_rule.py` (оценщики, continuous, list, results, pause, resume, delete) и очистка.
Запрос `errors` не вернул строк, поскольку сбоев не было, поэтому обработка ошибок не проверялась в рабочей среде.
**Не проверено в рабочей среде:** правило по расписанию, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
запросы об ошибках вызовов инструментов, правила оповещений и представления портала. Для автономных тестов в
`tests/test_production_monitoring.py` подключение к сети не требуется.

## Очистка

Удаляйте в следующем порядке. Сначала правила по расписанию, чтобы прекратить начисление платы:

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
| Запросы не возвращают строк | Подождите несколько минут после запуска; проверьте временной интервал и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | На медленном компьютере задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Запуски оценки завершаются с ошибкой | Вызывайте агента через конечную точку Responses проекта с параметром `agent_reference`. |
| В доступе к правилу оценки отказано | Назначьте управляемому удостоверению проекта роль **«Пользователь Foundry»** для ресурса Foundry. |
| Запрос запрещен | Назначьте роль **«Читатель Log Analytics»** (и «Читатель данных мониторинга с привилегированным доступом» для защищенных таблиц). |
| HTTP 429 от API запросов | Вспомогательная функция выполняет экспоненциальную задержку и повторяет запрос; сократите временной интервал. |
| Подсчеты выглядят удвоенными | Вы учитываете клиентские и серверные спаны; отфильтруйте по `gen_ai.agent.version`. |

## Источники

- [Настройка трассировки для агентов Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Трассировка на стороне клиента (предварительная версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Непрерывная и запланированная оценка (предварительная версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Панель мониторинга агентов](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Дальнейшие шаги

- Используйте эти данные, чтобы улучшить агента в [уроке 9](../../../lesson-9-agent-optimizer).
- Блокируйте выпуск по результатам оценок и выполняйте безопасную доставку в [уроке 13](../../../lesson-13-agent-cicd).
- Планируйте периодические запуски или запуски по событию с помощью [урок 10: процедуры](../lesson-10-routines/README.md) (предварительная версия).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->