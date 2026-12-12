# Aralin 12: Subaybayan ang mga agent sa production (tracing, KQL, tuloy-tuloy na pagsusuri)

> **Status:** sinuri noong 10 Disyembre 2026. Karaniwang available na ang server-side tracing; ang client-side
> tracing, tuloy-tuloy na pagsusuri at Evaluation Alerts ay nasa **(preview)**. Nakalista sa
> ang mga hakbang na isinagawa **Ano ang napatunayan**.

[Aralin 3](../lesson-3-agent-evals/README.md) itinuro sa iyo kung paano suriin ang isang agent bago ilunsad at
ipinakilala ang observability. Tungkol ang araling ito sa **pagkatapos ilunsad**: malalaman mo kung ano ang nararanasan ng mga tunay na user
kung gaano ito kabilis at kamahal, at kung bumababa ang kalidad, nang hindi kailangang basahin ang mga log nang mano-mano.

## Ano ang matututunan mo

- Ikonekta ang isang **Application Insights** resource na nakabatay sa workspace sa isang Foundry project para makagawa ng mga trace ang bawat takbo ng agent.
- Magdagdag ng **client-side tracing** (preview) para magkapareho ang trace ID ng sarili mong code at ng takbo ng agent.
- I-query ang telemetry gamit ang **KQL**: para makita ang mga kamakailang takbo, mga percentile ng latency, rate ng error, paggamit ng token at gastos.
- Mag-ugnay ng **tuntunin sa tuloy-tuloy na pagsusuri** (preview) para awtomatikong mamarkahan ang sample ng mga live na tugon, at pagkatapos ay tingnan ang mga marka.
- Alamin kung ano ang `azd ai agent monitor` ginagawa ng (mga naka-host na agent lamang) at kung saan pumapasok ang mga alerto.

## Mga kinakailangan

- Natapos na ang Aralin 1–3; may Microsoft Foundry project na may `gpt-5.1` deployment; `az login` handa na.
- Python 3.12+ at `pip install -r requirements.txt` sa root ng repository, at
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Mga pahintulot na gumawa ng Application Insights resource at Log Analytics workspace, **Log Analytics Reader**
  sa mga ito para magpatakbo ng mga query, at **Foundry User** para sa managed identity ng project (na kailangan ng mga tuntunin sa pagsusuri).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` at punan ang mga placeholder.

## 1. Ikonekta ang Application Insights sa project

Gumawa ng Log Analytics workspace at Application Insights resource na nakabatay sa workspace, pagkatapos ay ikonekta ang mga ito:
sa Foundry portal, piliin ang **Operate > Admin** (o **Build > Agents > Traces**) at **Ikonekta** ang
Application Insights resource. Awtomatikong dadaloy ang mga server-side trace para sa prompt at naka-host na mga agent;
wala kang kailangang idagdag na code.

Ginagawa ito ng portal sa isang click. Para i-script ito, gawin ang mga resource gamit ang `az`, pagkatapos ay magdagdag ng project
connection na may kategoryang `AppInsights` (child ng project sa ARM ang connection):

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

Ilagay ang connection string sa `.env` bilang `APPLICATIONINSIGHTS_CONNECTION_STRING` at ang ARM ID ng component bilang
`APPINSIGHTS_RESOURCE_ID`. Kapag ginawa ang App Insights resource, gagawa rin ito ng *Failure Anomalies* smart-detector
alert rule sa resource group mo; tandaan ito sa [Paglilinis](#clean-up).

## 2. Gumawa ng agent at maglabas ng mga trace

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (client-side tracing, **preview**) nagko-configure ng Azure Monitor exporter, nagpapadala ng tatlong
tanong sa Responses endpoint ng project at nagpi-print ng **Trace ID**. Dapat dumaan ang mga request sa
endpoint ng project at may `agent_reference`; kung hindi, hindi makikita ng tuloy-tuloy na pagsusuri ang mga ito.
Hindi **itinatala ang mga prompt at sagot** maliban kung ipasa mo ang `--record-content`; gamitin lang ito sa development.
`--entra-auth` nag-e-export gamit ang iyong Entra identity sa halip na ang key ng connection string (hindi napatunayan sa live na kapaligiran).

Maaaring abutin ng ilang minuto bago lumitaw ang telemetry sa Application Insights. Maghintay muna, saka mag-query. Pagkatapos mong
ikonekta ang Application Insights, maaaring abutin ng ilang minuto bago magsimulang i-route doon ng serbisyo ang mga server-side span:
sa live na pagsusuri, client-side span lang ang ipinadala ng unang tatlong takbo kaagad pagkatapos kumonekta, at
parehong uri naman ang ipinadala ng mga sumunod na takbo. Kung nawawala ang mga server-side span, magpadala pa ng mga tanong pagkaraan ng maikling paghihintay.

## 3. I-query ang telemetry gamit ang KQL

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

Mga placeholder ang mga presyong nasa itaas; gamitin ang kasalukuyang halaga mula sa pahina ng pagpepresyo ng Foundry.
Napupunta ang mga agent span sa `dependencies` table. Ang mga field na ginagamit ng mga query ay pawang naobserbahan sa live na pagpapatakbo:

| Field sa `customDimensions` | Kahulugan |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Aling agent at bersyon ang gumawa ng span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelong hiniling at modelong sumagot (may suffix na petsa ang tugon) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Mga token sa bawat tawag sa modelo, sa mga `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Iugnay ang isang trace sa isang pag-uusap o tugon |

