# పాఠం 12: ప్రొడక్షన్‌లో ఏజెంట్లను పర్యవేక్షించడం (ట్రేసింగ్, KQL, నిరంతర మూల్యాంకనం)

> **స్థితి:** 10 డిసెంబర్ 2026న తనిఖీ చేయబడింది. సర్వర్-సైడ్ ట్రేసింగ్ సాధారణ లభ్యతలో ఉంది; క్లయింట్-సైడ్
> ట్రేసింగ్, నిరంతర మూల్యాంకనం మరియు మూల్యాంకన హెచ్చరికలు **(ప్రివ్యూ)**. అమలు చేసిన దశలు
> లైవ్ Microsoft Foundry ప్రాజెక్ట్‌కు వ్యతిరేకంగా అమలు చేసినవి **ధృవీకరించినవి**.

[పాఠం 3](../lesson-3-agent-evals/README.md) ప్రారంభించే ముందు ఏజెంట్‌ను మూల్యాంకనం చేయడం నేర్పింది, అలాగే
పర్యవేక్షణను పరిచయం చేసింది. ఈ పాఠం **ప్రారంభించిన తర్వాత**: నిజమైన వినియోగదారులు ఏమి
అనుభవిస్తున్నారో, అది ఎంత వేగంగా, ఎంత ఖర్చుతో జరుగుతోందో, నాణ్యతలో మార్పు వస్తోందో లేదో — లాగ్‌లను చేతితో చదవాల్సిన అవసరం లేకుండా తెలుసుకోవడం గురించి.

## మీరు నేర్చుకునేవి

- వర్క్‌స్పేస్ ఆధారిత **Application Insights** వనరును Foundry ప్రాజెక్ట్‌కు కనెక్ట్ చేయండి; తద్వారా ప్రతి ఏజెంట్ రన్ ట్రేస్‌లను ఉత్పత్తి చేస్తుంది.
- జోడించండి **క్లయింట్-సైడ్ ట్రేసింగ్** (ప్రివ్యూ) ద్వారా మీ స్వంత కోడ్, ఏజెంట్ రన్ రెండూ ఒకే ట్రేస్ IDని పంచుకుంటాయి.
- టెలిమెట్రీని దీనితో ప్రశ్నించండి **KQL**: ఇటీవలి రన్‌లు, లేటెన్సీ పర్సెంటైల్‌లు, ఎర్రర్ రేట్, టోకెన్ వినియోగం, ఖర్చు కోసం.
- జోడించండి **నిరంతర మూల్యాంకన నియమాన్ని** (ప్రివ్యూ) ద్వారా లైవ్ ప్రతిస్పందనల నమూనాకు స్వయంచాలకంగా స్కోర్ చేయించి, ఆపై స్కోర్‌లను చదవండి.
- ఏమి `azd ai agent monitor` చేస్తుందో (హోస్ట్ చేసిన ఏజెంట్లకు మాత్రమే) మరియు హెచ్చరికలు ఎక్కడ ఉపయోగపడతాయో తెలుసుకోండి.

## ముందస్తు అవసరాలు

