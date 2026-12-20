# పాఠం 12: ప్రొడక్షన్‌లో ఏజెంట్లను పర్యవేక్షించడం (ట్రేసింగ్, KQL, నిరంతర మూల్యాంకనం)

> **స్థితి:** 2026 డిసెంబర్ 10న తనిఖీ చేయబడింది. సర్వర్-వైపు ట్రేసింగ్ సాధారణ లభ్యతలో ఉంది; క్లయింట్-వైపు
> ట్రేసింగ్, నిరంతర మూల్యాంకనం మరియు మూల్యాంకన హెచ్చరికలు **(ప్రివ్యూ)**. అమలు చేసిన దశలు
> లైవ్ Microsoft Foundry ప్రాజెక్ట్‌పై **ధృవీకరించిన అంశాలు**.

[పాఠం 3](../lesson-3-agent-evals/README.md) ప్రారంభించే ముందు ఏజెంట్‌ను మూల్యాంకనం చేయడం నేర్పింది మరియు
పర్యవేక్షణను పరిచయం చేసింది. ఈ పాఠం **ప్రారంభించిన తర్వాత**: నిజమైన వినియోగదారులు ఏమి
అనుభవిస్తున్నారో, అది ఎంత వేగంగా మరియు ఎంత ఖర్చుతో జరుగుతోందో, నాణ్యతలో మార్పు వస్తోందో లేదో, లాగ్‌లను చేతితో చదవకుండానే తెలుసుకోవడం గురించి.

## మీరు నేర్చుకునేవి

- వర్క్‌స్పేస్-ఆధారిత **Application Insights** వనరును Foundry ప్రాజెక్ట్‌కు అనుసంధానించండి; అప్పుడు ప్రతి ఏజెంట్ రన్ ట్రేస్‌లను రూపొందిస్తుంది.
- జోడించండి **క్లయింట్-వైపు ట్రేసింగ్** (ప్రివ్యూ) మీ స్వంత కోడ్ మరియు ఏజెంట్ రన్ ఒకే ట్రేస్ IDని పంచుకునేలా చేయడానికి.
- టెలిమెట్రీని **KQL**: తో ప్రశ్నించండి: ఇటీవలి రన్‌లు, లేటెన్సీ పర్సెంటైల్‌లు, లోపాల రేటు, టోకెన్ వినియోగం మరియు ఖర్చు.
- జోడించండి **నిరంతర మూల్యాంకన నియమాన్ని** (ప్రివ్యూ) లైవ్ ప్రతిస్పందనల నమూనాకు ఆటోమేటిక్‌గా స్కోర్ ఇవ్వడానికి, ఆపై స్కోర్‌లను పరిశీలించండి.
- ఏమి `azd ai agent monitor` చేస్తుందో (హోస్ట్ చేసిన ఏజెంట్లకే) మరియు హెచ్చరికలు ఎక్కడ సరిపోతాయో తెలుసుకోండి.

## ముందస్తు అవసరాలు

