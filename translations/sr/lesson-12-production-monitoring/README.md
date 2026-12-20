# Лекција 12: Надгледање агената у продукцији (трејсовање, KQL, континуирано оцењивање)

> **Статус:** проверено 10. децембра 2026. Серверско трејсовање је опште доступно; клијентско
> трејсовање, континуирано оцењивање и упозорења за оцењивање су **(у прегледној верзији)**. Кораци који су извршени
> у активном Microsoft Foundry пројекту наведени су у одељку **Шта је потврђено**.

[Лекција 3](../lesson-3-agent-evals/README.md) научили сте како да оцените агента пре покретања и
увели смо уочљивост. Ова лекција се бави оним што се дешава **након покретања**: сазнаћете шта стварни корисници
доживљавају, колико брзо и колико је скупо и да ли опада квалитет, а да не морате ручно да читате евиденције.

## Шта ћете научити

- Повежите ресурс **Application Insights** заснован на радном простору са пројектом Foundry како би свако покретање агента генерисало трагове.
- Додајте **клијентско трејсовање** (у прегледној верзији) да би ваш код и покретање агента делили исти ИД трага.
- Упитајте телеметријске податке помоћу **KQL-а**: за недавна покретања, перцентиле кашњења, стопу грешака, употребу токена и трошкове.
- Повежите правило **континуираног оцењивања** (у прегледној верзији) да би се узорак активних одговора аутоматски оценио, а затим прегледајте резултате.
- Сазнајте шта `azd ai agent monitor` ради (само за хостоване агенте) и где се уклапају упозорења.

## Предуслови

- Завршене лекције 1–3; Microsoft Foundry пројекат са `gpt-5.1` применом; `az login` завршено.
- Python 3.12+ и `pip install -r requirements.txt` у основном директоријуму репозиторијума, као и
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- права за креирање ресурса Application Insights и радног простора Log Analytics, **читалац за Log Analytics**
  на њима за покретање упита и **корисник услуге Foundry** за управљани идентитет пројекта (који је потребан правилима оцењивања).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` и попуните чуваре места.

## 1. Повежите Application Insights са пројектом

Креирајте радни простор Log Analytics и ресурс Application Insights заснован на радном простору, а затим их повежите:
на порталу Foundry изаберите **Операције > Администратор** (или **Израда > Агенти > Трагови**) и **Повежи** ресурс
Application Insights. Серверски трагови за упите и хостоване агенте затим се аутоматски прослеђују;
не морате да додајете код.

На порталу се ово обавља једним кликом. Да бисте то скриптовали, креирајте ресурсе помоћу `az`, а затим додајте везу пројекта
категорије `AppInsights` (веза је подређени ресурс пројекта у ARM-у):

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

Унесите ниску за повезивање у `.env` као `APPLICATIONINSIGHTS_CONNECTION_STRING` а ARM ИД компоненте као
`APPINSIGHTS_RESOURCE_ID`Креирањем ресурса App Insights такође се креира паметни детектор *аномалија отказа* и правило упозорења
у вашој групи ресурса; не заборавите да га уклоните у одељку [Чишћење](#clean-up).

## 2. Креирајте агента и емитујте трагове

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (клијентско трејсовање, **у прегледној верзији**) конфигурише извозник Azure Monitor, шаље три
питања преко крајње тачке Responses пројекта и исписује **ИД трага**. Захтеви морају да иду преко
крајње тачке пројекта са `agent_reference`, иначе континуирано оцењивање не може да их види.
Упити и одговори се **не** бележе осим ако не проследите `--record-content`; користите то само током развоја.
`--entra-auth` извози помоћу вашег Entra идентитета уместо кључа ниске за повезивање (није проверено уживо).

Потребно је неколико минута да се телеметријски подаци појаве у Application Insights. Сачекајте једном, а затим покрените упит. Одмах након што
повежете Application Insights, може проћи неколико минута док услуга не почне да усмерава серверске распоне ка њему:
током провере уживо, прва три покретања непосредно након повезивања произвела су само клијентске распоне, а
каснија покретања произвела су и једне и друге. Ако недостају серверски распони, пошаљите још питања након кратког чекања.

## 3. Упитајте телеметријске податке помоћу KQL-а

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

Цене изнад су само чувари места; користите актуелне вредности са странице са ценама услуге Foundry.
Распони агента смештају се у табелу `dependencies` . Поља која користе упити, а која су сва примећена током покретања уживо:

| Поље у `customDimensions` | Значење |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Који агент и верзија су произвели распон |
| `gen_ai.request.model`, `gen_ai.response.model` | Модел који је затражен и модел који је одговорио (одговор садржи датумски суфикс) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Токени по позиву модела, у распонима `chat` распонима |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Повежите траг са разговором или одговором |

Две ствари које изненаде људе:

- **Свако покретање се појављује двапут..** Услуга емитује `invoke_agent <name>:<version>` а, када је омогућено клијентско трејсовање,
  ваш процес емитује `invoke_agent <name>`. Распон услуге има `gen_ai.agent.version`; упити за покретања, обим и
  грешке задржавају само тај распон како би се свако покретање пребројало једном.
- **Називи модела садрже датумски суфикс** (на пример `gpt-5.1-2025-11-13`), па групишите по моделу, а не по називу примене.

Уочено током покретања уживо (3 питања): `chat` p50 око 1,7 s, услуга `invoke_agent` p50 око 2,5 s и
266 улазних и 505 излазних токена. Упит за грешке није вратио редове јер није дошло ни до једне грешке. Упити за неуспехе позива алата
неуспехе позива алата (`execute_tool`) написани су на исти начин, али **нису проверени уживо**: демо агент нема алате.

## 4. Оцените активни саобраћај помоћу континуираног оцењивања (у прегледној верзији)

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

Правило се активира на `responseCompleted`, узоркује проценат одговора (`--sampling-rate`) и ограничава трошкове помоћу вредности
`--max-hourly-runs` (подразумевана вредност услуге је 100 покретања на сат). Свако узорковано питање постаје једно покретање оцењивања
које оцењују оцењивачи (подразумевано: релевантност, придржавање задатка, насиље). У стварном саобраћају користите ниску стопу узорковања. Једна
варијанта `scheduled` варијанта (`--interval-hours`, `--max-traces`) оцењује недавне трагове по распореду; ова функција је
**у прегледној верзији** и **није проверена уживо**.

Резултат уживо: три одговора су произвела три довршена покретања. Захтев ван теме који је агент исправно
одбио добио је оцену 1,0 за релевантност и није испунио тај праг. То је подсетник да прегледате неуспехе пре него што
реагујете на њих: одбијање може бити исправно понашање.

**Који API??** Курс користи `openai_client.evals.create` и `project_client.evaluation_rules.create_or_update`
јер је то оно што документација Learn о континуираном оцењивању тренутно описује. OpenAI SDK исписује поруку
`DeprecationWarning` да је Evals API застарео, а Learn га не помиње. Поново проверите страницу
пре него што ово узмете као основу; ова лекција не нагађа шта је замена.

## 5. Надгледајте активне евиденције помоћу `azd ai agent monitor`

За **хостованог** агента (лекција 4, 5 и 8) можете да стримујете евиденције контејнера:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ово не функционише за агента са упитом из ове лекције. Заставице су проверене у односу на `azd ai agent monitor
--help` (azd agents 1.3.1) али команда **није проверена уживо**.

## 6. Упозорења и контролна табла (шта даље)

Није проверено уживо, осим што се креирањем ресурса Application Insights такође креира правило упозорења за *аномалије отказа* .
Картица услуге Foundry **Израда > Агенти > Надгледање** приказује периодична оцењивања, заказано тестирање црвеним тимом (у прегледној верзији)
и упозорења за оцењивање (у прегледној верзији). Следећи корак су правила упозорења Azure Monitor над сопственим KQL упитима, (на пример, стопа грешака изнад
прага) — направите их на основу упита из одељка `kql_queries.py`.

## Шта је потврђено

Проверено 10. децембра 2026. помоћу azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 и openai 3.63.0, у односу на активни пројекат:
креирање ресурса, веза пројекта, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` и `errors` са завршним филтером на `gen_ai.agent.version`, проверено
у односу на сирови број оба типа распона; `trace`, `latency` и `tokens` у ранијем покретању),
`create_evaluation_rule.py` (оцењивачи, continuous, list, results, pause, resume, delete) и чишћење.
Упит `errors` није вратио редове јер није дошло ни до једне грешке, па путања за грешке није испробана уживо.
**Није проверено уживо:** заказано правило, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
упити за неуспехе позива алата, правила упозорења и прикази на порталу. За тестове ван мреже у
`tests/test_production_monitoring.py` није потребна мрежа.

