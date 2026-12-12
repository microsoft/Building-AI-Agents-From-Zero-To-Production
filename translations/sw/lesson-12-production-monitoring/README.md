# Somo la 12: Fuatilia mawakala katika mazingira ya uzalishaji (ufuatiliaji, KQL, tathmini endelevu)

> **Hali:** ilikaguliwa tarehe 10 Desemba 2026. Ufuatiliaji wa upande wa seva unapatikana kwa ujumla; ufuatiliaji wa upande wa mteja
> ufuatiliaji, tathmini endelevu na Arifa za Tathmini ziko katika **(hakikisho)**. Hatua zilizotekelezwa
> kwenye mradi halisi wa Microsoft Foundry zimeorodheshwa katika **Kilichothibitishwa**.

[Somo la 3](../lesson-3-agent-evals/README.md) lilikufundisha kutathmini wakala kabla ya kuzindua na
likatambulisha uangalizi. Somo hili linahusu **baada ya kuzindua**: unagundua kile ambacho watumiaji halisi
wanapitia, kasi yake na gharama yake, na kama ubora unashuka, bila kusoma kumbukumbu kwa mkono.

## Utajifunza nini

- Unganisha rasilimali ya **Application Insights** inayotumia workspace kwenye mradi wa Foundry ili kila utekelezaji wa wakala utoe ufuatiliaji.
- Ongeza **ufuatiliaji wa upande wa mteja** (hakikisho) ili msimbo wako na utekelezaji wa wakala vitumie kitambulisho kimoja cha ufuatiliaji.
- Uliza telemetry kwa kutumia **KQL**: utekelezaji wa hivi majuzi, asilimia za muda wa kusubiri, kiwango cha hitilafu, matumizi ya tokeni na gharama.
- Ambatisha **kanuni ya tathmini endelevu** (hakikisho) ili sampuli ya majibu ya moja kwa moja ipimwe kiotomatiki, kisha soma alama hizo.
- Fahamu kinachofanywa na `azd ai agent monitor` na (mawakala wanaopangishwa pekee) na mahali ambapo arifa zinafaa.

## Mahitaji ya awali

- Masomo ya 1–3 yamekamilika; mradi wa Microsoft Foundry wenye `gpt-5.1` deployment; `az login` imekamilika.
- Python 3.12+ na `pip install -r requirements.txt` kwenye mzizi wa hazina, pamoja na
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Ruhusa za kuunda rasilimali ya Application Insights na workspace ya Log Analytics, **Log Analytics Reader**
  kwenye rasilimali hizo ili kutekeleza maswali, na **Foundry User** kwa utambulisho unaosimamiwa wa mradi (unaohitajika na kanuni za tathmini).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` na ujaze nafasi za kuweka thamani.

## 1. Unganisha Application Insights na mradi

Unda workspace ya Log Analytics na rasilimali ya Application Insights inayotumia workspace, kisha uiunganishe:
kwenye tovuti ya Foundry, chagua **Operate > Admin** (au **Build > Agents > Traces**) kisha **Connect** rasilimali ya
Application Insights. Ufuatiliaji wa upande wa seva kwa mawakala wa prompt na mawakala wanaopangishwa utapita kiotomatiki;
huhitaji kuongeza msimbo.

Tovuti hufanya hivi kwa kubofya mara moja. Ili kuandika hati ya kufanya hivyo, unda rasilimali kwa kutumia `az`, kisha ongeza
muunganisho wa mradi wenye kategoria `AppInsights` (muunganisho huo ni mtoto wa mradi katika ARM):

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

Weka mfuatano wa muunganisho katika `.env` kama `APPLICATIONINSIGHTS_CONNECTION_STRING` na kitambulisho cha ARM cha kipengele kama
`APPINSIGHTS_RESOURCE_ID`. Kuunda rasilimali ya App Insights pia huunda kanuni ya arifa ya *Failure Anomalies* smart-detector
katika kikundi chako cha rasilimali; ikumbuke katika [Usafishaji](#clean-up).

## 2. Unda wakala na utoe ufuatiliaji

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ufuatiliaji wa upande wa mteja, **hakikisho**) husanidi kisafirishaji cha Azure Monitor, huuliza maswali matatu
kupitia endpoint ya Responses ya mradi na kuchapisha **Kitambulisho cha Ufuatiliaji**. Maombi lazima yapitie
endpoint ya mradi yenye `agent_reference`, la sivyo tathmini endelevu haziwezi kuyaona.
Prompts na majibu **hayarekodiwi** isipokuwa upitishe `--record-content`; tumia hilo katika uendelezaji pekee.
`--entra-auth` husafirisha kwa kutumia utambulisho wako wa Entra badala ya ufunguo wa mfuatano wa muunganisho (haikuthibitishwa kwenye mfumo halisi).

Telemetry inaweza kuchukua dakika chache kuonekana katika Application Insights. Subiri mara moja, kisha ulize. Mara tu baada ya
kuunganisha Application Insights, huduma inaweza kuchukua dakika kadhaa kuanza kuelekeza spans za upande wa seva humo:
katika ukaguzi wa mfumo halisi, utekelezaji wa kwanza tatu uliotumwa mara tu baada ya kuunganisha ulitoa spans za upande wa mteja pekee, na
utekelezaji uliotumwa baadaye ulitoa zote mbili. Ikiwa spans za upande wa seva hazipo, tuma maswali zaidi baada ya kusubiri kwa muda mfupi.

## 3. Uliza telemetry kwa kutumia KQL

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

Bei zilizo hapo juu ni za mfano; tumia takwimu za sasa kutoka kwenye ukurasa wa bei wa Foundry.
Spans za wakala huingia kwenye jedwali la `dependencies` . Sehemu zinazotumiwa na maswali, zote zilionekana katika utekelezaji halisi:

| Sehemu katika `customDimensions` | Maana |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ni wakala gani na toleo gani lililotoa span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modeli iliyoombwa na modeli iliyojibu (jibu lina kiambishi tamati cha tarehe) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeni kwa kila mwito wa modeli, kwenye `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Unganisha ufuatiliaji na mazungumzo au jibu |