- పాఠాలు 1–3 పూర్తిచేసి ఉండాలి; ఒక `gpt-5.1` డిప్లాయ్‌మెంట్ ఉన్న Microsoft Foundry ప్రాజెక్ట్; `az login` పూర్తి.
- Python 3.12+ మరియు `pip install -r requirements.txt` రిపాజిటరీ రూట్‌లో ఉండాలి; అలాగే
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights వనరు, Log Analytics వర్క్‌స్పేస్ సృష్టించే హక్కులు, **Log Analytics Reader**
  వాటిపై క్వెరీలు అమలు చేయడానికి, మరియు **Foundry User** ప్రాజెక్ట్ మేనేజ్‌డ్ ఐడెంటిటీకి (మూల్యాంకన నియమాలకు అవసరం).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` మరియు ప్లేస్‌హోల్డర్‌లను పూరించండి.

## 1. Application Insights‌ను ప్రాజెక్ట్‌కు కనెక్ట్ చేయండి

Log Analytics వర్క్‌స్పేస్, వర్క్‌స్పేస్ ఆధారిత Application Insights వనరు సృష్టించి, ఆపై దాన్ని కనెక్ట్ చేయండి:
Foundry పోర్టల్‌లో **Operate > Admin** (లేదా **Build > Agents > Traces**) ఎంచుకుని **Connect** చేసి ఒక
Application Insights వనరును ఎంచుకోండి. ఆ తర్వాత ప్రాంప్ట్, హోస్ట్ చేసిన ఏజెంట్ల సర్వర్-సైడ్ ట్రేస్‌లు స్వయంచాలకంగా అందుతాయి;
మీరు కోడ్ ఏదీ జోడించాల్సిన అవసరం లేదు.

పోర్టల్‌లో ఇది ఒక్క క్లిక్‌తో జరుగుతుంది. స్క్రిప్ట్‌తో చేయాలంటే, వీటితో వనరులను సృష్టించి `az`, ఆపై ప్రాజెక్ట్
కనెక్షన్ వర్గంతో `AppInsights` (కనెక్షన్ ARMలో ప్రాజెక్ట్‌కు చైల్డ్‌గా ఉంటుంది):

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

కనెక్షన్ స్ట్రింగ్‌ను `.env` లో `APPLICATIONINSIGHTS_CONNECTION_STRING` గా, కాంపోనెంట్ ARM IDని
`APPINSIGHTS_RESOURCE_ID`గా ఉంచండి. App Insights వనరును సృష్టిస్తే మీ వనరుల సమూహంలో ఒక *Failure Anomalies* స్మార్ట్ డిటెక్టర్
హెచ్చరిక నియమం కూడా ఏర్పడుతుంది; దాన్ని [శుభ్రపరచడం](#clean-up).

## 2. ఏజెంట్‌ను సృష్టించి ట్రేస్‌లను వెలువరించండి

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (క్లయింట్-సైడ్ ట్రేసింగ్, **ప్రివ్యూ**) Azure Monitor ఎగుమతిదారును కాన్ఫిగర్ చేస్తుంది, మూడు
ప్రశ్నలను ప్రాజెక్ట్ Responses ఎండ్‌పాయింట్ ద్వారా అడిగి, ఒక **ట్రేస్ ID**. అభ్యర్థనలు తప్పనిసరిగా
ఎండ్‌పాయింట్‌తో పాటు `agent_reference`ఉండాలి; లేకపోతే నిరంతర మూల్యాంకనం వాటిని చూడలేదు.
మీరు **కాకపోతే ప్రాంప్ట్‌లు, సమాధానాలు** నమోదు చేయబడవు `--record-content`పంపాలి; దాన్ని అభివృద్ధి సమయంలో మాత్రమే ఉపయోగించండి.
`--entra-auth` కనెక్షన్-స్ట్రింగ్ కీకి బదులుగా మీ Entra ఐడెంటిటీతో ఎగుమతి చేస్తుంది (లైవ్‌లో ధృవీకరించబడలేదు).

టెలిమెట్రీ Application Insights‌లో కనిపించడానికి కొన్ని నిమిషాలు పడుతుంది. ఒకసారి వేచి, ఆపై క్వెరీ చేయండి. మీరు
Application Insights‌ను కనెక్ట్ చేసిన వెంటనే, సర్వీస్ సర్వర్-సైడ్ స్పాన్‌లను దానికి పంపడం ప్రారంభించడానికి కొన్ని నిమిషాలు పట్టవచ్చు:
లైవ్ తనిఖీలో, కనెక్ట్ చేసిన వెంటనే పంపిన మొదటి మూడు రన్‌లలో క్లయింట్-సైడ్ స్పాన్‌లు మాత్రమే వచ్చాయి;
తర్వాత పంపిన రన్‌లలో రెండూ వచ్చాయి. సర్వర్-సైడ్ స్పాన్‌లు కనిపించకపోతే, కొద్దిసేపు వేచి మరిన్ని ప్రశ్నలు పంపండి.

## 3. KQLతో టెలిమెట్రీని ప్రశ్నించండి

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

పై ధరలు ఉదాహరణ కోసం మాత్రమే; ప్రస్తుత గణాంకాల కోసం Foundry ధరల పేజీని ఉపయోగించండి.
ఏజెంట్ స్పాన్‌లు ఈ `dependencies` టేబుల్‌లో ఉంటాయి. క్వెరీలు ఉపయోగించే ఫీల్డ్‌లు, లైవ్ రన్‌లో అన్నీ గమనించబడ్డాయి:

| లోని ఫీల్డ్ `customDimensions` | అర్థం |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | స్పాన్‌ను ఏ ఏజెంట్, ఏ వెర్షన్ ఉత్పత్తి చేశాయో |
| `gen_ai.request.model`, `gen_ai.response.model` | అడిగిన మోడల్, సమాధానం ఇచ్చిన మోడల్ (ప్రతిస్పందనలో తేదీ ప్రత్యయం ఉంటుంది) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ప్రతి మోడల్ కాల్‌కు టోకెన్‌లు, `chat` స్పాన్‌లలో |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ట్రేస్‌ను సంభాషణ లేదా ప్రతిస్పందనతో అనుసంధానించండి |

ప్రజలను ఆశ్చర్యపరిచే రెండు విషయాలు:

- **ప్రతి రన్ రెండుసార్లు కనిపిస్తుంది.** సర్వీస్ ఉత్పత్తి చేసేది `invoke_agent <name>:<version>` మరియు క్లయింట్-సైడ్ ట్రేసింగ్‌తో,
  మీ ప్రాసెస్ ఉత్పత్తి చేసేది `invoke_agent <name>`. సర్వీస్ స్పాన్‌లో `gen_ai.agent.version`ఉంటుంది; రన్, వాల్యూమ్,
  ఎర్రర్ క్వెరీలు ఒక్కో రన్‌ను ఒక్కసారి మాత్రమే లెక్కించేందుకు దాన్నే ఉంచుతాయి.
- **మోడల్ పేర్లలో తేదీ ప్రత్యయం ఉంటుంది** (ఉదాహరణకు `gpt-5.1-2025-11-13`), కాబట్టి డిప్లాయ్‌మెంట్ పేరుతో కాకుండా మోడల్‌తో సమూహపరచండి.

లైవ్ రన్‌లో గమనించినవి (3 ప్రశ్నలు): `chat` p50 సుమారు 1.7 సెకన్లు, సర్వీస్ `invoke_agent` p50 సుమారు 2.5 సెకన్లు, మరియు
266 ఇన్‌పుట్, 505 అవుట్‌పుట్ టోకెన్‌లు. ఏదీ విఫలం కాలేదు కాబట్టి ఎర్రర్ క్వెరీలో వరుసలు రాలేదు. టూల్-కాల్
వైఫల్య క్వెరీలు (`execute_tool`) అదే విధంగా రాయబడ్డాయి, కానీ అవి **లైవ్‌లో ధృవీకరించబడలేదు**: డెమో ఏజెంట్‌లో టూల్స్ లేవు.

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

నియమం దీనిపై అమలవుతుంది `responseCompleted`, ప్రతిస్పందనలలో ఒక శాతాన్ని నమూనాగా ఎంచుకుంటుంది (`--sampling-rate`) మరియు ఖర్చును దీనితో పరిమితం చేస్తుంది
`--max-hourly-runs` (సర్వీస్ డిఫాల్ట్‌గా గంటకు 100 రన్‌లు). నమూనాగా ఎంచుకున్న ప్రతి ప్రతిస్పందన ఒక మూల్యాంకన
రన్‌గా మారుతుంది; దానికి మూల్యాంకకులు స్కోర్ ఇస్తారు (డిఫాల్ట్: సంబంధితత, పనికి కట్టుబాటు, హింస). నిజమైన
ట్రాఫిక్‌లో తక్కువ నమూనా రేటును ఉపయోగించండి. ఒక `scheduled` వేరియంట్ (`--interval-hours`, `--max-traces`) ఇటీవలి ట్రేస్‌లకు టైమర్ ఆధారంగా స్కోర్ ఇస్తుంది; ఇది
**ప్రివ్యూ** మరియు **లైవ్‌లో ధృవీకరించబడలేదు**.

లైవ్ ఫలితం: మూడు ప్రతిస్పందనల వల్ల మూడు పూర్తయిన రన్‌లు వచ్చాయి. ఏజెంట్ సరిగ్గా
తిరస్కరించిన విషయానికి సంబంధం లేని అభ్యర్థనకు సంబంధితతపై 1.0 స్కోర్ వచ్చింది; ఆ పరిమితిని చేరుకోలేదు. దానిపై
చర్య తీసుకునే ముందు వైఫల్యాలను చదవాలని ఇది గుర్తుచేస్తుంది: తిరస్కరించడం సరైన ప్రవర్తన కావచ్చు.

**ఏ API??** ఈ కోర్సు ఉపయోగించేది `openai_client.evals.create` తో పాటు `project_client.evaluation_rules.create_or_update`
ఎందుకంటే ప్రస్తుతం Learn నిరంతర మూల్యాంకన పేజీ దానినే డాక్యుమెంట్ చేస్తోంది. OpenAI SDK, Evals API నిలిపివేయబడిందని తెలిపే
`DeprecationWarning` సందేశాన్ని ముద్రిస్తుంది; Learn దాని గురించి ప్రస్తావించదు. ఈ పాఠంపై ఆధారపడి నిర్మించే
ముందు పేజీని మళ్లీ తనిఖీ చేయండి; ఈ పాఠం ప్రత్యామ్నాయం గురించి ఊహించదు.

## 5. దీనితో లైవ్ లాగ్‌లను గమనించండి `azd ai agent monitor`

ఒక **హోస్ట్ చేసిన** ఏజెంట్ కోసం (పాఠాలు 4, 5, 8లో) మీరు కంటైనర్ లాగ్‌లను స్ట్రీమ్ చేయవచ్చు:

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

## 6. హెచ్చరికలు, డ్యాష్‌బోర్డ్ (తర్వాత ఏమి చేయాలి)

Application Insights సృష్టించడం వల్ల *Failure Anomalies* హెచ్చరిక నియమం కూడా ఏర్పడుతుందనే విషయం మినహా, లైవ్‌లో ధృవీకరించబడలేదు.
Foundry **Build > Agents > Monitor** ట్యాబ్‌లో పునరావృత మూల్యాంకనాలు, షెడ్యూల్ చేసిన రెడ్ టీమింగ్ (ప్రివ్యూ)
మరియు మూల్యాంకన హెచ్చరికలు (ప్రివ్యూ)మీ స్వంత KQLపై ఆధారపడిన Azure Monitor హెచ్చరిక నియమాలు (ఉదాహరణకు, ఎర్రర్ రేట్
ఒక పరిమితిని మించితే) తర్వాతి దశ; వాటిని `kql_queries.py`.

## ధృవీకరించినవి

10 డిసెంబర్ 2026న azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0, openai 3.63.0తో లైవ్ ప్రాజెక్ట్‌పై ధృవీకరించబడింది:
వనరులు, ప్రాజెక్ట్ కనెక్షన్ సృష్టించడం, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` మరియు `errors` లో చివరి ఫిల్టర్‌తో `gen_ai.agent.version`, రెండు రకాల స్పాన్‌ల ముడి లెక్కతో తనిఖీ చేయబడింది;
దీనికి వ్యతిరేకంగా `trace`, `latency` మరియు `tokens` మునుపటి రన్‌లో),
`create_evaluation_rule.py` (మూల్యాంకకులు, నిరంతర, జాబితా, ఫలితాలు, పాజ్, పునఃప్రారంభం, తొలగింపు) మరియు శుభ్రపరచడం.
ఈ `errors` క్వెరీలో ఏదీ విఫలం కాలేదు కాబట్టి వరుసలు రాలేదు; అందువల్ల దాని వైఫల్య మార్గాన్ని లైవ్‌లో పరీక్షించలేదు.
**లైవ్‌లో ధృవీకరించబడలేదు:** షెడ్యూల్ చేసిన నియమం, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
టూల్-కాల్ వైఫల్య క్వెరీలు, హెచ్చరిక నియమాలు, పోర్టల్ వీక్షణలు. లోని ఆఫ్‌లైన్ పరీక్షలకు
`tests/test_production_monitoring.py` నెట్‌వర్క్ అవసరం లేదు.

