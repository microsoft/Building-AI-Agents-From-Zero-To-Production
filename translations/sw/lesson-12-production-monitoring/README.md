# Somo la 12: Fuatilia mawakala katika mazingira ya uzalishaji (ufuatiliaji, KQL, tathmini endelevu)

> **Hali:** ilikaguliwa tarehe 10 Desemba 2026. Ufuatiliaji wa upande wa seva unapatikana kwa jumla; ufuatiliaji wa upande wa mteja
> ufuatiliaji, tathmini endelevu na Arifa za Tathmini ziko katika **(hakikisho)**. Hatua zilizotekelezwa
> kwenye mradi halisi wa Microsoft Foundry zimeorodheshwa katika **Yaliyothibitishwa**.

[Somo la 3](../lesson-3-agent-evals/README.md) lilikuonyesha jinsi ya kutathmini wakala kabla ya kuzinduliwa na
lilianzisha uwezo wa kuchunguza. Somo hili linahusu **baada ya kuzinduliwa**: unagundua kile ambacho watumiaji halisi
wanakipitia, kasi yake na gharama yake, na kama ubora unazorota, bila kusoma kumbukumbu kwa mkono.

## Utajifunza nini

- Unganisha rasilimali ya **Application Insights** inayotumia nafasi ya kazi kwenye mradi wa Foundry ili kila uendeshaji wa wakala utoe ufuatiliaji.
- Ongeza **ufuatiliaji wa upande wa mteja** (katika hakikisho) ili msimbo wako na uendeshaji wa wakala vitumie kitambulisho kimoja cha ufuatiliaji.
- Ulizia telemetry kwa kutumia **KQL**: uendeshaji wa hivi karibuni, asilimia za muda wa kusubiri, kiwango cha hitilafu, matumizi ya tokeni na gharama.
- Ambatisha **kanuni ya tathmini endelevu** (katika hakikisho) ili sampuli ya majibu ya moja kwa moja ipimwe kiotomatiki, kisha usome alama hizo.
- Jua ni nini `azd ai agent monitor` hufanya (kwa mawakala wanaopangishwa pekee) na mahali ambapo arifa zinafaa.

## Mahitaji ya awali