May dalawang bagay na ikinagugulat ng mga tao:

- **Dalawang beses lumalabas ang bawat takbo.** Naglalabas ang serbisyo ng `invoke_agent <name>:<version>` at, kapag naka-enable ang client-side tracing, naglalabas din ang
  proseso mo ng `invoke_agent <name>`. May `gen_ai.agent.version`ang service span; ang mga query para sa takbo, dami at
  error ay pinananatili lang ang isa para isang beses mabilang ang bawat takbo.
- **May suffix na petsa ang mga pangalan ng modelo** (halimbawa, `gpt-5.1-2025-11-13`), kaya igrupo ayon sa modelo, hindi ayon sa pangalan ng deployment.

Naobserbahan sa live na pagpapatakbo (3 tanong): `chat` p50 na humigit-kumulang 1.7 s, service `invoke_agent` p50 na humigit-kumulang 2.5 s, at
266 input token at 505 output token. Walang ibinalik na row ang query ng error dahil walang pumalya. Isinulat sa kaparehong paraan ang mga query para sa pagkabigo ng tool-call
mga query para sa pagkabigo (`execute_tool`) ngunit hindi **nasubukan sa live na kapaligiran**: walang tool ang demo agent.

## 4. Markahan ang live na trapiko gamit ang tuloy-tuloy na pagsusuri (preview)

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

Tumatakbo ang tuntunin sa `responseCompleted`, nagsa-sample ng porsiyento ng mga tugon (`--sampling-rate`) at nililimitahan ang gastos gamit ang
`--max-hourly-runs` (ang default ng serbisyo ay 100 takbo kada oras). Nagiging isang evaluation
takbo ang bawat na-sample na tugon at binibigyan ito ng marka ng mga evaluator (default: relevance, pagsunod sa gawain, karahasan). Gumamit ng mababang sampling rate sa totoong
trapiko. Isang `scheduled` variant (`--interval-hours`, `--max-traces`) ang nagbibigay ng marka sa mga kamakailang trace ayon sa iskedyul; nasa
**preview** ito at **hindi napatunayan sa live na kapaligiran**.

Live na resulta: tatlong tugon ang nagbunga ng tatlong nakumpletong takbo. Nakakuha ng 1.0 sa relevance ang hindi angkop sa paksa na kahilingang wastong
tinanggihan ng agent, at hindi nito naabot ang itinakdang threshold. Paalala ito na basahin muna ang mga pagkabigo bago
kumilos batay sa mga ito: maaaring tamang asal ang pagtanggi.

**Aling API?** Ginagamit sa kurso ang `openai_client.evals.create` kasama ang `project_client.evaluation_rules.create_or_update`
dahil iyon ang nakadokumento ngayon sa pahina ng Learn tungkol sa tuloy-tuloy na pagsusuri. Nagpi-print ang OpenAI SDK ng
`DeprecationWarning` na hindi na ginagamit ang Evals API, at hindi ito binabanggit ng Learn. Suriing muli ang pahina
bago ka umasa rito; hindi nanghuhula ng kapalit ang araling ito.

