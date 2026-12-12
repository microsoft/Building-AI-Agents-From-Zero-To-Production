# Урок 12: Наблюдение на агенти в продукционна среда (проследяване, KQL, непрекъсната оценка)

> **Статус:** проверено на 10 декември 2026 г. Проследяването от страна на сървъра е общодостъпно; проследяването от страна на клиента
> проследяването, непрекъснатата оценка и Evaluation Alerts са във **(предварителна версия)**. Стъпките, изпълнени
> в реален проект на Microsoft Foundry, са посочени в **Какво е валидирано**.

[Урок 3](../lesson-3-agent-evals/README.md) ви научи да оценявате агент преди пускането му и
представи наблюдаемостта. Този урок е за **след пускането**: разбирате какво преживяват реалните потребители
колко бързо и скъпо е това и дали качеството се влошава, без да четете регистрационни файлове на ръка.

## Какво ще научите

- Свържете базиран на работна област ресурс **Application Insights** с проект на Foundry, така че всяко изпълнение на агент да генерира проследявания.
- Добавете **проследяване от страна на клиента** (предварителна версия) за да споделят вашият собствен код и изпълнението на агента един и същ идентификатор на проследяването.
- Изпращайте телеметричните данни за заявки с **KQL**: за скорошни изпълнения, персентили на латентността, честота на грешките, използване на токени и разходи.
- Прикачете правило за **непрекъсната оценка** (предварителна версия) така че извадка от реалните отговори да се оценява автоматично, след което преглеждайте оценките.
- Знайте какво `azd ai agent monitor` прави (само за хоствани агенти) и къде се вписват сигналите.

## Предварителни изисквания

- Уроци 1–3 са завършени; проект на Microsoft Foundry с `gpt-5.1` разполагане; `az login` завършено.
- Python 3.12+ и `pip install -r requirements.txt` в основната директория на хранилището, както и
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Права за създаване на ресурс Application Insights и работна област Log Analytics, **Log Analytics Reader**
  в тях за изпълнение на заявки и **Foundry User** за управляваната самоличност на проекта (необходима за правилата за оценка).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и попълнете заместителите.

## 1. Свържете Application Insights с проекта

Създайте работна област Log Analytics и базиран на работна област ресурс Application Insights, след което ги свържете:
в портала на Foundry изберете **Операция > Администриране** (или **Създаване > Агенти > Проследявания**) и **Свързване** на ресурс
Application Insights. След това проследяванията от страна на сървъра за агенти с подкани и хоствани агенти се изпращат автоматично;
не е необходимо да добавяте код.

В портала това става с едно щракване. За да го изпълните със скрипт, създайте ресурсите с `az`, след което добавете към проекта
връзка от категория `AppInsights` (връзката е дъщерен ресурс на проекта в ARM):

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