## శుభ్రపరచడం

ఈ క్రమంలో తొలగించండి. బిల్లింగ్ ఆగేందుకు ముందుగా షెడ్యూల్ చేసిన నియమాలను తొలగించండి:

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
| క్వెరీల్లో వరుసలు రావడం లేదు | రన్ తర్వాత కొన్ని నిమిషాలు వేచి ఉండండి; సమయ పరిధిని, `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | నెమ్మదైన యంత్రం; దీన్ని సెట్ చేయండి `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| మూల్యాంకన రన్‌లు విఫలమైనట్లు ముగుస్తున్నాయి | agent‌ను ప్రాజెక్ట్ Responses ఎండ్‌పాయింట్ ద్వారా పిలవండి; దానితో `agent_reference`. |
| మూల్యాంకన నియమానికి అనుమతి నిరాకరించబడింది | ప్రాజెక్ట్ మేనేజ్‌డ్ ఐడెంటిటీకి **Foundry User** Foundry వనరుపై ఇవ్వండి. |
| క్వెరీకి అనుమతి లేదు | జోడించండి **Log Analytics Reader** (మరియు రక్షిత టేబుల్‌ల కోసం Privileged Monitoring Data Reader). |
| క్వెరీ API నుంచి HTTP 429 | సహాయక ఫంక్షన్ విరామం తీసుకుని మళ్లీ ప్రయత్నిస్తుంది; సమయ పరిధిని తగ్గించండి. |
| లెక్కలు రెట్టింపుగా కనిపిస్తున్నాయి | మీరు క్లయింట్, సర్వీస్ స్పాన్‌లను రెండింటినీ లెక్కిస్తున్నారు; దీనిపై ఫిల్టర్ చేయండి `gen_ai.agent.version`. |

## మూలాలు

- [Foundry ఏజెంట్ల కోసం ట్రేసింగ్‌ను సెటప్ చేయండి](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [క్లయింట్-సైడ్ ట్రేసింగ్ (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [నిరంతర, షెడ్యూల్ చేసిన మూల్యాంకనం (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ఏజెంట్ల పర్యవేక్షణ డ్యాష్‌బోర్డ్](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## తదుపరి దశలు

- ఏజెంట్‌ను మెరుగుపరచడానికి ఈ సంకేతాలను [పాఠం 9](../../../lesson-9-agent-optimizer).
- మూల్యాంకనాలపై విడుదలలను ఆపి, సురక్షితంగా విడుదల చేయండి [పాఠం 13](../../../lesson-13-agent-cicd).
- పునరావృత లేదా ఈవెంట్ ఆధారిత రన్‌లను షెడ్యూల్ చేయండి [పాఠం 10: రొటీన్‌లు](../lesson-10-routines/README.md) (ప్రివ్యూ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->