Mambo mawili yanayowashangaza watu:

- **Kila utekelezaji huonekana mara mbili.** Huduma hutoa `invoke_agent <name>:<version>` na, kwa ufuatiliaji wa upande wa mteja,
  mchakato wako hutoa `invoke_agent <name>`. Span ya huduma ina `gen_ai.agent.version`; maswali ya utekelezaji, ujazo na
  hitilafu huhifadhi hiyo moja tu ili kila utekelezaji uhesabiwe mara moja.
- **Majina ya modeli yana kiambishi tamati cha tarehe** (kwa mfano `gpt-5.1-2025-11-13`), kwa hiyo yapange kwa modeli, si kwa jina la deployment.

Kilichoonekana kwenye utekelezaji halisi (maswali 3): `chat` p50 takriban sekunde 1.7, huduma `invoke_agent` p50 takriban sekunde 2.5, na
tokeni 266 za ingizo pamoja na tokeni 505 za toleo. Swali la hitilafu halikurejesha safu kwa sababu hakuna kilichoshindwa. Maswali ya hitilafu za
mwito wa zana (`execute_tool`) yameandikwa kwa njia hiyo hiyo lakini **hayakuthibitishwa kwenye mfumo halisi**: wakala wa onyesho hana zana.

## 4. Pima trafiki ya moja kwa moja kwa kutumia tathmini endelevu (hakikisho)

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

Kanuni hiyo huanzishwa kwa `responseCompleted`, huchukua sampuli ya asilimia fulani ya majibu (`--sampling-rate`) na kuweka kikomo cha gharama kwa kutumia
`--max-hourly-runs` (chaguomsingi ya huduma ni utekelezaji 100 kwa saa). Kila jibu lililochukuliwa kama sampuli huwa utekelezaji mmoja wa tathmini
unaopimwa na watathmini (chaguomsingi: umuhimu, kufuata jukumu, vurugu). Tumia kiwango cha chini cha uchukuaji sampuli katika
trafiki. Aina ya `scheduled` variant (`--interval-hours`, `--max-traces`) hupima ufuatiliaji wa hivi majuzi kwa ratiba; ni
**hakikisho** na **haikuthibitishwa kwenye mfumo halisi**.

Matokeo halisi: majibu matatu yalizalisha utekelezaji tatu uliokamilika. Ombi lisilohusiana na mada ambalo wakala alilikataa kwa usahihi
lilipata alama ya 1.0 ya umuhimu na halikufikia kiwango hicho. Hilo linakukumbusha kusoma hitilafu kabla ya
kuchukua hatua: kukataa kunaweza kuwa tabia sahihi.

**API gani??** Kozi hii hutumia `openai_client.evals.create` pamoja na `project_client.evaluation_rules.create_or_update`
kwa sababu hiyo ndiyo inayofafanuliwa kwa sasa kwenye ukurasa wa Learn kuhusu tathmini endelevu. SDK ya OpenAI huchapisha ujumbe
`DeprecationWarning` unaosema kuwa Evals API imepitwa na wakati, na Learn haitaji API mbadala. Kagua ukurasa tena
kabla ya kutegemea hili; somo hili halikisia mbadala.

