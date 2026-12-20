# పాఠం 10: రొటీన్‌లతో షెడ్యూల్ లేదా ఈవెంట్‌పై ఏజెంట్‌లను అమలు చేయండి (ప్రివ్యూ)

> **ప్రివ్యూ.** Routines మరియు `azd ai routine` ఎక్స్‌టెన్షన్ ప్రివ్యూలో ఉన్నాయి, మారవచ్చు. ఈ పాఠాన్ని 10 డిసెంబర్ 2026న Microsoft Learn మరియు ప్రత్యక్ష సేవతో సరిపోల్చి తనిఖీ చేశాం (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ఇప్పటివరకు ప్రతి ఏజెంట్ రన్‌ను మీరే ప్రారంభించారు. ఒక **రొటీన్** ట్రిగ్గర్ వచ్చినప్పుడు మీ కోసం ఏజెంట్‌ను ప్రారంభించమని Microsoft Foundryకి చెబుతుంది: నిర్దిష్ట సమయంలో, cron షెడ్యూల్ ప్రకారం లేదా ఈవెంట్ వచ్చినప్పుడు. ఈ పాఠంలో మీరు చిన్న “స్టాండప్ డైజెస్ట్” ఏజెంట్‌ను రూపొందించి, ఒకసారి మాత్రమే అమలయ్యే రొటీన్‌తో మరియు cron రొటీన్‌తో నడిపి, రన్‌లను పరిశీలించి, అన్నింటినీ తొలగిస్తారు.

## ధృవీకరించినవి

| భాగం | స్థితి |
|------|--------|
| ఆఫ్‌లైన్ పరీక్షలు (`tests/test_routines.py`): YAML స్కీమా, కనీస cron వ్యవధి, సహాయక లాజిక్, README ఆదేశాలు, ఐడెంటిఫైయర్‌లు లేవు | స్థానికంగా విజయవంతం; ప్రతి pull requestలో CI వీటిని అమలు చేస్తుంది |
| Python SDKతో ఏజెంట్ మరియు రొటీన్‌లను సృష్టించడం; ఒకసారి మాత్రమే అమలయ్యే రొటీన్ మరియు `*/5` cron రొటీన్ రెండూ అమలై పూర్తయ్యాయి; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 డిసెంబర్ 2026న ప్రత్యక్షంగా అమలు చేశాం |
| `azd ai routine create --file`, `show`, `delete` | ప్రత్యక్షంగా అమలు చేసినప్పుడు. `list` రొటీన్‌లు ఉన్నప్పటికీ “No routines found” అని చూపించింది; SDKను ఉపయోగించండి `list` (చూడండి [ట్రబుల్‌షూటింగ్](#troubleshooting)) |
| రొటీన్ రన్‌కు ఏజెంట్ ఇచ్చిన సమాధానాన్ని చదవడం | **ధృవీకరించలేదు.** రన్ రికార్డ్‌లో `response_id`ఉంటుంది, కానీ మా పరీక్షలో Responses API నుంచి దాన్ని పొందడానికి ప్రయత్నించినప్పుడు 404 వచ్చింది |
| ఈవెంట్ ట్రిగ్గర్‌లు (`github_issue`Teams `custom`) | **అమలు చేయలేదు.** వాటికి GitHub లేదా Teams కనెక్షన్ అవసరం; Learn ఆధారంగా మాత్రమే వివరించబడ్డాయి |
| `azd ai routine update`, మరియు `create` తో `--trigger/--at/--time-zone` ఫ్లాగ్‌లు | **ప్రత్యక్షంగా అమలు చేయలేదు** |

## నేర్చుకునే లక్ష్యాలు

- రొటీన్ అంటే ఏమిటో, ఏమి కాదో వివరించండి.
- ట్రిగ్గర్‌ను ఎంచుకోండి (ఒకసారి, పునరావృతంగా, ఈవెంట్) మరియు దాని పరిమితులను పాటించండి.
- రొటీన్‌ను YAML ఫైల్‌గా రాయండి లేదా కమాండ్ లైన్ లేదా Python నుంచి సృష్టించండి.
- రన్ చరిత్రను చదవండి, రొటీన్‌ను పాజ్ చేయండి, అలాగే **దాన్ని తొలగించండి** అప్పుడు అది టోకెన్‌లను ఖర్చు చేయడం ఆపుతుంది.

## ముందస్తు అవసరాలు

- పాఠాలు 1–2 (ప్రాంప్ట్ ఏజెంట్) మరియు హోస్ట్ చేసిన సందర్భం కోసం, [పాఠం 4](../lesson-4-agentdeployment/README.md) మరియు [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry ప్రాజెక్ట్, దానిలో `gpt-5.1` డిప్లాయ్‌మెంట్ ఉండాలి; అది [మద్దతు ఉన్న ప్రాంతంలో](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North లేదా Norway East కాకుండా).
- ప్రాజెక్ట్‌లో **Foundry User** పాత్ర (లేదా అంతకంటే ఎక్కువ స్థాయి) ఉండాలి.
- Python 3.12+, Azure CLI (`az login`) మరియు Azure Developer CLI (`azd`) తో పాటు routines ఎక్స్‌టెన్షన్: `azd ext install azure.ai.routines`.

> **ఖర్చు.** మీరు దాన్ని తొలగించే వరకు రొటీన్ అమలవుతూనే ఉంటుంది; ప్రతి అమలూ మోడల్‌ను నడుపుతుంది. మీరు సృష్టించిన ప్రతి రొటీన్‌ను తొలగించండి. ఈ [శుభ్రపరచడం](#clean-up) విభాగాన్ని చివర్లో కాకుండా, ముందుగానే గుర్తుంచుకోండి.

## 1. రొటీన్ అంటే ఏమిటి

రొటీన్ అనేది నిల్వ చేసిన నియమం: **ఒక ట్రిగ్గర్** తో పాటు **ఒక చర్య**. ట్రిగ్గర్ వచ్చినప్పుడు, మీరు నిల్వ చేసిన ఇన్‌పుట్‌తో Foundry మీ ఏజెంట్‌ను పిలుస్తుంది. రొటీన్ అంటే ఇవి కావు:

| ఇది కాదు | ఎందుకు |
|-----------|-----|
| ఒక [A2A](../lesson-7-multi-agent-a2a/README.md) కాల్ | A2A అంటే మీరు వేచి ఉండగా ఒక ఏజెంట్ మరొక ఏజెంట్‌ను పిలవడం. రొటీన్‌కు పిలిచే వ్యక్తి ఉండరు: తర్వాత ప్లాట్‌ఫారమే పిలుస్తుంది. |
| మీ మెషీన్‌లోని CI జాబ్ లేదా cron | మీ ల్యాప్‌టాప్ ఆఫ్‌లో ఉన్నప్పటికీ, ఏజెంట్ గుర్తింపుతో ఇది Foundryలో అమలవుతుంది. |
| హోస్ట్ చేసిన ఏజెంట్‌దైన లూప్ | పిలిచినప్పుడు హోస్ట్ చేసిన ఏజెంట్ మీ కోడ్‌ను అమలు చేస్తుంది. దాన్ని *ఎప్పుడు* పిలవాలో రొటీన్ నిర్ణయిస్తుంది. హోస్ట్ చేసిన ఏజెంట్‌లకు మాత్రమే అందుబాటులో ఉన్న రిమైండర్ టూల్‌తో ఏజెంట్ తనకుతానే షెడ్యూల్ చేసుకోవచ్చు. |

### ట్రిగ్గర్‌లు

| ట్రిగ్గర్ `type` | ఎప్పుడు అమలవుతుంది | పరిమితులు |
|----------------|-------|--------|
| `schedule` | 5-ఫీల్డ్ cron ఎక్స్‌ప్రెషన్ ఆధారంగా | రన్‌ల మధ్య కనీసం 5 నిమిషాల వ్యవధి (సేవ తిరస్కరిస్తుంది `*/2 * * * *`); `time_zone` అవసరం (IANA లేదా Windows పేరు) |
| `timer` | UTC ఆఫ్‌సెట్‌తో కూడిన ISO 8601 సమయానికి ఒక్కసారి | ఒక్కసారి మాత్రమే; మళ్లీ పునరావృతం కాదు |
| `github_issue` | ఒక ఇష్యూ తెరిచినప్పుడు లేదా మూసినప్పుడు | GitHub కనెక్షన్, యజమాని, రిపాజిటరీ మరియు `issue_event` |
| `custom` (Teams) | కొత్త ఛానెల్ సందేశం వచ్చినప్పుడు | Teams కనెక్షన్ మరియు ఛానెల్ వివరాలు అవసరం |

### చర్య, ఇన్‌పుట్ మరియు గుర్తింపు

- చర్య `invoke_agent_responses_api` (Responses ప్రోటోకాల్) లేదా `invoke_agent_invocations_api`. లక్ష్యాన్ని వీటిలో ఖచ్చితంగా ఒక్కదానితో పేర్కొనండి: `agent_name` లేదా `agent_endpoint_id`. ప్రాంప్ట్ మరియు హోస్ట్ చేసిన ఏజెంట్‌లు పనిచేస్తాయి; వర్క్‌ఫ్లో ఏజెంట్‌లు పనిచేయవు.
- `input` ఏజెంట్ అందుకునేది ఇదే. ఈవెంట్ ట్రిగ్గర్‌ల కోసం, ఈవెంట్ పేలోడ్ దీని స్థానంలో వస్తుంది.
- డిఫాల్ట్‌గా రొటీన్ అమలయ్యేది **ఏజెంట్ గుర్తింపుతో**. `authorization.identity: creator` మిమ్మల్ని ఉపయోగించి అమలు చేస్తుంది; అయితే రొటీన్‌ను సృష్టించేటప్పుడే దీన్ని సెట్ చేయవచ్చు.
- విఫలమైన డిస్పాచ్‌లు మళ్లీ ప్రయత్నించబడతాయి (గరిష్ఠంగా 5 ప్రయత్నాలు). ఏజెంట్ తన పని పూర్తిచేసినప్పుడు కాదు, ఏజెంట్ ఎండ్‌పాయింట్ 2xx స్థితితో కాల్‌ను అంగీకరించినప్పుడు రన్ పూర్తయినట్లు గుర్తించబడుతుంది.

### YAML ఫైల్ లేదా కమాండ్ లైన్?

| ఉపయోగించండి | ఎప్పుడు |
|-----|------|
| YAML ఫైల్ (`--file`, లేదా `manage_routines.py create FILE`) | సమీక్షించగలిగేది, మళ్లీ ఉపయోగించగలిగేది, సోర్స్ కంట్రోల్‌లో ఉంచగలిగేది |
| ఫ్లాగ్‌లు (`azd ai routine create --trigger ...`) | త్వరిత ప్రయోగం |

**టూల్‌ను బట్టి ఫీల్డ్ పేర్లు మారుతాయి.** లోని ఫైళ్లు [`routines/`](../../../lesson-10-routines/routines) camelCase పేర్లను ఉపయోగిస్తాయి `azd` ఆశిస్తుంది (`cronExpression`, `timeZone`, `agentName`). `azd` తిరస్కరించబడింది snake_case లో `--file` మా పరీక్షలో. REST API మరియు Python SDK snake_case (`cron_expression`)ను ఉపయోగిస్తాయి, కాబట్టి `manage_routines.py` మీ కోసం మారుస్తుంది.

## 2. లక్ష్య ఏజెంట్‌ను సృష్టించండి

నమూనా ఏజెంట్‌లో సూచనలు మాత్రమే ఉంటాయి: కొన్ని నోట్లను మూడు బుల్లెట్‌ల స్టాండప్ డైజెస్ట్‌గా మారుస్తుంది. ఎండ్‌పాయింట్‌ను సెట్ చేసి, ఆపై దాన్ని సృష్టించండి.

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

## 3. పంపకుండా రొటీన్ ప్రివ్యూ చూడండి

`--dry-run` ఫైల్‌ను ధృవీకరిస్తుంది (కనీస cron వ్యవధి, టైమ్ జోన్, ఒక ట్రిగ్గర్, ఒక ఏజెంట్ ఫీల్డ్) మరియు SDK బాడీని ప్రింట్ చేస్తుంది. ఏదీ సృష్టించబడదు.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ఇప్పటి నుంచి ఐదు నిమిషాలకు ఒకసారి అమలు చేయండి

`--run-in-minutes` ఫైల్‌లోని ప్లేస్‌హోల్డర్ తేదీని UTCలో “ఇప్పటి నుంచి N నిమిషాలకు” అని మారుస్తుంది.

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

సృష్టించిన వెంటనే, `runs` ఇప్పటికే ఒక రన్‌ను చూపిస్తుంది, `Running` ఈ దశలో `queued`. సమయం గడిచిన తర్వాత మళ్లీ అమలు చేయండి: అది `Finished` / `completed`గా మారుతుంది, ఇందులో `attempt_source` `timer_delivery`ఒక `response_id` మరియు ఒక `task_id`ఉంటాయి. మా పరీక్షలో ట్రిగ్గర్ సమయం తర్వాత సుమారు ఒక సెకనుకు రన్ ముగిసింది.

రొటీన్‌ను అవసరమైనప్పుడు అమలు చేయండి: `dispatch`; ఇన్‌పుట్ ఈ రన్‌కు మాత్రమే వర్తిస్తుంది:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. షెడ్యూల్ ప్రకారం అమలు చేసి, ఆపై పాజ్ చేయండి

వారపు రోజుల రొటీన్‌ను సృష్టించి, జాబితా చేసి, ఆపై డిసేబుల్ చేసి మళ్లీ ఎనేబుల్ చేయండి. డిసేబుల్ చేసిన రొటీన్ ఎప్పటికీ అమలుకాదు.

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

రెండు `*.disabled.yaml` ఫైళ్లు, వీటితో సృష్టించిన రొటీన్‌లను చూపిస్తాయి: `enabled: false`: శుక్రవారం వారాంతపు సారాంశం, అలాగే దీన్ని ఉపయోగించేది `authorization.identity: creator`. వాటిని డిసేబుల్ చేసిన స్థితిలో సృష్టించి, `show`తో చదివి, మీరు ఉద్దేశించినప్పుడే ఎనేబుల్ చేయండి.

## 6. ఇదే విధంగా `azd`

`azd` అదే ఫైళ్లను చదువుతుంది. ఈ ఆదేశాలకు ప్రాజెక్ట్ ఎండ్‌పాయింట్ అవసరం (`-p`, లేదా `azd ai project set`) సైన్ ఇన్ చేసిన సెషన్ అవసరం. నెమ్మదైన మెషీన్‌లో Azure CLI టోకెన్ క్యాష్ అయ్యేవరకు సైన్-ఇన్ లోపంతో మొదటి కాల్ విఫలమవవచ్చు; `az` ఒక్కసారి అమలు చేసి, మళ్లీ ప్రయత్నించండి. `az account get-access-token` త్వరిత ప్రయోగాల కోసం ఫ్లాగ్‌లు ఉపయోగపడతాయి; ఉదాహరణకు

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

. ట్రిగ్గర్ రకం, చర్య రకం మరియు డిస్పాచ్ గుర్తింపును సృష్టించే సమయంలో మాత్రమే సెట్ చేయవచ్చు; `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`మిగతావాటిని మారుస్తుంది. పూర్తి జాబితా కోసం `update` ను అమలు చేయండి. `azd ai routine create --help` శుభ్రపరచడం

## ముందుగా రొటీన్‌లను, ఆపై ఏజెంట్‌ను

తొలగించండి **వెనుక మిగిలిన రొటీన్ ఉనికిలో లేని ఏజెంట్‌ను పిలుస్తూనే ఉంటుంది; ఏజెంట్ ఉంటే టోకెన్‌లను ఖర్చు చేస్తూనే ఉంటుంది. Сృష్టించപ്പെടாத പേര్లకు “not found” అని మాత్రమే చూపిస్తుంది.**. ఏజెంట్‌ను తొలగಿಸುವதற்கு முன், உங்களுடைய எதுவும் లేదని చూపించాలి.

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

`list` ఆఫ్‌లైన్ భాగాలను పరీక్షించండి

## రిపాజిటరీ రూట్ నుంచి:

. దీనికి Azure యాక్సెస్ అవసరం లేదు. `python -m unittest discover -v -s tests -p test_routines.py`ట్రబుల్‌షూటింగ్

## లక్షణం

| కారణం మరియు పరిష్కారం | 5 నిమిషాల కంటే తక్కువ cron వ్యవధి. ఉపయోగించండి |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | లేదా అంతకంటే ఎక్కువ వ్యవధి. `*/5` మీరు |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | సృష్టించే ఆదేశానికి `azd` ఫైల్ ఇచ్చారు. camelCase ఉపయోగించండి లేదా దీన్ని సృష్టించడానికి snake_case ఉపయోగించండి `manage_routines.py`. |
| `azd` ఇలా విఫలమవుతుంది: `AzureDeveloperCLICredential: exit status 1` | నెమ్మదిగా ఉన్న `az` టోకెన్ పొందడం. `az account get-access-token` ఒక్కసారి అమలు చేసి, ఆపై మళ్లీ ప్రయత్నించండి. |
| `azd ai routine list` “No routines found” అని చూపిస్తుంది | సేవలో రొటీన్‌లు ఉన్నప్పటికీ 1.0.0లో ఇలా కనిపించింది. ఉపయోగించండి `python manage_routines.py list`. |
| ఒకసారి మాత్రమే అమలయ్యే రొటీన్ ఎప్పటికీ అమలుకాదు | `at` గత సమయం, UTC ఆఫ్‌సెట్ లేని సమయం లేదా డిసేబుల్ చేసిన రొటీన్ అయి ఉండవచ్చు. |
| రన్‌ను పొందేటప్పుడు 404 `response_id` | మా పరీక్షలో ఇది కనిపించింది; బదులుగా రన్ రికార్డ్‌ను చదవండి `runs` . |
| అనుమతి లోపం | ప్రాజెక్ట్‌లో మీకు Foundry User లేదా అంతకంటే ఎక్కువ స్థాయి అవసరం. |

## తదుపరి దశలు

- రొటీన్ రన్‌లు, ఖర్చు మరియు వైఫల్యాలను ఇక్కడ చూడండి: [పాఠం 12: ప్రొడక్షన్ మానిటరింగ్](../lesson-12-production-monitoring/README.md).
- ఏజెంట్-టు-ఏజెంట్ కాల్‌లతో ఇక్కడ పోల్చండి: [పాఠం 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## మూలాలు

- [Routinesతో ఏజెంట్‌లను అమలు చేయండి (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [హోస్ట్ చేసిన ఏజెంట్‌ల కోసం రిమైండర్ టూల్ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->