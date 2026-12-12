# పాఠం 10: రొటీన్‌లతో షెడ్యూల్ లేదా ఈవెంట్‌పై ఏజెంట్‌లను నడపండి (ప్రివ్యూ)

> **ప్రివ్యూ.** రొటీన్‌లు మరియు `azd ai routine` ఎక్స్‌టెన్షన్ ప్రివ్యూలో ఉన్నాయి, మారవచ్చు. ఈ పాఠాన్ని 10 డిసెంబర్ 2026న Microsoft Learn మరియు ప్రత్యక్ష సేవతో సరిపోల్చి తనిఖీ చేశాం (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ఇప్పటివరకు మీరు ప్రతి ఏజెంట్ రన్‌ను మీరే ప్రారంభించారు. ఒక **రొటీన్** ట్రిగ్గర్ జరిగినప్పుడు మీ తరఫున ఏజెంట్‌ను ప్రారంభించమని Microsoft Foundryకి చెబుతుంది: ఒక నిర్దిష్ట సమయంలో, cron షెడ్యూల్ ప్రకారం లేదా ఈవెంట్ వచ్చినప్పుడు. ఈ పాఠంలో మీరు చిన్న “స్టాండప్ డైజెస్ట్” ఏజెంట్‌ను రూపొందించి, ఒకసారి మాత్రమే నడిచే రొటీన్‌తోనూ cron రొటీన్‌తోనూ దాన్ని నడిపి, రన్‌లను పరిశీలించి, అన్నింటినీ తొలగిస్తారు.

## ధృవీకరించినవి

| భాగం | స్థితి |
|------|--------|
| ఆఫ్‌లైన్ పరీక్షలు (`tests/test_routines.py`): YAML స్కీమా, కనిష్ఠ cron వ్యవధి, సహాయక లాజిక్, README ఆదేశాలు, గుర్తింపులు లేవు | స్థానికంగా ఉత్తీర్ణం; ప్రతి pull requestలో CI వీటిని నడుపుతుంది |
| Python SDKతో ఏజెంట్ మరియు రొటీన్‌లను సృష్టించడం; ఒకసారి మాత్రమే నడిచే రొటీన్ మరియు ఒక `*/5` cron రొటీన్ రెండూ ప్రారంభమై పూర్తయ్యాయి; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 డిసెంబర్ 2026న ప్రత్యక్షంగా నడిపాం |
| `azd ai routine create --file`, `show`, `delete` | ప్రత్యక్ష రన్. `list` రొటీన్‌లు ఉన్నప్పటికీ “No routines found” అని చూపించింది; SDKని ఉపయోగించండి `list` (చూడండి [సమస్య పరిష్కారం](#troubleshooting)) |
| రొటీన్ రన్‌కు ఏజెంట్ ఇచ్చిన సమాధానాన్ని చదవడం | **ధృవీకరించలేదు.** రన్ రికార్డ్‌లో `response_id`ఉంటుంది, కానీ మా పరీక్షలో Responses API ద్వారా దాన్ని పొందడానికి ప్రయత్నించినప్పుడు 404 వచ్చింది |
| ఈవెంట్ ట్రిగ్గర్‌లు (`github_issue`, Teams `custom`) | **నడపలేదు.** వాటికి GitHub లేదా Teams కనెక్షన్ అవసరం; Learnలోని సమాచారం ఆధారంగా మాత్రమే వివరించాం |
| `azd ai routine update`, మరియు `create` తో `--trigger/--at/--time-zone` ఫ్లాగ్‌లు | **ప్రత్యక్షంగా నడపలేదు** |

## అభ్యాస లక్ష్యాలు

- రొటీన్ అంటే ఏమిటో, ఏమి కాదో వివరించండి.
- ట్రిగ్గర్‌ను ఎంచుకోండి (ఒకసారి, పునరావృతంగా, ఈవెంట్) మరియు దాని పరిమితులను పాటించండి.
- రొటీన్‌ను YAML ఫైల్‌గా రాయండి లేదా కమాండ్ లైన్ లేదా Python నుంచి సృష్టించండి.
- రన్ చరిత్రను చదవండి, రొటీన్‌ను పాజ్ చేయండి, దాన్ని **తొలగించండి** అప్పుడు టోకెన్‌ల ఖర్చు ఆగుతుంది.

## ముందస్తు అవసరాలు

- పాఠాలు 1-2 (ప్రాంప్ట్ ఏజెంట్) మరియు హోస్ట్ చేసిన సందర్భం కోసం, [పాఠం 4](../lesson-4-agentdeployment/README.md) మరియు [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
- ఒక Microsoft Foundry ప్రాజెక్ట్, ఇందులో `gpt-5.1` డిప్లాయ్‌మెంట్ ఉండాలి; అది [మద్దతు ఉన్న రీజియన్‌లో ఉండాలి](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North లేదా Norway East కాకూడదు).
- ప్రాజెక్ట్‌లో మీకు **Foundry User** పాత్ర (లేదా అంతకంటే ఉన్నత పాత్ర) ఉండాలి.
- Python 3.12+, Azure CLI (`az login`) మరియు Azure Developer CLI (`azd`) రొటీన్‌ల ఎక్స్‌టెన్షన్‌తో: `azd ext install azure.ai.routines`.

> **ఖర్చు.** మీరు తొలగించే వరకు రొటీన్ మళ్లీ మళ్లీ ప్రారంభమవుతుంది; ప్రతిసారీ మోడల్ నడుస్తుంది. మీరు సృష్టించే ప్రతి రొటీన్‌ను తొలగించండి. ఈ [శుభ్రపరచడం](#clean-up) విభాగం మీకు చివర్లో కాకుండా మొదటినుంచే గుర్తుండాలి.

## 1. రొటీన్ అంటే ఏమిటి

రొటీన్ అనేది భద్రపరిచిన నియమం: **ఒక ట్రిగ్గర్** తో పాటు **ఒక చర్య**. ట్రిగ్గర్ జరిగినప్పుడు, మీరు భద్రపరిచిన ఇన్‌పుట్‌తో Foundry మీ ఏజెంట్‌ను పిలుస్తుంది. రొటీన్ అనేది ఇవి కాదు:

| ఇది కాదు | ఎందుకు |
|-----------|-----|
| ఒక [A2A](../lesson-7-multi-agent-a2a/README.md) కాల్ | A2Aలో మీరు వేచి ఉండగా ఒక ఏజెంట్ మరొకదాన్ని పిలుస్తుంది. రొటీన్‌కు పిలిచేవారు ఎవరూ ఉండరు: తర్వాత ప్లాట్‌ఫారమే పిలుస్తుంది. |
| మీ మెషీన్‌లోని CI జాబ్ లేదా cron | మీ ల్యాప్‌టాప్ ఆఫ్‌లో ఉన్నా, ఏజెంట్ గుర్తింపుతో ఇది Foundryలో నడుస్తుంది. |
| హోస్ట్ చేసిన ఏజెంట్ స్వంత లూప్ | హోస్ట్ చేసిన ఏజెంట్‌ను పిలిచినప్పుడు అది మీ కోడ్‌ను నడుపుతుంది. దాన్ని ఎప్పుడు పిలవాలో రొటీన్ నిర్ణయిస్తుంది *ఎప్పుడు* పిలవాలో. హోస్ట్ చేసిన ఏజెంట్‌లకే అందుబాటులో ఉండే రిమైండర్ సాధనం, బదులుగా ఏజెంట్ తనకుతానే షెడ్యూల్ చేసుకునేలా చేస్తుంది. |

### ట్రిగ్గర్‌లు

| ట్రిగ్గర్ `type` | ఎప్పుడు ప్రారంభమవుతుంది | పరిమితులు |
|----------------|-------|--------|
| `schedule` | 5-ఫీల్డ్ cron ఎక్స్‌ప్రెషన్‌పై | రన్‌ల మధ్య కనీసం 5 నిమిషాలు ఉండాలి (సేవ తిరస్కరిస్తుంది `*/2 * * * *`); `time_zone` తప్పనిసరి (IANA లేదా Windows పేరు) |
| `timer` | UTC ఆఫ్‌సెట్‌తో కూడిన ISO 8601 సమయానికి ఒక్కసారి | ఒక్కసారి మాత్రమే; మళ్లీ పునరావృతం కాదు |
| `github_issue` | ఒక issue తెరిచినప్పుడు లేదా మూసినప్పుడు | GitHub కనెక్షన్, యజమాని, రిపాజిటరీ మరియు `issue_event` |
| `custom` (Teams) | కొత్త ఛానెల్ సందేశం వచ్చినప్పుడు | Teams కనెక్షన్ మరియు ఛానెల్ వివరాలు అవసరం |

### చర్య, ఇన్‌పుట్, గుర్తింపు

- చర్య `invoke_agent_responses_api` (Responses ప్రోటోకాల్) లేదా `invoke_agent_invocations_api`. కచ్చితంగా వీటిలో ఒక్కదానితో లక్ష్యాన్ని పేర్కొనండి: `agent_name` లేదా `agent_endpoint_id`. ప్రాంప్ట్ మరియు హోస్ట్ చేసిన ఏజెంట్‌లు పనిచేస్తాయి; వర్క్‌ఫ్లో ఏజెంట్‌లు పనిచేయవు.
- `input` అనేది ఏజెంట్‌కు అందుతుంది. ఈవెంట్ ట్రిగ్గర్‌లలో ఈవెంట్ పేలోడ్ దాని స్థానంలో వస్తుంది.
- డిఫాల్ట్‌గా రొటీన్ **ఏజెంట్ గుర్తింపుతో**. `authorization.identity: creator` దాన్ని మీ తరఫున నడుపుతుంది; అయితే మీరు రొటీన్‌ను సృష్టించేటప్పుడే దీన్ని సెట్ చేయవచ్చు.
- విఫలమైన డిస్పాచ్‌లను మళ్లీ ప్రయత్నిస్తారు (గరిష్ఠంగా 5 ప్రయత్నాలు). ఏజెంట్ తన పని పూర్తి చేసినప్పుడు కాదు; 2xx స్థితితో ఏజెంట్ ఎండ్‌పాయింట్ కాల్‌ను అంగీకరించినప్పుడు రన్ పూర్తయినట్లు గుర్తిస్తారు.

### YAML ఫైల్ లేదా కమాండ్ లైన్?

| ఉపయోగించండి | ఎప్పుడు |
|-----|------|
| ఒక YAML ఫైల్ (`--file`, లేదా `manage_routines.py create FILE`) | సమీక్షించగలిగేది, పునరావృతం చేయగలిగేది, సోర్స్ కంట్రోల్‌లో ఉంచగలిగేది |
| ఫ్లాగ్‌లు (`azd ai routine create --trigger ...`) | త్వరిత ప్రయోగం |

**సాధనాన్ని బట్టి ఫీల్డ్ పేర్లు మారుతాయి.** లోని ఫైళ్లు [`routines/`](../../../lesson-10-routines/routines) camelCase పేర్లను ఉపయోగిస్తాయి `azd` ఆశిస్తుంది (`cronExpression`, `timeZone`, `agentName`). `azd` తిరస్కరించింది snake_case లో `--file` మా పరీక్షలో. REST API మరియు Python SDK snake_case (`cron_expression`)ను ఉపయోగిస్తాయి, కాబట్టి `manage_routines.py` మీ కోసం మారుస్తుంది.

## 2. లక్ష్య ఏజెంట్‌ను సృష్టించండి

నమూనా ఏజెంట్‌లో సూచనలు మాత్రమే ఉంటాయి: కొన్ని గమనికలను మూడు బుల్లెట్‌ల స్టాండప్ డైజెస్ట్‌గా మారుస్తుంది. ఎండ్‌పాయింట్‌ను సెట్ చేసి, ఆపై దాన్ని సృష్టించండి.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. పంపకుండానే రొటీన్ ప్రివ్యూ చూడండి

`--dry-run` ఫైల్‌ను ధృవీకరిస్తుంది (కనిష్ఠ cron వ్యవధి, టైమ్ జోన్, ఒక ట్రిగ్గర్, ఒక ఏజెంట్ ఫీల్డ్) మరియు SDK బాడీని చూపిస్తుంది. ఏదీ సృష్టించబడదు.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ఇప్పటి నుంచి ఐదు నిమిషాల తర్వాత ఒక్కసారి నడపండి

`--run-in-minutes` ఫైల్‌లోని ప్లేస్‌హోల్డర్ తేదీని UTCలో “ఇప్పటి నుంచి N నిమిషాల తర్వాత” అనే తేదీతో భర్తీ చేస్తుంది.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

సృష్టించిన వెంటనే, `runs` ఒక రన్‌ను ఇప్పటికే చూపిస్తుంది, `Running` దశలో `queued`. సమయం గడిచిన తర్వాత మళ్లీ నడపండి: అది `Finished` / `completed`గా మారుతుంది, ఇందులో `attempt_source` `timer_delivery`, ఒక `response_id` మరియు ఒక `task_id`ఉంటాయి. మా పరీక్షలో రన్, ట్రిగ్గర్ సమయం తర్వాత సుమారు ఒక సెకనుకు ముగిసింది.

రొటీన్‌ను అవసరమైనప్పుడు ప్రారంభించండి `dispatch`; ఇన్‌పుట్ ఈ రన్‌కు మాత్రమే వర్తిస్తుంది:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. షెడ్యూల్ ప్రకారం నడిపి, ఆపై పాజ్ చేయండి

వారపు రోజుల రొటీన్‌ను సృష్టించి, జాబితా చేసి, ఆపై నిలిపి మళ్లీ ప్రారంభించండి. నిలిపివేసిన రొటీన్ ఎప్పుడూ ప్రారంభం కాదు.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

రెండు `*.disabled.yaml` ఫైళ్లు, వీటితో సృష్టించిన రొటీన్‌లను చూపిస్తాయి `enabled: false`: శుక్రవారం వారాంతపు సారాంశం, అలాగే `authorization.identity: creator`ను ఉపయోగించేది. അവి నిలిపివేసిన స్థితిలో సృష్టించి, `show`తో చదివి, అవసరమైనప్పుడే ప్రారంభించండి.

## 6. ఇదే పని `azd`

`azd` అదే ఫైళ్లను చదువుతుంది. ఈ ఆదేశాలకు ప్రాజెక్ట్ ఎండ్‌పాయింట్ అవసరం (`-p`, లేదా `azd ai project set`) మరియు సైన్ ఇన్ చేసిన `az` సెషన్ అవసరం. నెమ్మదైన మెషీన్‌లో, Azure CLI టోకెన్ క్యాష్ అయ్యేవరకు సైన్-ఇన్ లోపంతో మొదటి కాల్ విఫలం కావచ్చు; `az account get-access-token` ఒకసారి నడిపి మళ్లీ ప్రయత్నించండి.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

త్వరిత ప్రయోగాల కోసం ఫ్లాగ్‌లను ఉపయోగించండి, ఉదాహరణకు `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ట్రిగ్గర్ రకం, చర్య రకం, డిస్పాచ్ గుర్తింపును సృష్టించేటప్పుడే సెట్ చేయవచ్చు; `update` మిగతా వాటిని మారుస్తుంది. పూర్తి జాబితా కోసం `azd ai routine create --help` నడపండి.

## శుభ్రపరచడం

ముందుగా **రొటీన్‌లను, ఆపై ఏజెంట్‌ను తొలగించండి**. వదిలేసిన రొటీన్, ఉనికిలో లేని ఏజెంట్‌ను పిలుస్తూనే ఉంటుంది; లేదా ఏజెంట్ ఉంటే టోకెన్‌లను ఖర్చు చేస్తూనే ఉంటుంది. సృష్టించని పేర్లకు “not found” అనే సందేశమే వస్తుంది.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ఏజెంట్‌ను తొలగించే ముందు, మీకు సంబంధించినవి ఏవీ కనిపించకూడదు.

## ఆఫ్‌లైన్ భాగాలను పరీక్షించండి

రిపాజిటరీ రూట్ నుంచి: `python -m unittest discover -v -s tests -p test_routines.py`. దీనికి Azure యాక్సెస్ అవసరం లేదు.

## సమస్య పరిష్కారం

| లక్షణం | కారణం మరియు పరిష్కారం |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron వ్యవధి 5 నిమిషాల కంటే తక్కువ. దీన్ని ఉపయోగించండి `*/5` లేదా అంతకంటే ఎక్కువ వ్యవధి. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | మీరు `azd` సృష్టించే ఆదేశానికి ఒక snake_case ఫైల్ ఇచ్చారు. camelCase ఉపయోగించండి లేదా దీన్ని ఉపయోగించి సృష్టించండి `manage_routines.py`. |
| `azd` ఇది విఫలమవుతుంది `AzureDeveloperCLICredential: exit status 1` | నెమ్మదిగా ఉన్న `az` టోకెన్ పొందడం. దీన్ని `az account get-access-token` ఒకసారి నడిపి, మళ్లీ ప్రయత్నించండి. |
| `azd ai routine list` “No routines found” అని చూపిస్తుంది | సేవలో రొటీన్‌లు ఉన్నప్పటికీ 1.0.0లో ఇలా కనిపించింది. దీన్ని ఉపయోగించండి `python manage_routines.py list`. |
| ఒకసారి మాత్రమే నడిచే రొటీన్ ప్రారంభం కావడం లేదు | `at` గత సమయాన్ని సూచిస్తోంది, UTC ఆఫ్‌సెట్ లేదు లేదా రొటీన్ నిలిపివేయబడింది. |
| రన్‌లోని `response_id` | ను పొందేటప్పుడు 404 `runs` మా పరీక్షలో కనిపించింది; బదులుగా రన్ రికార్డ్‌ను దీని నుంచి చదవండి. |
| అనుమతి లోపం | ప్రాజెక్ట్‌లో మీకు Foundry User పాత్ర లేదా అంతకంటే ఉన్నత పాత్ర అవసరం. |

## తదుపరి దశలు

- రొటీన్ రన్‌లు, ఖర్చు, వైఫల్యాలను ఇక్కడ పర్యవేక్షించండి [పాఠం 12: ప్రొడక్షన్ పర్యవేక్షణ](../lesson-12-production-monitoring/README.md).
- ఏజెంట్-టు-ఏజెంట్ కాల్‌లతో ఇక్కడ పోల్చండి [పాఠం 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## మూలాలు

- [రొటీన్‌లతో ఏజెంట్‌లను నడపండి (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [హోస్ట్ చేసిన ఏజెంట్‌ల కోసం రిమైండర్ సాధనం (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->