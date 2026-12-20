# Урок 12: Наблюдение на агенти в продукционна среда (проследяване, KQL, непрекъъсната оценка)

> **Състояние:** проверено на 10 декември 2026 г. Проследяването от страна на сървъра е общодостъпно; от страна на клиента
> проследяването, непрекъснатата оценка и Evaluation Alerts са **(предварителна версия)**. Стъпките, изпълнени
> в реален проект на Microsoft Foundry, са изброени в **Какво е потвърдено**.

[Урок 3](../lesson-3-agent-evals/README.md) ви научи да оценявате агент преди пускането му и
представи наблюдаемостта. Този урок е за периода **след пускането**: разбирате какво изпитват реалните потребители
колко бързо и скъпо е това и дали качеството се влошава, без да четете регистрационни файлове на ръка.

## Какво ще научите

- Свържете ресурс на **Application Insights** на базата на работна област с проект на Foundry, така че всяко изпълнение на агент да генерира трасета.
- Добавете **проследяване от страна на клиента** (предварителна версия) така че собственият ви код и изпълнението на агента да споделят един и същ идентификатор на трасето.
- Заявявайте телеметричните данни с **KQL**: за скорошни изпълнения, персентили на латентността, процент на грешки, използване на токени и разходи.
- Прикачете **правило за непрекъсната оценка** (предварителна версия) така че извадка от реалните отговори да се оценява автоматично, след което преглеждайте оценките.
- Научете какво `azd ai agent monitor` прави (само за хоствани агенти) и какво е мястото на предупрежденията.

## Предварителни изисквания

- Уроци 1–3 са завършени; проект на Microsoft Foundry с `gpt-5.1` разполагане; `az login` е завършено.
- Python 3.12+ и `pip install -r requirements.txt` в основната директория на хранилището, както и
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Права за създаване на ресурс на Application Insights и работна област на Log Analytics, **Log Analytics Reader**
  за изпълнение на заявки върху тях и **Foundry User** за управляваната самоличност на проекта (необходимо за правилата за оценка).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и попълнете заместителите.

## 1. Свързване на Application Insights с проекта

Създайте работна област на Log Analytics и ресурс на Application Insights на базата на работна област, след което ги свържете:
в портала на Foundry изберете **Операции > Администриране** (или **Създаване > Агенти > Проследявания**) и **Свързване** на ресурс на
Application Insights. След това трасетата от страна на сървъра за подкани и хоствани агенти се прехвърлят автоматично;
не е необходимо да добавяте код.

Порталът прави това с едно щракване. За да го изпълните със скрипт, създайте ресурсите с `az`, след което добавете към проекта връзка
от категория `AppInsights` (връзката е дъщерен ресурс на проекта в ARM):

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