## Чишћење

Бришите овим редоследом. Прво заказана правила, да би престала да генеришу трошкове:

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

| Проблем | Решење |
|---|---|
| Упити не враћају редове | Сачекајте неколико минута након покретања; проверите временски распон и `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Спора машина; поставите `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Покретања оцењивања се завршавају неуспешно | Позовите агента преко крајње тачке Responses пројекта са `agent_reference`. |
| Приступ правилу оцењивања је одбијен | Доделите управљаном идентитету пројекта улогу **Корисник услуге Foundry** за ресурс Foundry. |
| Приступ упиту је забрањен | Додајте улогу **читалац за Log Analytics** (и читалац за привилеговане податке надгледања за заштићене табеле). |
| HTTP 429 од API-ја за упите | Помоћна функција чека па покушава поново; смањите временски распон. |
| Бројеви изгледају удвостручено | Бројите клијентске и серверске распоне; филтрирајте по `gen_ai.agent.version`. |

## Извори

- [Подешавање трејсовања за агенте Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Клијентско трејсовање (у прегледној верзији)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Континуирано и заказано оцењивање (у прегледној верзији)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Контролна табла за надгледање агената](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Следећи кораци

- Користите ове сигнале да бисте унапредили агента у [лекцији 9](../../../lesson-9-agent-optimizer).
- Поставите оцењивања као услов за издања и безбедно испоручујте у [лекцији 13](../../../lesson-13-agent-cicd).
- Закажите периодична покретања или покретања заснована на догађајима помоћу [Лекција 10: рутине](../lesson-10-routines/README.md) (у прегледној верзији).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->