- పాఠాలు 1–3 పూర్తయ్యాయి; Microsoft Foundry ప్రాజెక్ట్‌లో `gpt-5.1` డిప్లాయ్‌మెంట్ ఉంది; `az login` పూర్తయింది.
- Python 3.12+ మరియు `pip install -r requirements.txt` రిపాజిటరీ మూల డైరెక్టరీలో, అలాగే
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights వనరు మరియు Log Analytics వర్క్‌స్పేస్ సృష్టించే హక్కులు, **Log Analytics Reader**
  వాటిపై ప్రశ్నలు అమలు చేయడానికి, మరియు **Foundry User** ప్రాజెక్ట్ నిర్వహిత గుర్తింపుకు (మూల్యాంకన నియమాలకు అవసరం).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` మరియు ప్లేస్‌హోల్డర్‌లను పూరించండి.

## 1. ప్రాజెక్ట్‌కు Application Insights‌ను అనుసంధానించండి

Log Analytics వర్క్‌స్పేస్ మరియు వర్క్‌స్పేస్-ఆధారిత Application Insights వనరును సృష్టించి, ఆపై దాన్ని అనుసంధానించండి:
Foundry పోర్టల్‌లో **Operate > Admin** (లేదా **Build > Agents > Traces**) ఎంచుకుని **Connect** ద్వారా ఒక
Application Insights వనరును అనుసంధానించండి. ఆ తర్వాత ప్రాంప్ట్ మరియు హోస్ట్ చేసిన ఏజెంట్ల సర్వర్-వైపు ట్రేస్‌లు ఆటోమేటిక్‌గా వస్తాయి;
మీరు కోడ్ ఏదీ జోడించాల్సిన అవసరం లేదు.

పోర్టల్‌లో ఇది ఒక్క క్లిక్‌తో జరుగుతుంది. స్క్రిప్ట్‌తో చేయాలంటే, వనరులను `az`తో సృష్టించి, ఆపై ప్రాజెక్ట్‌కు
వర్గంతో ఒక `AppInsights` (కనెక్షన్‌ను జోడించండి: ARMలో కనెక్షన్ ప్రాజెక్ట్‌కు చైల్డ్‌గా ఉంటుంది):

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

కనెక్షన్ స్ట్రింగ్‌ను `.env` లో `APPLICATIONINSIGHTS_CONNECTION_STRING` గా, అలాగే కాంపోనెంట్ ARM IDని
`APPINSIGHTS_RESOURCE_ID`గా ఉంచండి. App Insights వనరును సృష్టించినప్పుడు మీ వనరుల సమూహంలో ఒక *Failure Anomalies* స్మార్ట్-డిటెక్టర్
హెచ్చరిక నియమం కూడా ఏర్పడుతుంది; దాన్ని [శుభ్రపరిచే సమయంలో](#clean-up).

## 2. ఏజెంట్‌ను సృష్టించి ట్రేస్‌లను పంపండి

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (క్లయింట్-వైపు ట్రేసింగ్, **ప్రివ్యూ**) Azure Monitor ఎగుమతిదారుని కాన్ఫిగర్ చేస్తుంది, మూడు
ప్రశ్నలను ప్రాజెక్ట్ Responses ఎండ్‌పాయింట్ ద్వారా పంపి, ఒక **ట్రేస్ ID**. అభ్యర్థనలు తప్పనిసరిగా
ప్రాజెక్ట్ ఎండ్‌పాయింట్ ద్వారా, ఒక `agent_reference`తో వెళ్లాలి; లేకపోతే నిరంతర మూల్యాంకనం వాటిని చూడలేదు.
ప్రాంప్ట్‌లు మరియు సమాధానాలు **నమోదు** చేయబడవు; మీరు `--record-content`ను పంపితే తప్ప. దీన్ని అభివృద్ధి సమయంలో మాత్రమే ఉపయోగించండి.
`--entra-auth` కనెక్షన్-స్ట్రింగ్ కీకి బదులుగా మీ Entra గుర్తింపుతో ఎగుమతి చేస్తుంది (లైవ్‌లో ధృవీకరించబడలేదు).

టెలిమెట్రీ Application Insights‌లో కనిపించడానికి కొన్ని నిమిషాలు పడుతుంది. ఒకసారి వేచి, ఆపై ప్రశ్నించండి. మీరు
Application Insights‌ను అనుసంధానించిన వెంటనే, సర్వర్-వైపు స్పాన్‌లను దానికి పంపడం ప్రారంభించడానికి సేవకు కొన్ని నిమిషాలు పట్టవచ్చు:
లైవ్ తనిఖీలో, అనుసంధానించిన వెంటనే పంపిన మొదటి మూడు రన్‌లలో క్లయింట్-వైపు స్పాన్‌లు మాత్రమే వచ్చాయి;
తర్వాత పంపిన రన్‌లలో రెండూ వచ్చాయి. సర్వర్-వైపు స్పాన్‌లు కనిపించకపోతే, కొద్దిసేపు వేచి మరిన్ని ప్రశ్నలు పంపండి.

## 3. టెలిమెట్రీని KQLతో ప్రశ్నించండి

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

పైన చూపిన ధరలు నమూనా విలువలు మాత్రమే; Foundry ధరల పేజీలోని ప్రస్తుత గణాంకాలను ఉపయోగించండి.
ఏజెంట్ స్పాన్‌లు `dependencies` పట్టికలో చేరతాయి. క్వెరీలు ఉపయోగించే ఫీల్డ్‌లు, అన్నీ లైవ్ రన్‌లో గమనించినవే:

| లోని ఫీల్డ్ `customDimensions` | అర్థం |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ఏ ఏజెంట్, ఏ వెర్షన్ స్పాన్‌ను రూపొందించిందో |
| `gen_ai.request.model`, `gen_ai.response.model` | అడిగిన మోడల్, సమాధానమిచ్చిన మోడల్ (ప్రతిస్పందనలో తేదీ ప్రత్యయం ఉంటుంది) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ప్రతి మోడల్ కాల్‌కు టోకెన్‌లు, `chat` స్పాన్‌లలో |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ట్రేస్‌ను సంభాషణతో లేదా ప్రతిస్పందనతో జతచేయండి |

ఆశ్చర్యం కలిగించే రెండు విషయాలు:

- **ప్రతి రన్ రెండుసార్లు కనిపిస్తుంది..** సేవ `invoke_agent <name>:<version>` ను పంపుతుంది; క్లయింట్-వైపు ట్రేసింగ్ ఉంటే,
  మీ ప్రాసెస్ `invoke_agent <name>`ను పంపుతుంది. సేవా స్పాన్‌లో `gen_ai.agent.version`ఉంటుంది; రన్, పరిమాణం మరియు
  లోపాల క్వెరీలు ప్రతి రన్‌ను ఒక్కసారే లెక్కించడానికి ఆ స్పాన్‌ను మాత్రమే ఎంచుకుంటాయి.
- **మోడల్ పేర్లకు తేదీ ప్రత్యయం ఉంటుంది** (ఉదాహరణకు `gpt-5.1-2025-11-13`); కాబట్టి డిప్లాయ్‌మెంట్ పేరు ఆధారంగా కాకుండా మోడల్ ఆధారంగా సమూహపరచండి.

లైవ్ రన్‌లో గమనించినది (3 ప్రశ్నలు): `chat` p50 సుమారు 1.7 సెకన్లు, సేవా `invoke_agent` p50 సుమారు 2.5 సెకన్లు, అలాగే
266 ఇన్‌పుట్ టోకెన్‌లు మరియు 505 అవుట్‌పుట్ టోకెన్‌లు. ఏదీ విఫలం కాకపోవడంతో లోపాల క్వెరీలో వరుసలు రాలేదు. టూల్-కాల్
వైఫల్య క్వెరీలు (`execute_tool`) అదే విధంగా రాయబడ్డాయి, కానీ అవి **లైవ్‌లో ధృవీకరించబడలేదు**: డెమో ఏజెంట్‌కు టూల్స్ లేవు.

## 4. నిరంతర మూల్యాంకనంతో లైవ్ ట్రాఫిక్‌కు స్కోర్ ఇవ్వండి (ప్రివ్యూ)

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

నియమం `responseCompleted`పై అమలవుతుంది, ప్రతిస్పందనలలో కొంత శాతాన్ని నమూనాగా ఎంచుకుంటుంది (`--sampling-rate`) తో ఖర్చును పరిమితం చేస్తుంది
`--max-hourly-runs` (సేవ డిఫాల్ట్‌గా గంటకు 100 రన్‌లు అనుమతిస్తుంది). ప్రతి నమూనా ప్రతిస్పందన ఒక మూల్యాంకన
రన్‌గా మారుతుంది; దానికి మూల్యాంకకులు స్కోర్ ఇస్తారు (డిఫాల్ట్‌గా: సంబంధితత, పనికి కట్టుబడి ఉండటం, హింస). నిజమైన
ట్రాఫిక్‌లో తక్కువ నమూనా రేటును ఉపయోగించండి. ఒక `scheduled` వేరియంట్ (`--interval-hours`, `--max-traces`) ఇటీవలి ట్రేస్‌లకు టైమర్ ఆధారంగా స్కోర్ ఇస్తుంది; ఇది
**ప్రివ్యూ** మరియు ఇది **లైవ్‌లో ధృవీకరించబడలేదు**.

లైవ్ ఫలితం: మూడు ప్రతిస్పందనల వల్ల మూడు పూర్తయిన రన్‌లు వచ్చాయి. ఏజెంట్ సరిగ్గా
తిరస్కరించిన సంబంధంలేని అభ్యర్థనకు సంబంధితతపై 1.0 స్కోర్ వచ్చి, ఆ పరిమితిని చేరలేదు. విఫలాలను చర్య
తీసుకునే ముందు చదవాలని ఇది గుర్తుచేస్తుంది: అభ్యర్థనను తిరస్కరించడం సరైన ప్రవర్తన కావచ్చు.

**ఏ API?** ఈ కోర్సు `openai_client.evals.create` తో పాటు `project_client.evaluation_rules.create_or_update`
ను ఉపయోగిస్తుంది, ఎందుకంటే ప్రస్తుతం Learn నిరంతర మూల్యాంకన పేజీ దానినే డాక్యుమెంట్ చేస్తోంది. OpenAI SDK,
`DeprecationWarning` Evals API నిలిపివేయబడిందని హెచ్చరికను చూపుతుంది; Learn దాని గురించి ప్రస్తావించదు. ఈ పాఠం ప్రత్యామ్నాయాన్ని ఊహించదు;
దీనిపై ఆధారపడి నిర్మించే ముందు పేజీని మళ్లీ తనిఖీ చేయండి.

## 5. లైవ్ లాగ్‌లను వీక్షించండి: `azd ai agent monitor`

ఒక **హోస్ట్ చేసిన** ఏజెంట్‌కి (పాఠాలు 4, 5 మరియు 8లో) మీరు కంటైనర్ లాగ్‌లను స్ట్రీమ్ చేయవచ్చు:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ఈ పాఠంలోని ప్రాంప్ట్ ఏజెంట్‌కు ఇది పని చేయదు. ఫ్లాగ్‌లను `azd ai agent monitor
--help` (azd agents 1.3.1) తో తనిఖీ చేశారు, కానీ కమాండ్ **లైవ్‌లో ధృవీకరించబడలేదు**.

## 6. హెచ్చరికలు మరియు డాష్‌బోర్డ్ (తదుపరి ఏమిటి)

లైవ్‌లో ధృవీకరించనిది; అయితే Application Insights‌ను సృష్టించినప్పుడు ఒక *Failure Anomalies* హెచ్చరిక నియమం కూడా సృష్టించబడుతుంది.
Foundryలోని **Build > Agents > Monitor** ట్యాబ్ పునరావృత మూల్యాంకనాలు, షెడ్యూల్ చేసిన రెడ్ టీమింగ్‌ను (ప్రివ్యూ)
మరియు మూల్యాంకన హెచ్చరికలను (ప్రివ్యూ)చూపిస్తుంది. మీ స్వంత KQLపై ఆధారపడిన Azure Monitor హెచ్చరిక నియమాలు, (ఉదాహరణకు లోపాల రేటు
ఒక పరిమితిని దాటితే) అనేవి తదుపరి దశ; వాటిని `kql_queries.py`.

## ధృవీకరించిన అంశాల్లోని

క్వెరీలతో రూపొందించండి.
2026 డిసెంబర్ 10న azd agents 1.3.1, azure-ai-projects 2.11.0, azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 మరియు openai 3.63.0తో, లైవ్ ప్రాజెక్ట్‌పై ధృవీకరించబడింది:
వనరులు, ప్రాజెక్ట్ కనెక్షన్‌ను సృష్టించడం, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` మరియు `errors` పై తుది ఫిల్టర్‌తో `gen_ai.agent.version`చేయడం ధృవీకరించబడింది;
రెండు రకాల స్పాన్‌ల ముడి లెక్కతో పోల్చి; `trace`, `latency` మరియు `tokens` మునుపటి రన్‌లో),
`create_evaluation_rule.py` (మూల్యాంకకులు, continuous, list, results, pause, resume, delete) మరియు శుభ్రపరచడం.
ది `errors` క్వెరీలో ఏదీ విఫలం కాకపోవడంతో వరుసలు రాలేదు; అందువల్ల దాని వైఫల్య మార్గాన్ని లైవ్‌లో పరీక్షించలేదు.
**లైవ్‌లో ధృవీకరించబడలేదు:** షెడ్యూల్ చేసిన నియమం, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
టూల్-కాల్ వైఫల్య క్వెరీలు, హెచ్చరిక నియమాలు మరియు పోర్టల్ వీక్షణలు. లోకల్ పరీక్షలకు
`tests/test_production_monitoring.py` నెట్‌వర్క్ అవసరం లేదు.

