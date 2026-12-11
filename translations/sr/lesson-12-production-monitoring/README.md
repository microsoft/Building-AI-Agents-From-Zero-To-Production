# Лекција 12: Надгледање агената у продукцији (праћење, KQL, континуирана евалуација)

> **Статус:** проверено 10. децембра 2026. Праћење на страни сервера је опште доступно; праћење на страни клијента
> праћење и континуирана евалуација, као и упозорења за евалуацију, доступни су у **(прегледној верзији)**. Кораци који су извршени
> у активном пројекту Microsoft Foundry наведени су у одељку **Шта је проверено**.

[У лекцији 3](../lesson-3-agent-evals/README.md) научили сте како да процените агента пре покретања и
упознали се са уочљивошћу. Ова лекција говори о томе шта се дешава **након покретања**: сазнајете шта стварни корисници
доживљавају, колико је то брзо и скупо и да ли квалитет опада, а да не морате ручно да читате евиденције.

## Шта ћете научити

- Повежите ресурс **Application Insights** заснован на радном простору са пројектом Foundry да би свако покретање агента генерисало трагове.
- Додајте **праћење на страни клијента** (у прегледној верзији) тако да ваш код и покретање агента деле исти ID трага.
- Постављајте упите телеметрији помоћу језика **KQL**: да бисте добили недавна покретања, перцентиле кашњења, стопу грешака, коришћење токена и трошкове.
- Прикључите правило **континуиране евалуације** (у прегледној верзији) да би се узорак активних одговора аутоматски оцењивао, а затим прегледајте оцене.
- Сазнајте шта `azd ai agent monitor` ради (само за хостоване агенте) и где се уклапају упозорења.

## Предуслови

- Завршене лекције 1–3; пројекат Microsoft Foundry са `gpt-5.1` применом; `az login` завршено.
- Python 3.12+ и `pip install -r requirements.txt` у корену спремишта, као и
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- дозволе за креирање ресурса Application Insights и радног простора Log Analytics, **читач за Log Analytics**
  за покретање упита и **корисник Foundry** за управљани идентитет пројекта (који је потребан правилима евалуације).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и попуните резервисана места.

## 1. Повежите Application Insights са пројектом

Направите радни простор Log Analytics и ресурс Application Insights заснован на радном простору, па их повежите:
на порталу Foundry изаберите **Операције > Администратор** (или **Израда > Агенти > Трагови**) и **Повежи** ресурс
Application Insights. Трагови на страни сервера за промптне и хостоване агенте затим се аутоматски шаљу;
не морате да додајете код.

На порталу се то обавља једним кликом. Да бисте то урадили помоћу скрипте, направите ресурсе са `az`, а затим додајте везу пројекта
категорије `AppInsights` (веза је подређена ставка пројекта у ARM-у):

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