Поставете низа за свързване в `.env` като `APPLICATIONINSIGHTS_CONNECTION_STRING` и ARM идентификатора на компонента като
`APPINSIGHTS_RESOURCE_ID`. Създаването на ресурса на App Insights също създава правило за предупреждение *Failure Anomalies* за интелигентно откриване
в групата ви ресурси; не забравяйте за него при [Почистване](#clean-up).

## 2. Създаване на агент и генериране на трасета

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (проследяването от страна на клиента, **предварителна версия**) конфигурира експортера на Azure Monitor, задава три
въпроса чрез крайната точка Responses на проекта и отпечатва **идентификатор на трасето**. Заявките трябва да минават през крайната точка на
проекта с `agent_reference`, в противен случай непрекъснатата оценка няма да може да ги види.
Подканите и отговорите **не** се записват, освен ако не подадете `--record-content`; използвайте това само по време на разработка.
`--entra-auth` извършва експортиране с вашата идентичност в Entra вместо с ключа в низа за свързване (не е проверено в реална среда).

Телеметричните данни се появяват в Application Insights след няколко минути. Изчакайте веднъж, след което изпълнете заявка. Веднага след като
свържете Application Insights, на услугата може да са ѝ необходими няколко минути, за да започне да маршрутизира към него интервалите от страна на сървъра:
при проверката в реална среда първите три изпълнения, изпратени непосредствено след свързването, генерираха само интервали от страна на клиента, а
по-късните изпълнения генерираха и двата вида. Ако липсват интервалите от страна на сървъра, изпратете още въпроси след кратко изчакване.

## 3. Заявяване на телеметричните данни с KQL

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

Посочените по-горе цени са заместители; използвайте актуалните стойности от страницата с цените на Foundry.
Интервалите на агента се записват в таблицата `dependencies` . Полетата, използвани в заявките, са наблюдавани при реално изпълнение:

| Поле в `customDimensions` | Значение |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Кой агент и коя версия са генерирали интервала |
| `gen_ai.request.model`, `gen_ai.response.model` | Поискан от модела и модел, който е отговорил (отговорът включва дата като суфикс) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени за всяко извикване на модел в `chat` интервалите |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Свързване на трасето с разговор или отговор |

Две неща изненадват хората:

- **Всяко изпълнение се появява два пъти..** Услугата генерира `invoke_agent <name>:<version>` а при проследяване от страна на клиента
  вашият процес генерира `invoke_agent <name>`. Интервалът на услугата има `gen_ai.agent.version`; заявките за изпълнения, обем и
  грешки запазват само този интервал, така че всяко изпълнение се брои веднъж.
- **Имената на моделите включват суфикс с дата** (например `gpt-5.1-2025-11-13`), затова групирайте по модел, а не по име на разполагане.

Наблюдавано при реалното изпълнение (3 въпроса): `chat` p50 около 1,7 s, за услугата `invoke_agent` p50 около 2,5 s и
266 входни и 505 изходни токена. Заявката за грешки не върна редове, защото нищо не се провали. Заявките за неуспешни извиквания на инструменти
за неуспешни извиквания на инструменти (`execute_tool`) се записват по същия начин, но **не са проверени в реална среда**: демоагентът няма инструменти.

## 4. Оценяване на реалния трафик с непрекъсната оценка (предварителна версия)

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

Правилото се задейства при `responseCompleted`, взема извадка от определен процент от отговорите (`--sampling-rate`) и ограничава разходите с
`--max-hourly-runs` (по подразбиране услугата разрешава 100 изпълнения на час). Всеки отговор, включен в извадката, се превръща в едно оценъчно
изпълнение, оценено от оценителите (по подразбиране: уместност, придържане към задачата, насилие). Използвайте нисък процент на извадката в реалния
трафик. Един `scheduled` вариант (`--interval-hours`, `--max-traces`) оценява скорошните трасета по график; той е
**предварителна версия** и **не е проверен в реална среда**.

Резултат в реална среда: три отговора доведоха до три завършени изпълнения. Заявката извън темата, която агентът правилно
отказа, получи оценка 1,0 за уместност и не премина този праг. Това напомня, че трябва да прегледате неуспешните оценки, преди да
действате според тях: отказът може да е правилното поведение.

**Кой API?** Курсът използва `openai_client.evals.create` плюс `project_client.evaluation_rules.create_or_update`
защото това е документираното към момента в страницата на Learn за непрекъсната оценка. OpenAI SDK отпечатва
`DeprecationWarning` съобщение, че Evals API е отхвърлен, а Learn не го споменава. Проверете отново страницата
преди да надграждате върху това; този урок не предполага каква е замяната.

## 5. Наблюдение на регистрационните файлове в реално време с `azd ai agent monitor`

За **хостван** агент (уроци 4, 5 и 8) можете да предавате поточно регистрационните файлове на контейнера:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Това не работи за агента с подканата в този урок. Флаговете бяха проверени спрямо `azd ai agent monitor
--help` (azd agents 1.3.1) но командата **не е проверена в реална среда**.

## 6. Предупреждения и табло (какво следва)

Не е проверено в реална среда, с изключение на факта, че създаването на Application Insights също създава правило за предупреждение *Failure Anomalies* .
Разделът **Създаване > Агенти > Наблюдение** в Foundry показва периодични оценки, планирано тестване на устойчивостта (предварителна версия)
и Evaluation Alerts (предварителна версия). Правилата за предупреждения на Azure Monitor, базирани на собствен KQL (например процент на грешки над
праг) са следващата стъпка; създайте ги от заявките в `kql_queries.py`.

## Какво е потвърдено

Потвърдено на 10 декември 2026 г. с azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0, спрямо реален проект:
създаване на ресурсите, връзката към проекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` и `errors` с крайния филтър върху `gen_ai.agent.version`, проверен
спрямо суровия брой и на двата вида интервали; `trace`, `latency` и `tokens` при по-ранно изпълнение),
`create_evaluation_rule.py` (оценители, continuous, list, results, pause, resume, delete) и почистването.
Заявката `errors` не върна редове, защото нищо не се провали, така че пътят за грешки не беше проверен в реална среда.
**Не е проверено в реална среда:** планираното правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
заявките за неуспешни извиквания на инструменти, правилата за предупреждения и изгледите в портала. Офлайн тестовете в
`tests/test_production_monitoring.py` не изискват мрежова връзка.

## Почистване

Изтрийте в този ред. Първо планираните правила, за да спрете таксуването им:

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

| Симптом | Корекция |
|---|---|
| Заявките не връщат редове | Изчакайте няколко минути след изпълнението; проверете времевия прозорец и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Бавна машина; задайте `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Изпълненията за оценка завършват с грешка | Извикайте агента през крайната точка Responses на проекта с `agent_reference`. |
| Достъпът до правилото за оценка е отказан | Дайте на управляваната самоличност на проекта ролята **Foundry User** за ресурса на Foundry. |
| Заявката е забранена | Добавете **Log Analytics Reader** (и Privileged Monitoring Data Reader за защитени таблици). |
| HTTP 429 от API за заявки | Помощната програма прави пауза и опитва отново; намалете времевия прозорец. |
| Броят изглежда удвоен | Броите интервалите от страна на клиента и сървъра; приложете филтър върху `gen_ai.agent.version`. |

## Източници

- [Настройване на проследяване за агенти на Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Проследяване от страна на клиента (предварителна версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Непрекъсната и планирана оценка (предварителна версия)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Табло за наблюдение на агенти](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Следващи стъпки

- Използвайте тези сигнали, за да подобрите агента в [Урок 9](../../../lesson-9-agent-optimizer).
- Задавайте критерии за пускане въз основа на оценки и внедрявайте безопасно в [Урок 13](../../../lesson-13-agent-cicd).
- Планирайте периодични или задействани от събития изпълнения с [Урок 10: процедури](../lesson-10-routines/README.md) (предварителна версия).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->