## శుభ్రపరచడం

ఈ క్రమంలో తొలగించండి. బిల్లింగ్ ఆగేలా ముందుగా షెడ్యూల్ చేసిన నియమాలను తొలగించండి:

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

## సమస్య పరిష్కారం

| లక్షణం | పరిష్కారం |
|---|---|
| క్వెరీల్లో వరుసలు రావడం లేదు | రన్ తర్వాత కొన్ని నిమిషాలు వేచి ఉండండి; సమయ పరిధిని నిర్ధారించండి మరియు `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | యంత్రం నెమ్మదిగా ఉంటే; సెట్ చేయండి `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| మూల్యాంకన రన్‌లు విఫలమవుతున్నాయి | ప్రాజెక్ట్ Responses ఎండ్‌పాయింట్ ద్వారా ఏజెంట్‌ను `agent_reference`. |
| తో కాల్ చేయండి | మూల్యాంకన నియమం నిరాకరించబడుతోంది **ప్రాజెక్ట్ నిర్వహిత గుర్తింపుకు** Foundry వనరుపై Foundry User పాత్ర ఇవ్వండి. |
| క్వెరీకి అనుమతి నిరాకరించబడింది | జోడించండి **Log Analytics Reader** (మరియు రక్షిత పట్టికల కోసం Privileged Monitoring Data Reader పాత్రలను). |
| క్వెరీ API నుంచి HTTP 429 | హెల్పర్ విరామం తీసుకుని మళ్లీ ప్రయత్నిస్తుంది; సమయ పరిధిని తగ్గించండి. |
| లెక్కలు రెట్టింపుగా కనిపిస్తున్నాయి | మీరు క్లయింట్ మరియు సేవా స్పాన్‌లను లెక్కిస్తున్నారు; వీటిని ఫిల్టర్ చేయండి `gen_ai.agent.version`. |

## మూలాలు

- [Foundry ఏజెంట్ల కోసం ట్రేసింగ్‌ను సెటప్ చేయండి](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [క్లయింట్-వైపు ట్రేసింగ్ (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [నిరంతర మరియు షెడ్యూల్ చేసిన మూల్యాంకనం (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ఏజెంట్ల పర్యవేక్షణ డాష్‌బోర్డ్](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## తదుపరి దశలు

- ఏజెంట్‌ను మెరుగుపరచడానికి ఈ సంకేతాలను [పాఠం 9లో](../../../lesson-9-agent-optimizer).
- ఉపయోగించండి; మూల్యాంకనాల ఆధారంగా విడుదలలను ఆమోదించి, సురక్షితంగా విడుదల చేయడం [పాఠం 13లో](../../../lesson-13-agent-cicd).
- పునరావృత లేదా ఈవెంట్-ఆధారిత రన్‌లను షెడ్యూల్ చేయడం [పాఠం 10: రొటీన్‌లు](../lesson-10-routines/README.md) (ప్రివ్యూ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->