- Masomo ya 1–3 yamekamilika; mradi wa Microsoft Foundry wenye `gpt-5.1` usambazaji; `az login` umekamilika.
- Python 3.12+ na `pip install -r requirements.txt` kwenye mzizi wa hazina, pamoja na
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Ruhusa za kuunda rasilimali ya Application Insights na nafasi ya kazi ya Log Analytics, **Log Analytics Reader**
  kwenye rasilimali hizo ili kutekeleza maswali, na **Foundry User** kwa utambulisho unaosimamiwa wa mradi (unaohitajika na kanuni za tathmini).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` na ujaze nafasi zilizoachwa wazi.

## 1. Unganisha Application Insights na mradi

Unda nafasi ya kazi ya Log Analytics na rasilimali ya Application Insights inayotumia nafasi ya kazi, kisha ziunganishe:
kwenye lango la Foundry chagua **Uendeshaji > Usimamizi** (au **Jenga > Mawakala > Ufuatiliaji**) na **Unganisha** rasilimali ya
Application Insights. Kisha ufuatiliaji wa upande wa seva wa vidokezo na mawakala wanaopangishwa hutiririka kiotomatiki;
huhitaji kuongeza msimbo.

Lango hufanya hivi kwa kubofya mara moja. Ili kuandika hati ya kuendesha mchakato huo, unda rasilimali kwa kutumia `az`, kisha ongeza kwenye mradi
muunganisho wa aina ya `AppInsights` (muunganisho ni sehemu ndogo ya mradi katika ARM):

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
`APPINSIGHTS_RESOURCE_ID`. Kuunda rasilimali ya App Insights pia huunda *Hitilafu zisizo za kawaida* kiigunduzi mahiri
cha arifa katika kikundi chako cha rasilimali; ikumbuke katika [Kusafisha](#clean-up).

## 2. Unda wakala na utoe ufuatiliaji

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ufuatiliaji wa upande wa mteja, **katika hakikisho**) husanidi kisafirishaji cha Azure Monitor, huuliza maswali matatu
kupitia kiisho cha Responses cha mradi na kuchapisha **Kitambulisho cha ufuatiliaji**. Maombi lazima yapitie
kiisho cha mradi chenye `agent_reference`, la sivyo tathmini endelevu haiwezi kuyaona.
Maagizo na majibu **hayarekodiwi** isipokuwa upitishe `--record-content`; tumia hilo katika uendelezaji pekee.
`--entra-auth` husafirisha kwa kutumia utambulisho wako wa Entra badala ya ufunguo wa mfuatano wa muunganisho (haikuthibitishwa katika mazingira halisi).

Telemetry huchukua dakika chache kuonekana katika Application Insights. Subiri mara moja, kisha ulizie. Mara tu baada ya
kuunganisha Application Insights, huduma inaweza kuchukua dakika kadhaa kuanza kuelekeza vipande vya ufuatiliaji vya upande wa seva huko:
katika ukaguzi wa moja kwa moja, uendeshaji wa kwanza tatu uliotumwa mara tu baada ya kuunganisha ulizalisha vipande vya upande wa mteja pekee, na
uendeshaji uliotumwa baadaye ulizalisha vyote viwili. Ikiwa vipande vya upande wa seva havipo, tuma maswali zaidi baada ya kusubiri kwa muda mfupi.

## 3. Ulizia telemetry kwa kutumia KQL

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

Bei zilizo hapo juu ni mifano tu; tumia bei za sasa kutoka kwenye ukurasa wa bei wa Foundry.
Vipande vya ufuatiliaji wa wakala huhifadhiwa katika jedwali la `dependencies` . Sehemu zinazotumiwa na maswali, zote zilionekana katika uendeshaji halisi:

| Sehemu katika `customDimensions` | Maana |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ni wakala gani na toleo gani lililozalisha kipande cha ufuatiliaji |
| `gen_ai.request.model`, `gen_ai.response.model` | Muundo ulioombwa na muundo uliojibu (jibu lina kiambishi tamati cha tarehe) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeni kwa kila mwito wa modeli, kwenye `chat` vipande vya ufuatiliaji |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Unganisha ufuatiliaji na mazungumzo au jibu |

Mambo mawili yanayowashangaza watu:

- **Kila uendeshaji huonekana mara mbili.** Huduma hutoa `invoke_agent <name>:<version>` na, ukiwa na ufuatiliaji wa upande wa mteja,
  mchakato wako hutoa `invoke_agent <name>`. Kipande cha huduma kina `gen_ai.agent.version`; maswali ya uendeshaji, ujazo na
  hitilafu hutumia hicho pekee ili kila uendeshaji uhesabiwe mara moja.
- **Majina ya modeli yana kiambishi tamati cha tarehe** (kwa mfano `gpt-5.1-2025-11-13`), kwa hiyo panga kulingana na modeli, si jina la usambazaji.

Kilichoonekana kwenye uendeshaji halisi (maswali 3): `chat` p50 takriban sekunde 1.7, huduma `invoke_agent` p50 takriban sekunde 2.5, na
tokeni 266 za ingizo pamoja na tokeni 505 za matokeo. Swali la hitilafu halikurudisha safu kwa sababu hakuna kilichoshindwa. Maswali ya hitilafu za
mwito wa zana (`execute_tool`) huandikwa vivyo hivyo lakini **hayakuthibitishwa katika mazingira halisi**: wakala wa onyesho hana zana.

## 4. Pima trafiki ya moja kwa moja kwa tathmini endelevu (katika hakikisho)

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

Kanuni huendeshwa kwenye `responseCompleted`, huchukua sampuli ya asilimia fulani ya majibu (`--sampling-rate`) na kuweka kikomo cha gharama kwa kutumia
`--max-hourly-runs` (chaguo-msingi la huduma ni uendeshaji 100 kwa saa). Kila jibu lililochukuliwa kama sampuli huwa
uendeshaji mmoja wa tathmini unaopimwa na watathmini (chaguo-msingi: umuhimu, kufuata kazi, vurugu). Tumia kiwango cha chini cha sampuli katika
trafiki. Tofauti ya `scheduled` wakala (`--interval-hours`, `--max-traces`) hupima ufuatiliaji wa hivi karibuni kwa ratiba; iko katika
**hakikisho** na **haikuthibitishwa katika mazingira halisi**.

Matokeo ya moja kwa moja: majibu matatu yalizalisha uendeshaji tatu uliokamilika. Ombi lisilohusiana na mada ambalo wakala alilikataa kwa usahihi
lilipata alama 1.0 ya umuhimu na halikufikia kizingiti hicho. Hilo linatukumbusha kusoma makosa kabla ya
kuchukua hatua: kukataa kunaweza kuwa tabia sahihi.

**API gani?** Kozi hii hutumia `openai_client.evals.create` pamoja na `project_client.evaluation_rules.create_or_update`
kwa sababu hayo ndiyo yaliyoandikwa kwenye ukurasa wa Learn kuhusu tathmini endelevu kwa sasa. SDK ya OpenAI huchapisha
`DeprecationWarning` kwamba Evals API imepitwa na wakati, na Learn haitaji hilo. Kagua ukurasa tena
kabla ya kutumia hili; somo hili halibashiri mbadala.

## 5. Tazama kumbukumbu za moja kwa moja ukitumia `azd ai agent monitor`

Kwa **wakala** anayepangishwa (Masomo ya 4, 5 na 8) unaweza kutiririsha kumbukumbu za kontena:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Hili halifanyi kazi kwa wakala wa maagizo katika somo hili. Bendera zilikaguliwa dhidi ya `azd ai agent monitor
--help` (azd agents 1.3.1) lakini amri **haikuthibitishwa katika mazingira halisi**.

## 6. Arifa na dashibodi (hatua inayofuata)

Haikuthibitishwa katika mazingira halisi, isipokuwa kwamba kuunda Application Insights pia huunda *arifa ya Hitilafu zisizo za kawaida* .
Kichupo cha Foundry cha **Jenga > Mawakala > Fuatilia** huonyesha tathmini zinazojirudia, majaribio ya usalama yanayopangwa (katika hakikisho)
na Arifa za Tathmini (katika hakikisho). Kanuni za arifa za Azure Monitor zinazotumia KQL yako mwenyewe (kwa mfano kiwango cha hitilafu kilicho juu ya
kizingiti) ndizo hatua inayofuata; zitengeneze kutokana na maswali katika `kql_queries.py`.

## Yaliyothibitishwa

Ilithibitishwa tarehe 10 Desemba 2026 kwa azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 na openai 3.63.0, dhidi ya mradi halisi:
kuunda rasilimali, muunganisho wa mradi, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` na `errors` kwa kichujio cha mwisho kwenye `gen_ai.agent.version`, vilikaguliwa
dhidi ya hesabu ghafi ya aina zote mbili za vipande vya ufuatiliaji; `trace`, `latency` na `tokens` katika uendeshaji wa awali),
`create_evaluation_rule.py` (watathmini, endelevu, orodha, matokeo, sitisha, endeleza, futa) na usafishaji.
Swali la `errors` halikurudisha safu kwa sababu hakuna kilichoshindwa, kwa hiyo njia yake ya hitilafu haikujaribiwa katika mazingira halisi.
**Haikuthibitishwa katika mazingira halisi:** kanuni iliyopangwa, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
maswali ya hitilafu za mwito wa zana, kanuni za arifa na mwonekano wa lango. Majaribio ya nje ya mtandao katika
`tests/test_production_monitoring.py` hayahitaji mtandao.