## 5. Tingnan ang mga live na log gamit ang `azd ai agent monitor`

Para sa isang **naka-host na** agent (sa mga Aralin 4, 5 at 8) maaari kang mag-stream ng mga log ng container:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Hindi ito gumagana para sa prompt agent sa araling ito. Sinuri ang mga flag gamit ang `azd ai agent monitor
--help` (azd agents 1.3.1) ngunit hindi **nasubukan sa live na kapaligiran**.

## 6. Mga alerto at dashboard (kung ano ang susunod)

Hindi napatunayan sa live na kapaligiran, maliban sa nalilikha rin ang isang *Failure Anomalies* alert rule kapag gumagawa ng Application Insights.
Ipinapakita ng tab na **Build > Agents > Monitor** sa Foundry ang mga paulit-ulit na pagsusuri, naka-iskedyul na red teaming (preview)
at Evaluation Alerts (preview). Ang susunod na hakbang ay gumawa ng mga Azure Monitor alert rule batay sa sarili mong KQL, (halimbawa, kung lampas sa
isang threshold) ang rate ng error; gawin ang mga ito mula sa mga query sa `kql_queries.py`.

## Ano ang napatunayan

Napatunayan noong 10 Disyembre 2026 gamit ang azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 at openai 3.63.0, sa isang live na project:
paggawa ng mga resource, ng project connection, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` at `errors` gamit ang huling filter sa `gen_ai.agent.version`, sinuri
batay sa raw na bilang ng parehong uri ng span; `trace`, `latency` at `tokens` sa naunang pagpapatakbo),
`create_evaluation_rule.py` (mga evaluator, tuloy-tuloy na pagsusuri, listahan, resulta, pag-pause, pagpapatuloy, pagtanggal) at paglilinis.
Nagbalik ng walang row ang query na `errors` dahil walang pumalya, kaya hindi nasubukan sa live na kapaligiran ang paraan ng paghawak nito sa pagkabigo.
**Hindi napatunayan sa live na kapaligiran:** ang naka-iskedyul na tuntunin, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
mga query para sa pagkabigo ng tool-call, mga alert rule at mga view sa portal. Hindi nangangailangan ng network ang mga offline test sa
`tests/test_production_monitoring.py` .

## Paglilinis

Magtanggal ayon sa pagkakasunod-sunod na ito. Unahin ang mga naka-iskedyul na tuntunin para tumigil ang pagsingil:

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

## Pag-troubleshoot

| Sintomas | Solusyon |
|---|---|
| Walang row na ibinabalik ang mga query | Maghintay nang ilang minuto pagkatapos ng pagtakbo; tiyaking tama ang saklaw ng oras at `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mabagal ang makina; itakda ang `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Nagtatapos bilang nabigo ang mga evaluation run | Tawagan ang agent sa pamamagitan ng Responses endpoint ng project gamit ang `agent_reference`. |
| Tinanggihan ang evaluation rule | Bigyan ang managed identity ng project ng **Foundry User** sa Foundry resource. |
| Ipinagbabawal ang query | Idagdag ang **Log Analytics Reader** (at Privileged Monitoring Data Reader para sa mga protektadong table). |
| HTTP 429 mula sa query API | Nagpapahinga muna at muling sumusubok ang helper; paliitin ang saklaw. |
| Mukhang doble ang mga bilang | Binibilang mo ang client at service span; mag-filter ayon sa `gen_ai.agent.version`. |

## Mga Pinagmulan

- [Mag-set up ng tracing para sa mga Foundry agent](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Tuloy-tuloy at naka-iskedyul na pagsusuri (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard para sa pagsubaybay sa mga agent](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Mga susunod na hakbang

- Gamitin ang mga signal na ito para pahusayin ang agent sa [Aralin 9](../../../lesson-9-agent-optimizer).
- Gawing kondisyon sa paglabas ang mga pagsusuri at mag-deploy nang ligtas sa [Aralin 13](../../../lesson-13-agent-cicd).
- Mag-iskedyul ng mga paulit-ulit o batay sa kaganapang pagtakbo gamit ang [Aralin 10: mga gawain](../lesson-10-routines/README.md) (preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->