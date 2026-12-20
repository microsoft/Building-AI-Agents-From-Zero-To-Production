# పాఠం 14: Foundry ఏజెంట్ల కోసం దీర్ఘకాలిక మెమరీ మరియు తిరిగి ఉపయోగించగల నైపుణ్యాలు (ప్రివ్యూ)

> **స్థితి: ప్రివ్యూ. 10 డిసెంబర్ 2026న Learnలో పరిశీలించబడింది.** మెమరీ స్టోర్‌లు, మెమరీ శోధన సాధనం, Foundry
> స్కిల్స్ మరియు Microsoft Copilot హార్నెస్ అన్నీ ప్రివ్యూ ఫీచర్లు. పేర్లు, పరిమితులు, ప్రాంతాలు
> మారవచ్చు. చూడండి [Microsoft Azure ప్రివ్యూల కోసం అనుబంధ వినియోగ నిబంధనలు](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## మీరు ఏమి నేర్చుకుంటారు

- ఒక **మెమరీ స్టోర్** సంభాషణల మధ్య వినియోగదారు గురించిన వాస్తవాలను ఎలా నిల్వ చేస్తుంది, అలాగే అది
  లోని సంభాషణ నిల్వకు ఎలా భిన్నంగా ఉంటుంది [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
- ప్రతి వినియోగదారుకు మెమరీని ఎలా పరిధి నిర్దేశించాలి, మెమరీ శోధన సాధనంతో దాన్ని ఏజెంట్‌కు ఎలా జోడించాలి, అలాగే
  వినియోగదారుడి మెమరీలను ఎలా తొలగించాలి.
- ఒక **స్కిల్** (వెర్షన్ చేయబడిన `SKILL.md` ప్యాకేజీ)ని ఎలా సృష్టించాలి, వెర్షన్ 2ను ఎలా ప్రచురించాలి, అలాగే పిన్ చేసిన
  వెర్షన్‌ను ఏజెంట్‌కు ఎలా జోడించాలి.
- మీరు నిర్వహించిన సాధనాలు మరియు MCP సర్వర్‌లతో స్కిల్స్ ఎలా భిన్నంగా ఉంటాయో [పాఠం 6](../lesson-6-toolbox/README.md).

## ముందస్తు అవసరాలు

| అవసరం | వివరాలు |
|------|--------|
| Foundry ప్రాజెక్ట్ | మెమరీకి మద్దతు ఇచ్చే ప్రాంతంలోని Microsoft Foundry ప్రాజెక్ట్ (మరియు స్కిల్ జోడింపు దశ కోసం Copilot హార్నెస్)లోని Learn పేజీలను చూడండి [మూలాలు](#sources). |
| పాత్ర | ప్రాజెక్ట్‌లో Foundry User |
| చాట్ మోడల్ | ఒక `gpt-5.1` డిప్లాయ్‌మెంట్ (`FOUNDRY_MODEL`) |
| ఎంబెడ్డింగ్ మోడల్ | అదే ప్రాజెక్ట్‌లో ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్ (`MEMORY_EMBEDDING_MODEL`)ఉదాహరణ `text-embedding-3-small`ను ఎంచుకునే ముందు మోడల్ రిటైర్మెంట్ షెడ్యూల్‌ను చూడండి. |
| సాధనాలు | Python 3.12+, Azure CLIకి సైన్ ఇన్ చేసి ఉండాలి (`az login`), `azd` 1.40.2 లేదా తదుపరి వెర్షన్, అలాగే `azure.ai.skills` 1.0.1 ఎక్స్‌టెన్షన్ |
| ప్యాకేజీలు | `pip install -r requirements.txt` (ఉపయోగిస్తుంది `azure-ai-projects` 2.11.0) |
| ఖర్చు | ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్, మోడల్ కాల్‌లు, మెమరీ ఎక్స్‌ట్రాక్షన్‌కు బిల్లింగ్ అవుతుంది. సామర్థ్యాన్ని తక్కువగా ఉంచి, చివర్లో వనరులను తొలగించండి. |

## 1. భావనలు

### మెమరీ మరియు సంభాషణ చరిత్ర మధ్య తేడా

| | సంభాషణ నిల్వ (పాఠం 5) | మెమరీ స్టోర్ (ఈ పాఠం, ప్రివ్యూ) | మీరే నిల్వ చేసే చరిత్ర |
|---|---|---|---|
| నిల్వ చేసేవి | ఒక సంభాషణలోని ప్రతి టర్న్ | సారాంశీకరించిన వినియోగదారు వాస్తవాలు, సారాంశాలు, నేర్చుకున్న సూచనలు | మీరు రూపొందించేవి |
| కాలపరిమితి | ఒక సంభాషణ | సంభాషణల మధ్య, ఒక `scope` | దాన్ని మీరు తొలగించే వరకు |
| ఎక్స్‌ట్రాక్షన్ | ఏదీ లేదు (మళ్లీ ప్లే చేయడం) | చాట్ మోడల్ స్వయంగా చేస్తుంది, ఆపై శోధన కోసం ఎంబెడ్ చేస్తుంది | మీరే రాస్తారు |
| అవసరమైనవి | సంభాషణ ID | చాట్ మోడల్, ఎంబెడ్డింగ్ మోడల్, ప్రతి వినియోగదారుకు ఒక పరిధి | డేటాబేస్ మరియు తిరిగి పొందే కోడ్ |
| తొలగింపు | సంభాషణను తొలగించండి | `delete_scope` ఒక వినియోగదారుకు చెందినదాన్ని లేదా స్టోర్‌ను తొలగించండి | మీ కోడ్ |

ఏజెంట్ *నేర్చుకున్న* వ్యక్తి గురించిన వాస్తవాల కోసం మెమరీని ఉపయోగించండి. ఎంపిక చేసిన
కంపెనీ పరిజ్ఞానం కోసం Foundry IQ లేదా AI Searchను, వినియోగదారుడి స్వంత పత్రాల కోసం ఫైల్ శోధనను ఉపయోగించండి.

### స్కిల్స్, సాధనాలు, MCP మధ్య తేడా

| | సాధనం లేదా MCP సర్వర్ ([పాఠం 6](../lesson-6-toolbox/README.md)) | స్కిల్ (ఈ పాఠం, ప్రివ్యూ) |
|---|---|---|
| ఇది ఏమిటి | కాల్ చేయగల ఎండ్‌పాయింట్; అది *చేస్తుంది* ఏదో ఒక పని | ఒక ఫోల్డర్; అందులో `SKILL.md` మోడల్‌కు *ఎలా* ఏదైనా చేయాలో చెబుతుంది |
| వెర్షన్ నిర్వహణ | టూల్‌బాక్స్ వెర్షన్‌లు | మార్చలేని స్కిల్ వెర్షన్‌లు, మార్చగల డిఫాల్ట్ |
| కోడ్‌ను అమలు చేస్తుంది | అవును, సర్వర్‌లో | లేదు, ఇవి సూచనలు (అదనపు రిఫరెన్స్ ఫైళ్లతో పాటు) |

Microsoft Copilot హార్నెస్‌ను ఉపయోగించే ప్రాంప్ట్ ఏజెంట్‌పై స్కిల్‌ను పిన్ చేయవచ్చు (ప్రివ్యూ); దీనికి జోడించవచ్చు
టూల్‌బాక్స్‌కు, లేదా ఏజెంట్ ప్రాజెక్ట్‌లోకి డౌన్‌లోడ్ చేసుకోవచ్చు.

## 2. మెమరీ

### ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్‌ను సృష్టించండి

మెమరీ స్టోర్‌కు ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్ అవసరం. మీ Foundry ఖాతాలో ఒకదాన్ని సృష్టించండి (డిప్లాయ్‌మెంట్‌లు ఉండేది
సబ్‌స్క్రిప్షన్‌లో కాదు, ఖాతాలో). ఈ పాఠానికి సామర్థ్యం 1 సరిపోతుంది. ఒకవేళ `Standard` అందుబాటులో లేకపోతే
మీ ప్రాంతంలో, ఉపయోగించండి `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### పర్యావరణాన్ని సెటప్ చేయండి

కాపీ చేయండి `.env.example`, విలువలు పూరించి, ఎక్స్‌పోర్ట్ చేయండి. ఒక సెషన్‌కు ఉదాహరణ:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### స్టోర్, ఏజెంట్‌ను సృష్టించి, డెమోను అమలు చేయండి

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` మెమరీ స్టోర్‌ను సృష్టిస్తుంది (`MemoryStoreDefaultDefinition` మీ చాట్ మరియు ఎంబెడ్డింగ్ మోడల్‌లతో,
వినియోగదారు ప్రొఫైల్, చాట్ సారాంశం ప్రారంభించబడి) మరియు ప్రాంప్ట్ ఏజెంట్‌తో `MemorySearchPreviewTool`. సాధనం యొక్క
పరిధి `{{$userId}}`; ప్రతి కాల్‌లో మీరు పంపే `x-memory-user-id` హెడర్ నుంచి దాన్ని Foundry నింపుతుంది.

`demo` మూడు సంభాషణలను అమలు చేస్తుంది:

1. ఆలిస్ తాను శాకాహారి అని, డార్క్ రోస్ట్ కాఫీ ఇష్టమని, Pythonలో పనిచేస్తానని చెబుతుంది.
2. స్క్రిప్ట్ వేచి ఉంటుంది **ఒకసారి** (డిఫాల్ట్‌గా 70 సెకన్లు) ఎందుకంటే ఎక్స్‌ట్రాక్షన్ అసింక్రోనస్‌గా జరుగుతుంది, అలాగే
   `update_delay`.
3. ఆలిస్ కోసం పూర్తిగా కొత్త సంభాషణలో, ఏమి ఆర్డర్ చేయాలో అడుగుతారు. ఏజెంట్ ఆమె వివరాలను గుర్తు చేసుకుంటుంది.
4. బాబ్ కోసం కొత్త సంభాషణలో అదే ప్రశ్న అడుగుతారు. అతని గురించి ఏజెంట్‌కు ఏమీ తెలియదు.

గమనించిన అవుట్‌పుట్ (సంక్షిప్తం):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### వినియోగదారుడి మెమరీలను పరిశీలించి తొలగించండి

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

ఐదు అంశాల్లో ప్రొఫైల్ వాస్తవాలు, చాట్ సారాంశం, రెండు *కార్యవిధాన* అంశాలు ఉన్నాయి (నేర్చుకున్న
సూచనలు). కార్యవిధాన మెమరీ డిఫాల్ట్‌గా ఆన్‌లో ఉంటుంది; కాబట్టి మీరు నమోదు చేసిన వాస్తవాలకంటే ఎక్కువ ఉండవచ్చు.

### గోప్యత మరియు భద్రత

- మెమరీ స్టోర్‌లలో వ్యక్తిగత డేటా ఉంటుంది. ఏమి నిల్వ చేస్తారో వినియోగదారులకు తెలియజేసి, దాన్ని తొలగించే మార్గాన్ని అందించండి
  (`delete_scope` ప్రతి వినియోగదారుకు; స్టోర్‌ను తొలగిస్తే తిరిగి పొందలేరు).
- ఉపయోగించండి `user_profile_details` సున్నితమైన డేటాను మినహాయించడానికి, అలాగే `default_ttl_seconds` (సృష్టించే సమయంలో సెట్ చేయబడే)
  స్వయంచాలక గడువు ముగింపు కోసం.
- ప్రాంప్ట్ ఇంజెక్షన్ ద్వారా మెమరీలో విషపూరిత సమాచారం చేరవచ్చు. Content Safetyను ఉపయోగించి, దురుద్దేశపూర్వక ఇన్‌పుట్‌లతో పరీక్షించండి.
- పరిమితులు: ప్రతి స్టోర్‌కు 100 స్కోప్‌లు, ప్రతి స్కోప్‌కు 10,000 మెమరీలు. VNetతో మద్దతు లేదు.

## 3. స్కిల్స్

ఈ ఫోల్డర్‌లోని రెండు స్కిల్ వెర్షన్‌లు `skills/dev-onboarding/v1` మరియు `v2`. వెర్షన్ 2లో
తప్పనిసరి భద్రతా శిక్షణ దశను జోడిస్తుంది. ప్రతి ఫోల్డర్‌లో `SKILL.md` ఉండే `name` మరియు `description` ఫ్రంట్
మ్యాటర్ (రెండూ కోట్‌లు లేకుండా ఉండాలి; పేరు చిన్న అక్షరాలు, అంకెలు, హైఫన్‌లతో ఉండాలి, గరిష్ఠంగా 64 అక్షరాలు).

### azdతో

కమాండ్ గ్రూప్ `azd ai skill` (ఏకవచనంలో ఉంటుంది). ఫ్రంట్‌మ్యాటర్‌లోని `name` స్కిల్ పేరుతో సరిపోలాలి;
ಆದ್ದರಿಂದ, ನೀವು సృష్టించే స్కిల్‌కు సరిపోయే `name` ఉన్న ఫోల్డర్ కాపీని ఉపయోగించండి.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ఇప్పటికే ఉన్న వెర్షన్‌ను ఎప్పుడూ మార్చదు; తదుపరి వెర్షన్‌ను సృష్టిస్తుంది. `--set-default-version` దీన్ని తరలిస్తుంది
రోల్‌బ్యాక్ కోసం డిఫాల్ట్‌ను.

### SDKతో

`manage_skill.py` ఉపయోగిస్తుంది `project.beta.skills`. ఇది ఫోల్డర్‌ను జిప్ చేస్తుంది (దీనితో `SKILL.md` ఆర్కైవ్
రూట్‌లో), పేరును తనిఖీ చేసి, అప్‌లోడ్ చేస్తుంది.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

వెర్షన్‌ను అప్‌లోడ్ చేయడం వల్ల అది డిఫాల్ట్ కూడా అయింది; కాబట్టి రోల్‌బ్యాక్ చేయాలనుకున్నప్పుడు అమలు చేయండి `default` .

### ఏజెంట్‌కు జోడించి అడగండి

జోడించడానికి Microsoft Copilot హార్నెస్‌కు మద్దతు ఇచ్చే ప్రాంతం, ప్రాజెక్ట్ అవసరం (ప్రివ్యూ). ఏజెంట్ డిఫాల్ట్ మారినప్పుడు దాని వెర్షన్ మారకుండా ఉండేందుకు ఒక
వెర్షన్‌ను పిన్ చేయండి:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

వెర్షన్ 2 భద్రతా దశతో సహా, స్కిల్ చెక్‌లిస్ట్‌ను అనుసరించి సమాధానం ఇచ్చింది. హార్నెస్ ఏజెంట్‌లను
వాటి స్వంత ఏజెంట్ ఎండ్‌పాయింట్ ద్వారానే చేరుకోవచ్చు; ప్రతి కాల్‌కు సంభాషణ అవసరం. దీన్ని
`ask` నిర్వహిస్తుంది.

## 4. శుభ్రపరచడం

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents APIతో స్కిల్ ఏజెంట్‌ను తొలగించండి (`force`), ఆపై ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్‌ను తొలగించండి:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## సమస్య పరిష్కారం

| లక్షణం | పరిష్కారం |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ఉపయోగించండి `--sku-name GlobalStandard`. |
| ఆలిస్ రెండో సెషన్‌లో గత విషయాలు గుర్తుకు రావడం లేదు | ఎక్స్‌ట్రాక్షన్ అసింక్రోనస్‌గా జరుగుతుంది. దీన్నికంటే ఎక్కువసేపు వేచి ఉండండి `MEMORY_UPDATE_DELAY`, లేదా పెంచండి `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ప్రామాణీకరణ లోపంతో విఫలమవుతోంది | azd తనదైన సైన్-ఇన్‌ను ఉపయోగిస్తుంది: దీన్ని అమలు చేయండి `azd auth login`. SDK స్క్రిప్ట్ ఉపయోగించేది `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ఉపయోగించండి `get_openai_client(agent_name=...)` గా `manage_skill.py ask` చేస్తుంది. |
| `conversation parameter is required` | ముందుగా సంభాషణను సృష్టించి, దాని IDని పంపండి. |
| స్కిల్ అప్‌లోడ్ తిరస్కరించబడింది | కోట్‌లు లేని `name` మరియు `description`, పేరు స్కిల్ పేరుతో సరిపోవాలి, ఫైళ్లు గరిష్ఠంగా 512 ఉండాలి. |

## ఏమి ధృవీకరించబడింది

**ప్రత్యక్షంగా (10 డిసెంబర్ 2026, తాత్కాలిక ప్రాజెక్ట్, North Central US):** ఎంబెడ్డింగ్ డిప్లాయ్‌మెంట్‌ను సృష్టించడం,
మెమరీ స్టోర్, ఏజెంట్; ఒక వినియోగదారుకు సంభాషణల మధ్య గుర్తింపు, మరొకరికి వేరుగా ఉంచడం;
`search_memories`, `delete_scope`స్టోర్, ఏజెంట్ తొలగింపు; SDK స్కిల్ సృష్టి, రెండో వెర్షన్, జాబితా,
వెర్షన్‌లు, డిఫాల్ట్ మార్పు, Copilot హార్నెస్ ఏజెంట్‌కు జోడింపు, ఒక `ask`, మరియు తొలగింపు; ఎంబెడ్డింగ్
డిప్లాయ్‌మెంట్ తొలగింపు.

**ప్రత్యక్షంగా ధృవీకరించనివి:** ఆ `azd ai skill` కమాండ్‌లు (పరీక్షా
పరిసరంలో azd ప్రామాణీకరణ విఫలమైంది; అందువల్ల CLI సహాయాన్ని మాత్రమే ఆధారంగా తీసుకుని ఆఫ్‌లైన్‌లో తనిఖీ చేశాం), `azd ai skill download`, అలాగే
టూల్‌బాక్స్‌కు స్కిల్‌ను జోడించడం.

**ఆఫ్‌లైన్:** `tests/test_memory_and_skills.py` స్కిల్ ఫ్రంట్‌మ్యాటర్, వెర్షన్‌లు, README
కమాండ్‌లు, నమూనా సహాయకాలను నెట్‌వర్క్ లేకుండా తనిఖీ చేస్తుంది.

## మూలాలు

- [Foundry Agent Serviceలో మెమరీ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [మెమరీని సృష్టించడం, ఉపయోగించడం](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [స్కిల్స్](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot హార్నెస్‌తో సాధనాలు, స్కిల్స్ ఉపయోగించడం](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [మోడల్ రిటైర్మెంట్ షెడ్యూల్](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ఫార్మాట్](https://agentskills.io)

## తదుపరి దశలు

తిరిగి వెళ్లండి [పాఠం 5](../lesson-5-hosted-agents-production/README.md) సంభాషణ నిల్వ కోసం, లేదా
వెళ్లండి [పాఠం 6](../lesson-6-toolbox/README.md) సాధనాలను నిర్వహించి, టూల్‌బాక్స్‌కు స్కిల్స్‌ను జోడించడానికి.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->