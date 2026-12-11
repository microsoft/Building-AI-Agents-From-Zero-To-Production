# పాఠం 14: Foundry ఏజెంట్ల కోసం దీర్ఘకాలిక మెమరీ మరియు పునర్వినియోగ నైపుణ్యాలు (ప్రివ్యూ)

> **స్థితి: ప్రివ్యూ. 10 December 2026న Learnలో తనిఖీ చేయబడింది.** మెమరీ స్టోర్లు, మెమరీ శోధన సాధనం, Foundry
> నైపుణ్యాలు మరియు Microsoft Copilot హార్నెస్ అన్నీ ప్రివ్యూ ఫీచర్లు. పేర్లు, పరిమితులు, ప్రాంతాలు
> మారవచ్చు. చూడండి [Microsoft Azure ప్రివ్యూల కోసం అనుబంధ వినియోగ నిబంధనలు](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## మీరు ఏమి నేర్చుకుంటారు

- ఎలా ఒక **మెమరీ స్టోర్** సంభాషణల మధ్య వినియోగదారు గురించిన వాస్తవాలను ఉంచుతుంది, అలాగే అది
  లోని సంభాషణ నిల్వకు ఎలా భిన్నంగా ఉంటుందో [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
- ప్రతి వినియోగదారుకు మెమరీని ఎలా పరిమితం చేయాలి, మెమరీ శోధన సాధనంతో ఏజెంట్‌కు ఎలా జోడించాలి, అలాగే
  వినియోగదారు మెమరీలను ఎలా తొలగించాలి.
- ఎలా ఒక **నైపుణ్యాన్ని** (సంస్కరణలతో కూడిన `SKILL.md` ప్యాకేజీని)సృష్టించి, సంస్కరణ 2ను ప్రచురించి, స్థిరంగా ఎంచుకున్న
  సంస్కరణను ఏజెంట్‌కు జోడించాలి.
- నైపుణ్యాలు మీరు నియంత్రించిన సాధనాలు మరియు MCP సర్వర్లకు ఎలా భిన్నంగా ఉంటాయో [పాఠం 6](../lesson-6-toolbox/README.md).

## ముందస్తు అవసరాలు

| అవసరం | వివరాలు |
|------|--------|
| Foundry ప్రాజెక్ట్ | మెమరీకి మద్దతిచ్చే ప్రాంతంలోని Microsoft Foundry ప్రాజెక్ట్ (మరియు నైపుణ్యాన్ని జోడించే దశ కోసం Copilot హార్నెస్)కోసం Learn పేజీలను తనిఖీ చేయండి [మూలాలు](#sources). |
| పాత్ర | ప్రాజెక్ట్‌లో Foundry User |
| చాట్ మోడల్ | ఒక `gpt-5.1` డిప్లాయ్‌మెంట్ (`FOUNDRY_MODEL`) |
| ఎంబెడింగ్ మోడల్ | అదే ప్రాజెక్ట్‌లో ఎంబెడింగ్ డిప్లాయ్‌మెంట్ (`MEMORY_EMBEDDING_MODEL`)అని Learn ఉదాహరణలో ఉంది `text-embedding-3-small`. ఎంచుకునే ముందు మోడల్ ఉపసంహరణ షెడ్యూల్‌ను తనిఖీ చేయండి. |
| సాధనాలు | Python 3.12+, Azure CLIలో సైన్ ఇన్ చేసి ఉండాలి (`az login`), `azd` 1.40.2 లేదా తదుపరిది, దీనితో `azure.ai.skills` 1.0.1 ఎక్స్‌టెన్షన్ |
| ప్యాకేజీలు | `pip install -r requirements.txt` (ఉపయోగిస్తుంది `azure-ai-projects` 2.11.0) |
| ఖర్చు | ఎంబెడింగ్ డిప్లాయ్‌మెంట్, మోడల్ కాల్స్, మెమరీ వెలికితీతకు బిల్ చేయబడుతుంది. సామర్థ్యాన్ని తక్కువగా ఉంచి, చివర్లో వనరులను శుభ్రం చేయండి. |

## 1. భావనలు

### మెమరీ మరియు సంభాషణ చరిత్ర మధ్య తేడా

| | సంభాషణ నిల్వ (పాఠం 5) | మెమరీ స్టోర్ (ఈ పాఠం, ప్రివ్యూ) | మీరు స్వయంగా నిల్వ చేసే చరిత్ర |
|---|---|---|---|
| నిల్వ చేసేవి | ఒక సంభాషణలోని ప్రతి మార్పిడి | సారాంశీకరించిన వినియోగదారు వాస్తవాలు, సారాంశాలు, నేర్చుకున్న సూచనలు | మీరు రూపొందించేదేదైనా |
| నిల్వ వ్యవధి | ఒక సంభాషణ | సంభాషణల మధ్య, ఒక `scope` | ద్వారా కీ చేయబడుతుంది; మీరు తొలగించే వరకు |
| వెలికితీత | ఏదీ లేదు (మళ్లీ ప్లే చేయడం) | చాట్ మోడల్ స్వయంచాలకంగా చేస్తుంది, ఆపై శోధన కోసం ఎంబెడ్ చేస్తుంది | మీరు వ్రాస్తారు |
| కావాల్సినవి | సంభాషణ ID | చాట్ మోడల్, ఎంబెడింగ్ మోడల్, ప్రతి వినియోగదారుకు ఒక పరిధి | డేటాబేస్ మరియు తిరిగి పొందే కోడ్ |
| తొలగింపు | సంభాషణను తొలగించండి | `delete_scope` ఒక వినియోగదారు కోసం, లేదా స్టోర్‌ను తొలగించండి | మీ కోడ్ |

ఏజెంట్ *నేర్చుకున్న* వ్యక్తి గురించిన వాస్తవాల కోసం మెమరీని ఉపయోగించండి. క్యూరేట్ చేసిన
కంపెనీ పరిజ్ఞానానికి Foundry IQ లేదా AI Searchను, వినియోగదారు స్వంత పత్రాల కోసం ఫైల్ శోధనను ఉపయోగించండి.

### నైపుణ్యాలు, సాధనాలు, MCP మధ్య తేడా

| | సాధనం లేదా MCP సర్వర్ ([పాఠం 6](../lesson-6-toolbox/README.md)) | నైపుణ్యం (ఈ పాఠం, ప్రివ్యూ) |
|---|---|---|
| అది ఏమిటి | పిలవగల ఎండ్‌పాయింట్; అది *చేస్తుంది* ఏదో ఒక పని | ఒక `SKILL.md` మోడల్‌కు చెప్పే ఫోల్డర్ *ఎలా* ఏదో ఒక పని చేయాలో |
| సంస్కరణల నిర్వహణ | టూల్‌బాక్స్ సంస్కరణలు | మార్చలేని నైపుణ్య సంస్కరణలు, అలాగే మార్చగల డిఫాల్ట్ |
| కోడ్‌ను అమలు చేస్తుంది | అవును, సర్వర్‌లో | కాదు, ఇవి సూచనలు (మరియు ఐచ్ఛిక సూచన ఫైళ్లు) |

Microsoft Copilot హార్నెస్‌ను ఉపయోగించే ప్రాంప్ట్ ఏజెంట్‌లో నైపుణ్యాన్ని స్థిరంగా ఎంచుకోవచ్చు (ప్రివ్యూ)కు జోడించవచ్చు
టూల్‌బాక్స్‌కు, లేదా ఏజెంట్ ప్రాజెక్ట్‌లోకి డౌన్‌లోడ్ చేసుకోవచ్చు.

## 2. మెమరీ

### ఎంబెడింగ్ డిప్లాయ్‌మెంట్‌ను సృష్టించండి

మెమరీ స్టోర్‌కు ఎంబెడింగ్ డిప్లాయ్‌మెంట్ అవసరం. మీ Foundry ఖాతాలో ఒకదాన్ని సృష్టించండి (డిప్లాయ్‌మెంట్‌లు ఎక్కడ ఉంటాయంటే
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

కాపీ చేయండి `.env.example`, అవసరమైన విలువలను పూరించి, ఎగుమతి చేయండి. ఒక సెషన్‌కు ఉదాహరణ:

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

`setup` మెమరీ స్టోర్‌ను సృష్టిస్తుంది (`MemoryStoreDefaultDefinition` మీ చాట్, ఎంబెడింగ్ మోడళ్లతో,
వినియోగదారు ప్రొఫైల్, చాట్ సారాంశం ప్రారంభించబడి) మరియు ప్రాంప్ట్ ఏజెంట్‌ను `MemorySearchPreviewTool`తో సృష్టిస్తుంది. సాధనం యొక్క
పరిధి `{{$userId}}`; Foundry దీన్ని మీరు ప్రతి కాల్‌లో పంపే `x-memory-user-id` హెడర్ నుంచి నింపుతుంది.

`demo` మూడు సంభాషణలను అమలు చేస్తుంది:

1. ఆలిస్ తాను శాకాహారి అని, డార్క్ రోస్ట్ కాఫీ ఇష్టమని, Pythonలో పని చేస్తానని చెబుతుంది.
2. స్క్రిప్ట్ వేచి ఉంటుంది **ఒకసారి** (డిఫాల్ట్‌గా 70 సెకన్లు) ఎందుకంటే వెలికితీత అసమకాలికంగా జరుగుతుంది, అలాగే
   `update_delay`.
3. ఆలిస్ కోసం పూర్తిగా కొత్త సంభాషణలో ఏమి ఆర్డర్ చేయాలో అడుగుతుంది. ఏజెంట్ ఆమె వాస్తవాలను గుర్తుచేసుకుంటుంది.
4. బాబ్ కోసం కొత్త సంభాషణలో అదే ప్రశ్న అడుగుతుంది. ఏజెంట్‌కు అతని గురించి ఏమీ తెలియదు.

గమనించిన అవుట్‌పుట్ (సంక్షిప్తం):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### వినియోగదారు మెమరీలను పరిశీలించి తొలగించండి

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

ఐదు అంశాల్లో ప్రొఫైల్ వాస్తవాలు, చాట్ సారాంశం, రెండు *కార్యవిధాన* అంశాలు (నేర్చుకున్న
సూచనలు)ఉన్నాయి. కార్యవిధాన మెమరీ డిఫాల్ట్‌గా ప్రారంభించబడి ఉంటుంది, కాబట్టి మీరు టైప్ చేసిన వాస్తవాల కంటే ఎక్కువ ఉండవచ్చు.

### గోప్యత, భద్రత

- మెమరీ స్టోర్లలో వ్యక్తిగత డేటా ఉంటుంది. ఏమి నిల్వ చేయబడుతుందో వినియోగదారులకు తెలియజేసి, దాన్ని తొలగించుకునే మార్గం ఇవ్వండి
  (`delete_scope` ప్రతి వినియోగదారుకు; స్టోర్‌ను తొలగిస్తే తిరిగి పొందలేరు).
- ఉపయోగించండి `user_profile_details` సున్నితమైన డేటాను మినహాయించడానికి, అలాగే `default_ttl_seconds` (సృష్టించే సమయంలో సెట్ చేసిన)
  స్వయంచాలక గడువు ముగింపు కోసం.
- ప్రాంప్ట్ ఇంజెక్షన్ ద్వారా మెమరీ కలుషితం కావచ్చు. Content Safetyను ఉపయోగించి, విరోధాత్మక పరిస్థితుల్లో పరీక్షించండి.
- పరిమితులు: ప్రతి స్టోర్‌కు 100 పరిధులు, ప్రతి పరిధికి 10,000 మెమరీలు. VNetతో మద్దతు లేదు.

## 3. నైపుణ్యాలు

ఈ ఫోల్డర్‌లోని రెండు నైపుణ్య సంస్కరణలు `skills/dev-onboarding/v1` మరియు `v2`. సంస్కరణ 2 తప్పనిసరి భద్రతా-శిక్షణ దశను జోడిస్తుంది. ప్రతి ఫోల్డర్‌లో
ఉంటుంది `SKILL.md` తో `name` మరియు `description` ఫ్రంట్
మ్యాటర్ (రెండూ ఉల్లేఖన చిహ్నాలు లేకుండా ఉండాలి; పేరు చిన్న అక్షరాలు, అంకెలు, హైఫన్‌లతో ఉండాలి, గరిష్ఠంగా 64 అక్షరాలు).

### azdతో

కమాండ్ సమూహం `azd ai skill` (ఏకవచనంలో ఉంది). ఫ్రంట్-మ్యాటర్‌లోని `name` నైపుణ్యం పేరుతో సరిపోవాలి,
కాబట్టి మీరు సృష్టించే నైపుణ్యానికి సరిపోయే `name` పేరు ఉన్న ఫోల్డర్ కాపీని ఉపయోగించండి.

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

`update` ఇప్పటికే ఉన్న సంస్కరణను ఎప్పుడూ మార్చదు; తదుపరి సంస్కరణను సృష్టిస్తుంది. `--set-default-version` దీన్ని డిఫాల్ట్‌గా
తిరిగి వెళ్ళడానికి మార్చుతుంది.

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

సంస్కరణను అప్‌లోడ్ చేయడం వల్ల అది డిఫాల్ట్‌గా కూడా మారుతుంది, కాబట్టి తిరిగి వెళ్ళాలనుకున్నప్పుడు `default` అమలు చేయండి.

### ఏజెంట్‌కు జోడించి, అడగండి

జోడించడానికి Microsoft Copilot హార్నెస్‌కు మద్దతిచ్చే ప్రాంతం, ప్రాజెక్ట్ అవసరం (ప్రివ్యూ). ఏజెంట్ డిఫాల్ట్ మారినప్పుడు దాని సంస్కరణ మారకుండా ఉండేందుకు
ఒక సంస్కరణను స్థిరంగా ఎంచుకోండి:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

సంస్కరణ 2లోని భద్రతా దశతో సహా, నైపుణ్యం చెక్‌లిస్ట్‌ను సమాధానం అనుసరించింది. హార్నెస్ ఏజెంట్లను
వాటి స్వంత ఏజెంట్ ఎండ్‌పాయింట్ ద్వారానే చేరుకోవచ్చు; ప్రతి కాల్‌లో సంభాషణ అవసరం, దీన్ని
`ask` నిర్వహిస్తుంది.

## 4. శుభ్రపరచండి

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents APIతో నైపుణ్య ఏజెంట్‌ను తొలగించండి (`force`), ఆపై ఎంబెడింగ్ డిప్లాయ్‌మెంట్‌ను తొలగించండి:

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
| ఆలిస్ రెండో సెషన్‌లో గత విషయాలు గుర్తుకు రావడం లేదు | వెలికితీత అసమకాలికంగా జరుగుతుంది. దీని కంటే ఎక్కువ సమయం వేచి ఉండండి `MEMORY_UPDATE_DELAY`, లేదా పెంచండి `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ప్రామాణీకరణ లోపంతో విఫలమవుతుంది | azd దాని స్వంత సైన్-ఇన్‌ను ఉపయోగిస్తుంది: అమలు చేయండి `azd auth login`. SDK స్క్రిప్ట్ ఉపయోగించేది `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ఉపయోగించండి `get_openai_client(agent_name=...)` గా `manage_skill.py ask` చేస్తుంది. |
| `conversation parameter is required` | ముందుగా సంభాషణను సృష్టించి, దాని IDని పంపండి. |
| నైపుణ్య అప్‌లోడ్ తిరస్కరించబడింది | ఉల్లేఖన చిహ్నాలు లేని `name` మరియు `description`, పేరు నైపుణ్యం పేరుతో సమానంగా ఉండాలి, గరిష్ఠంగా 512 ఫైళ్లు. |

## ధృవీకరించినవి

**ప్రత్యక్షంగా (10 December 2026, తాత్కాలిక ప్రాజెక్ట్, North Central US):** ఎంబెడింగ్ డిప్లాయ్‌మెంట్ సృష్టించడం,
మెమరీ స్టోర్, ఏజెంట్ సృష్టించడం; ఒక వినియోగదారుకు సంభాషణల మధ్య విషయాలను గుర్తుచేసుకోవడం, మరొక వినియోగదారుతో వేరుగా ఉంచడం;
`search_memories`, `delete_scope`, స్టోర్, ఏజెంట్ తొలగింపు; SDKతో నైపుణ్యం సృష్టించడం, రెండో సంస్కరణ, జాబితా చేయడం,
సంస్కరణలు, డిఫాల్ట్ మార్చడం, Copilot హార్నెస్ ఏజెంట్‌కు జోడించడం, ఒక `ask`, తొలగింపు; ఎంబెడింగ్
డిప్లాయ్‌మెంట్ తొలగింపు.

**ప్రత్యక్షంగా ధృవీకరించనివి:** ఆ `azd ai skill` కమాండ్‌లు (పరీక్షా
పరిసరంలో azd ప్రామాణీకరణ విఫలమైంది, కాబట్టి CLI సహాయంపై మాత్రమే ఆఫ్‌లైన్‌లో తనిఖీ చేయబడ్డాయి), `azd ai skill download`, మరియు
టూల్‌బాక్స్‌కు నైపుణ్యాన్ని జోడించడం.

**ఆఫ్‌లైన్‌లో:** `tests/test_memory_and_skills.py` నైపుణ్య ఫ్రంట్-మ్యాటర్, సంస్కరణలు, README
కమాండ్‌లు, నమూనా సహాయకాలను నెట్‌వర్క్ లేకుండా తనిఖీ చేస్తుంది.

## మూలాలు

- [Foundry Agent Serviceలో మెమరీ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [మెమరీని సృష్టించి ఉపయోగించడం](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [నైపుణ్యాలు](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot హార్నెస్‌తో సాధనాలు, నైపుణ్యాలను ఉపయోగించండి](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [మోడల్ ఉపసంహరణ షెడ్యూల్](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ఫార్మాట్](https://agentskills.io)

## తదుపరి దశలు

తిరిగి వెళ్ళండి [పాఠం 5](../lesson-5-hosted-agents-production/README.md) సంభాషణ నిల్వ కోసం, లేదా
వెళ్ళండి [పాఠం 6](../lesson-6-toolbox/README.md) సాధనాలను నియంత్రించి, టూల్‌బాక్స్‌కు నైపుణ్యాలను జోడించడానికి.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->