## 5. Tazama kumbukumbu za moja kwa moja kwa kutumia `azd ai agent monitor`

Kwa **wakala** anayepangishwa (Masomo ya 4, 5 na 8) unaweza kutiririsha kumbukumbu za kontena:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Haifanyi kazi kwa wakala wa prompt katika somo hili. Bendera zilikaguliwa dhidi ya `azd ai agent monitor
--help` (azd agents 1.3.1) lakini amri hiyo **haikuthibitishwa kwenye mfumo halisi**.

## 6. Arifa na dashibodi (hatua inayofuata)

Haikuthibitishwa kwenye mfumo halisi, isipokuwa kuwa kuunda Application Insights pia huunda kanuni ya arifa ya *Failure Anomalies* .
Kichupo cha Foundry cha **Build > Agents > Monitor** huonyesha tathmini zinazojirudia, majaribio ya timu nyekundu yaliyopangwa (hakikisho)
na Arifa za Tathmini (hakikisho). Kanuni za arifa za Azure Monitor zinazotumia KQL yako mwenyewe (kwa mfano, kiwango cha hitilafu kilicho juu ya
kizingiti) ndizo hatua inayofuata; ziunde kutokana na maswali yaliyo katika `kql_queries.py`.

## Kilichothibitishwa

Ilithibitishwa tarehe 10 Desemba 2026 kwa azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 na openai 3.63.0, dhidi ya mradi halisi:
kuunda rasilimali, muunganisho wa mradi, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` na `errors` kwa kichujio cha mwisho kwenye `gen_ai.agent.version`, vilikaguliwa
dhidi ya hesabu ghafi ya aina zote mbili za span; `trace`, `latency` na `tokens` katika utekelezaji wa awali),
`create_evaluation_rule.py` (watathmini, endelevu, orodha, matokeo, sitisha, endeleza tena, futa) na usafishaji.
Swali la `errors` halikurejesha safu kwa sababu hakuna kilichoshindwa, kwa hiyo njia yake ya hitilafu haikujaribiwa kwenye mfumo halisi.
**Haikuthibitishwa kwenye mfumo halisi:** kanuni iliyopangwa, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
maswali ya hitilafu za mwito wa zana, kanuni za arifa na mionekano ya tovuti. Majaribio ya nje ya mtandao katika
`tests/test_production_monitoring.py` hayahitaji mtandao.

## Usafishaji

Futa kwa mpangilio huu. Kwanza futa kanuni zilizopangwa ili zisitishe utozaji:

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

## Utatuzi wa matatizo

| Dalili | Suluhisho |
|---|---|
| Maswali hayarejeshi safu | Subiri dakika chache baada ya utekelezaji; thibitisha kipindi cha muda na `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mashine ni ya polepole; weka `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Utekelezaji wa tathmini huisha kama umeshindwa | Mwite wakala kupitia endpoint ya Responses ya mradi yenye `agent_reference`. |
| Ruhusa ya kanuni ya tathmini imekataliwa | Mpe utambulisho unaosimamiwa wa mradi jukumu la **Foundry User** kwenye rasilimali ya Foundry. |
| Swali limekatazwa | Ongeza **Log Analytics Reader** (na Privileged Monitoring Data Reader kwa majedwali yaliyolindwa). |
| HTTP 429 kutoka kwa API ya maswali | Kisaidizi huchelewesha na kujaribu tena; punguza kipindi. |
| Hesabu zinaonekana kuwa maradufu | Unahesabu spans za mteja na za huduma; chuja kwa kutumia `gen_ai.agent.version`. |

## Vyanzo

- [Sanidi ufuatiliaji kwa mawakala wa Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Ufuatiliaji wa upande wa mteja (hakikisho)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Tathmini endelevu na zilizopangwa (hakikisho)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashibodi ya kufuatilia mawakala](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Hatua zinazofuata

- Tumia ishara hizi kuboresha wakala katika [Somo la 9](../../../lesson-9-agent-optimizer).
- Zuia matoleo yasiyopitisha tathmini na uyasambaze kwa usalama katika [Somo la 13](../../../lesson-13-agent-cicd).
- Panga utekelezaji unaojirudia au unaoanzishwa na tukio kwa kutumia [Somo la 10: taratibu](../lesson-10-routines/README.md) (hakikisho).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->