## Kusafisha

Futa kwa mpangilio huu. Anza na kanuni zilizopangwa ili zisitishe utozaji:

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
| Maswali hayarudishi safu | Subiri dakika chache baada ya uendeshaji; thibitisha kipindi cha muda na `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mashine ni ya polepole; weka `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Uendeshaji wa tathmini huishia katika hali ya kushindwa | Mwite wakala kupitia kiisho cha Responses cha mradi chenye `agent_reference`. |
| Ruhusa ya kanuni ya tathmini imekataliwa | Ipe utambulisho unaosimamiwa wa mradi jukumu la **Foundry User** kwenye rasilimali ya Foundry. |
| Swali limekatazwa | Ongeza **Log Analytics Reader** (na Privileged Monitoring Data Reader kwa majedwali yaliyolindwa). |
| HTTP 429 kutoka API ya maswali | Kisaidizi husubiri na kujaribu tena; punguza kipindi. |
| Hesabu zinaonekana maradufu | Unahesabu vipande vya ufuatiliaji vya mteja na huduma; chuja kwa kutumia `gen_ai.agent.version`. |

## Vyanzo

- [Sanidi ufuatiliaji kwa mawakala wa Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Ufuatiliaji wa upande wa mteja (hakikisho)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Tathmini endelevu na zilizopangwa (hakikisho)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashibodi ya kufuatilia mawakala](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Hatua zinazofuata

- Tumia ishara hizi kuboresha wakala katika [Somo la 9](../../../lesson-9-agent-optimizer).
- Zuia matoleo kwa kutumia tathmini na uyasambaze kwa usalama katika [Somo la 13](../../../lesson-13-agent-cicd).
- Panga uendeshaji unaojirudia au unaochochewa na tukio kwa kutumia [Somo la 10: taratibu](../lesson-10-routines/README.md) (hakikisho).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->