Поставете низа за връзка в `.env` като `APPLICATIONINSIGHTS_CONNECTION_STRING` а ARM идентификатора на компонента — като
`APPINSIGHTS_RESOURCE_ID`. При създаването на ресурса App Insights се създава и правило за предупреждение на интелигентния детектор *Failure Anomalies* в групата ви ресурси; не забравяйте да го включите в
Почистване [Почистване](#clean-up).

## 2. Създайте агента и генерирайте проследявания

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (проследяването от страна на клиента, **предварителна версия**) конфигурира експортера Azure Monitor, задава три
въпроса чрез крайната точка Responses на проекта и отпечатва идентификатор на **проследяването**. Заявките трябва да минават през крайната точка на
проекта с параметър `agent_reference`, в противен случай непрекъснатата оценка няма да ги вижда.
Подканите и отговорите **не се** записват, освен ако не подадете `--record-content`; използвайте това само при разработка.
`--entra-auth` извършва експортиране с вашата самоличност в Entra, вместо с ключа от низа за връзка (не е потвърдено в реална среда).

Необходими са няколко минути, за да се появят телеметричните данни в Application Insights. Изчакайте веднъж, след което изпълнете заявка. Непосредствено след като
свържете Application Insights, услугата може да започне да насочва интервалите от страна на сървъра към него едва след няколко минути:
при проверката в реална среда първите три изпълнения, изпратени веднага след свързването, генерираха само интервали от страна на клиента, а
по-късно изпратените изпълнения генерираха и двата вида. Ако интервалите от страна на сървъра липсват, изпратете още въпроси след кратко изчакване.

## 3. Изпращайте телеметричните данни за заявки с KQL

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

Посочените по-горе цени са примерни; използвайте актуалните стойности от страницата с цените на Foundry.
Интервалите на агентите се записват в таблицата `dependencies` . Полетата, използвани в заявките, са всички наблюдавани при реално изпълнение:

| Поле в `customDimensions` | Значение |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Кой агент и коя версия са генерирали интервала |
| `gen_ai.request.model`, `gen_ai.response.model` | Моделът, към който е отправена заявка, и моделът, който е отговорил (отговорът съдържа дата като суфикс) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени за всяко извикване на модел, в `chat` интервали |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Свързване на проследяването с разговор или отговор |

Две неща изненадват хората:

- **Всяко изпълнение се появява два пъти.** Услугата генерира `invoke_agent <name>:<version>` а при проследяване от страна на клиента
  вашият процес генерира `invoke_agent <name>`. Интервалът на услугата има `gen_ai.agent.version`; заявките за изпълнения, обем и
  грешки запазват само него, така че всяко изпълнение се брои веднъж.
- **Имената на моделите имат суфикс с дата** (например `gpt-5.1-2025-11-13`), затова групирайте по модел, а не по име на разполагане.

Наблюдавано при реално изпълнение (3 въпроса): `chat` p50 около 1,7 s, услугата `invoke_agent` p50 около 2,5 s и
266 входящи плюс 505 изходящи токена. Заявката за грешки не върна редове, защото не е имало неуспешни изпълнения. Заявките за неуспешни извиквания на инструменти
за грешки (`execute_tool`) се изписват по същия начин, но не бяха **проверени в реална среда**: демонстрационният агент няма инструменти.

## 4. Оценявайте реалния трафик с непрекъсната оценка (предварителна версия)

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

Правилото се задейства за `responseCompleted`, взема извадка от процент от отговорите (`--sampling-rate`) и ограничава разходите с
`--max-hourly-runs` (стойността по подразбиране за услугата е 100 изпълнения на час). Всеки отговор, включен в извадката, се превръща в едно изпълнение на оценка
с оценка от оценителите (по подразбиране: уместност, съответствие със задачата, насилие). Използвайте ниска честота на извадка в реалния
трафик. Един `scheduled` вариант (`--interval-hours`, `--max-traces`) оценява скорошните проследявания по график; той е
**в предварителна версия** и не беше **проверен в реална среда**.

Резултат в реална среда: три отговора генерираха три завършени изпълнения. Заявката извън темата, която агентът правилно
отказа, получи оценка 1,0 за уместност и не достигна този праг. Това напомня да преглеждате неуспешните резултати, преди да
предприемете действия по тях: отказът може да е правилното поведение.

**Кой API?** Курсът използва `openai_client.evals.create` заедно с `project_client.evaluation_rules.create_or_update`
защото това е документираното към момента в страницата на Learn за непрекъсната оценка. OpenAI SDK отпечатва съобщение
`DeprecationWarning` че Evals API е отхвърлен, а Learn не го споменава. Проверете страницата отново
преди да надграждате върху това; в този урок не се гадае за заместител.

## 5. Наблюдавайте регистрационните файлове на живо с `azd ai agent monitor`

За **хостван** агент (уроци 4, 5 и 8) можете да предавате поточно регистрационните файлове на контейнера:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Това не работи за агента с подкани в този урок. Флаговете бяха проверени спрямо `azd ai agent monitor
--help` (azd agents 1.3.1) но командата не беше **проверена в реална среда**.

## 6. Сигнали и табло (какво следва)

Не е проверено в реална среда, с изключение на това, че при създаването на Application Insights се създава и правило за предупреждение *Failure Anomalies* .
Разделът на Foundry **Създаване > Агенти > Наблюдение** показва периодичните оценки, планираното тестване за уязвимости (предварителна версия)
и Evaluation Alerts (предварителна версия). Правилата за предупреждения на Azure Monitor, базирани на ваши KQL заявки (например честота на грешките над
прагова стойност) са следващата стъпка; създайте ги въз основа на заявките в `kql_queries.py`.

## Какво е валидирано

Валидирано на 10 декември 2026 г. с azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0 спрямо реален проект:
създаването на ресурсите, връзката към проекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` и `errors` с последния филтър по `gen_ai.agent.version`, проверено
спрямо суровия брой на двата вида интервали; `trace`, `latency` и `tokens` при по-ранно изпълнение),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) и почистване.
Заявката за `errors` не върна редове, защото не е имало неуспешни изпълнения, така че пътят за грешка не беше тестван в реална среда.
**Непроверено в реална среда:** планираното правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
заявките за неуспешни извиквания на инструменти, правилата за предупреждения и изгледите в портала. Офлайн тестовете в
`tests/test_production_monitoring.py` не изискват мрежова връзка.

## Почистване

Изтривайте в този ред. Първо планираните правила, за да спрат да генерират разходи:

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

## Отстраняване на неизправности

| Симптом | Решение |
|---|---|
| Заявките не връщат редове | Изчакайте няколко минути след изпълнението; проверете времевия диапазон и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Бавна машина; задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Изпълненията на оценката завършват неуспешно | Извикайте агента през крайната точка Responses на проекта с параметър `agent_reference`. |
| Достъпът до правилото за оценка е отказан | Задайте на управляваната самоличност на проекта ролята **Foundry User** за ресурса на Foundry. |
| Заявката е забранена | Добавете **Log Analytics Reader** (и Privileged Monitoring Data Reader за защитени таблици). |
| HTTP 429 от API за заявки | Помощната функция изчаква и опитва отново; намалете времевия диапазон. |
| Броят изглежда удвоен | Броите интервалите на клиента и услугата; приложете филтър по `gen_ai.agent.version`. |

## Източници

- [Настройване на проследяване за агенти на Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Проследяване от страна на клиента (предварителна версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Непрекъсната и планирана оценка (предварителна версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Табло за наблюдение на агенти](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Следващи стъпки

- Използвайте тези сигнали, за да подобрите агента в [Урок 9](../../../lesson-9-agent-optimizer).
- Блокирайте изданията въз основа на оценките и внедрявайте безопасно в [Урок 13](../../../lesson-13-agent-cicd).
- Планирайте периодични или задействани от събития изпълнения с [Урок 10: процедури](../lesson-10-routines/README.md) (предварителна версия).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->