Ставите ниску везе у `.env` као `APPLICATIONINSIGHTS_CONNECTION_STRING` а ARM ID компоненте као
`APPINSIGHTS_RESOURCE_ID`. Креирањем ресурса App Insights прави се и правило *Аномалије отказа* паметног детектора
упозорења у вашој групи ресурса; не заборавите да га наведете у одељку [Чишћење](#clean-up).

## 2. Направите агента и емитујте трагове

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (праћење на страни клијента, **у прегледној верзији**) конфигурише извозник Azure Monitor, поставља три
питања преко крајње тачке Responses пројекта и исписује **ID трага**. Захтеви морају да пролазе кроз
крајњу тачку пројекта са `agent_reference`, иначе континуирана евалуација не може да их види.
Промптови и одговори се **не** бележе ако не проследите `--record-content`; користите то само у развојном окружењу.
`--entra-auth` извози помоћу вашег идентитета Entra уместо кључа ниске везе (није проверено у активном окружењу).

Потребно је неколико минута да се телеметрија прикаже у Application Insights. Сачекајте једном, па покрените упит. Одмах након што
повежете Application Insights, сервису може бити потребно неколико минута да почне да усмерава распоне на страни сервера ка њему:
у провери у активном окружењу, прва три покретања одмах након повезивања произвела су само распоне на страни клијента, а
каснија покретања произвела су оба типа. Ако распони на страни сервера недостају, пошаљите још питања након кратког чекања.

## 3. Постављајте упите телеметрији помоћу језика KQL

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

Цене изнад су само примери; користите актуелне вредности са странице са ценама за Foundry.
Распони агента смештају се у табелу `dependencies` . Поља која упити користе, а која су сва уочена у активном покретању:

| Поље у `customDimensions` | Значење |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Који агент и верзија су произвели распон |
| `gen_ai.request.model`, `gen_ai.response.model` | Који је модел затражен и који је модел одговорио (одговор садржи суфикс датума) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени за сваки позив модела, у `chat` распонима |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Повежите траг са разговором или одговором |

Постоје две ствари које могу да изненаде:

- **Свако покретање се појављује двапут.** Сервис емитује `invoke_agent <name>:<version>` и, када је укључено праћење на страни клијента,
  ваш процес емитује `invoke_agent <name>`. Распон сервиса има `gen_ai.agent.version`; упити за покретања, обим и
  грешке задржавају само тај распон, тако да се свако покретање броји једном.
- **Имена модела имају суфикс датума** (на пример `gpt-5.1-2025-11-13`), зато групишите по моделу, а не по имену примене.

Уочено у активном покретању (3 питања): `chat` p50 око 1,7 s, сервис `invoke_agent` p50 око 2,5 s и
266 улазних и 505 излазних токена. Упит за грешке није вратио редове јер није било неуспелих покретања. Упити за неуспехе позива алата
за неуспехе (`execute_tool`) пишу се на исти начин, али **нису проверени у активном окружењу**: демо агент нема алате.

## 4. Оцењујте активни саобраћај помоћу континуиране евалуације (у прегледној верзији)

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

Правило се активира за `responseCompleted`, узоркује проценат одговора (`--sampling-rate`) и ограничава трошкове помоћу
`--max-hourly-runs` (подразумевана вредност сервиса је 100 покретања на сат). Сваки одговор из узорка постаје једно евалуационо
покретање које оцењују евалуатори (подразумевано: релевантност, придржавање задатка, насиље). У стварном саобраћају користите ниску стопу
узорковања. Варијанта `scheduled` оцењује недавне трагове у заказаним интервалима; она је у (`--interval-hours`, `--max-traces`) прегледној верзији
**и** није проверена **у активном окружењу.**.

Резултат из активног окружења: три одговора су произвела три довршена покретања. Захтев који није био у теми, а који је агент исправно
одбио, добио је оцену 1,0 за релевантност и није испунио тај праг. То је подсетник да прегледате неуспехе пре него што
поступите на основу њих: одбијање може бити исправно понашање.

**Који API?** Курс користи `openai_client.evals.create` плус `project_client.evaluation_rules.create_or_update`
зато што је то оно што Learn страница о континуираној евалуацији тренутно документује. OpenAI SDK исписује
`DeprecationWarning` упозорење да је Evals API застарео, а Learn га не помиње. Поново проверите страницу
пре него што почнете да га користите; ова лекција не нагађа шта би га заменило.

## 5. Надгледајте активне евиденције помоћу `azd ai agent monitor`

За **хостованог** агента (из лекција 4, 5 и 8) можете да преносите евиденције контејнера:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ово не функционише за промптног агента у овој лекцији. Заставице су проверене за `azd ai agent monitor
--help` (azd agents 1.3.1) али команда није **проверена у активном окружењу**.

## 6. Упозорења и контролна табла (шта следи)

Није проверено у активном окружењу, осим тога што се креирањем Application Insights прави и правило *Аномалије отказа* .
Картица **Израда > Агенти > Надгледање** у Foundry-у приказује периодичне евалуације, заказано тестирање отпорности (у прегледној верзији)
и упозорења за евалуацију (у прегледној верзији). Правила упозорења Azure Monitor-а заснована на вашим KQL упитима (на пример, стопа грешака већа од
прага) представљају следећи корак; направите их на основу упита из одељка `kql_queries.py`.

## Шта је проверено

Проверено 10. децембра 2026. уз azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0, у активном пројекту:
креирање ресурса, веза пројекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` и `errors` са завршним филтером на `gen_ai.agent.version`, проверено
у односу на сирови број оба типа распона; `trace`, `latency` и `tokens` у ранијем покретању),
`create_evaluation_rule.py` (евалуатори, континуирано, листа, резултати, пауза, наставак, брисање) и чишћење.
Упит `errors` није вратио редове јер ништа није отказало, па путања за неуспех није испробана у активном окружењу.
**Није проверено у активном окружењу:** заказано правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
упити за неуспехе позива алата, правила упозорења и прикази на порталу. За офлајн тестове у
`tests/test_production_monitoring.py` није потребна мрежна веза.

## Чишћење

Избришите овим редоследом. Прво заказана правила да би престало обрачунавање трошкова:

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

## Решавање проблема

| Симптом | Решење |
|---|---|
| Упити не враћају редове | Сачекајте неколико минута након покретања; проверите временски опсег и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Споро рачунарско окружење; поставите `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Евалуациона покретања завршавају се неуспешно | Позовите агента преко крајње тачке Responses пројекта са `agent_reference`. |
| Приступ правилу евалуације је одбијен | Доделите управљаном идентитету пројекта улогу **Корисник Foundry** на ресурсу Foundry. |
| Приступ упиту је забрањен | Додајте улогу **Читач за Log Analytics** (и читач за податке надгледања са привилегованим приступом за заштићене табеле). |
| HTTP 429 из API-ја за упите | Помоћна функција чека и поново покушава; смањите временски опсег. |
| Бројеви су удвостручени | Бројите распоне клијента и сервиса; филтрирајте према `gen_ai.agent.version`. |

## Извори

- [Подешавање праћења за агенте Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Праћење на страни клијента (прегледна верзија)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Континуирана и заказана евалуација (прегледна верзија)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Контролна табла за надгледање агената](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Следећи кораци

- Користите ове показатеље да бисте побољшали агента у [лекцији 9](../../../lesson-9-agent-optimizer).
- Условите издања резултатима евалуације и безбедно их објављујте у [лекцији 13](../../../lesson-13-agent-cicd).
- Закажите периодична покретања или покретања покренута догађајима у [лекцији 10: рутине](../lesson-10-routines/README.md) (прегледна верзија).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->