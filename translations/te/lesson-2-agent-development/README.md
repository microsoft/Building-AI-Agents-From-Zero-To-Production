# పాఠం 2: ఏజెంట్ అభివృద్ధి

పాఠం 1లో, ఆన్‌బోర్డింగ్ ప్రశ్నలను టూల్స్‌కు అనుసంధానించారు. ఇక్కడ మీరు మీ మొదటి స్థానిక ఏజెంట్‌ను కాన్ఫిగర్ చేస్తారు, ఉద్యోగుల డైరెక్టరీలోని సమాధానాన్ని ధృవీకరిస్తారు, అలాగే కోఆర్డినేటర్ ఒక అభ్యర్థనను స్పెషలిస్ట్‌కు ఎలా అప్పగిస్తారో చూస్తారు.

## టూల్స్ మరియు సెటప్ సూచనలు

### Microsoft Foundry

ఈ నమూనాలు మీ Python ప్రక్రియలో నడుస్తాయి మరియు [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ని మోడల్ ఇన్‌ఫరెన్స్ మరియు హోస్ట్ చేసిన టూల్స్ కోసం ఉపయోగిస్తాయి. వాటి DevUIని తెరవడం వల్ల ఏజెంట్ డిప్లాయ్ కాదు. సందేశాలను పంపడం, ఫైళ్లను నిల్వ చేయడం వల్ల ఛార్జీలు విధించబడవచ్చు.

### OpenAI మోడళ్లు

ఈ కోర్సులోని ఏజెంట్ కోడ్ నమూనాలు OpenAI మోడళ్లను దీని ద్వారా ఉపయోగించేలా సెటప్ చేయబడ్డాయి: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

అనుసరించండి [Microsoft Foundry వనరులను సెటప్ చేయండి](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) డిప్లాయ్ చేయడానికి `gpt-5.1` చాట్ కోసం. కోడింగ్ అభ్యర్థనల కోసం, ఇదే ప్రాజెక్ట్‌లో `gpt-5-codex` ను కూడా డిప్లాయ్ చేయండి. నమోదు చేసుకోండి **డిప్లాయ్‌మెంట్ పేర్లను**, అవి మోడల్ పేర్లతో ఒకేలా ఉండాల్సిన అవసరం లేదు.

### Microsoft Agent Framework

ఇంతకు ముందు పేర్కొన్నట్లుగా, మేము [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ను మా AI ఏజెంట్లను సృష్టించడానికి, ఆర్కెస్ట్రేట్ చేయడానికి ఉపయోగిస్తాము.

రిపాజిటరీ రూట్ నుంచి, దీనితో వర్చువల్ ఎన్విరాన్‌మెంట్‌ను సృష్టించండి: **Python 3.12 లేదా తదుపరి వెర్షన్** మరియు దాన్ని యాక్టివేట్ చేయండి. తర్వాత, నిర్దిష్ట వెర్షన్‌లతో ఉన్న కోర్సు ప్యాకేజీలను ఇన్‌స్టాల్ చేయండి:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azureతో ప్రామాణీకరించండి

ఏజెంట్లు మీ Azure CLI ఆధారాలను ఉపయోగించి Microsoft Foundryతో ప్రామాణీకరించుకుంటాయి
(`AzureCliCredential`)అందువల్ల, ఏ నమూనానైనా నడిపే ముందు మీరు సైన్ ఇన్ చేయాలి:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

మీ ఖాతాకు **Foundry User** పాత్ర Foundry ప్రాజెక్ట్‌లో ఉందని నిర్ధారించుకోండి; అప్పుడు అది
ఏజెంట్లను రూపొందించి పరీక్షించగలదు. ఈ పాత్రను గతంలో ఇలా పిలిచేవారు: **Azure AI User**; దాని పాత్ర ID, ప్రధాన
అనుమతులు మారలేదు. చూడండి [Foundry పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
పేరు మార్పు దశలో పోర్టల్‌లో ఇంకా పాత పేరు కనిపిస్తే.

### .env వేరియబుల్స్‌ను సెటప్ చేయండి

ఈ కోర్సులోని కోడ్ నమూనాలను నడపడానికి, మీరు ఈ ప్రాజెక్ట్ రూట్ డైరెక్టరీలో ఒక `.env` ఫైల్‌ను సృష్టించాలి. 

సులభతరం చేయడానికి, అందించిన `.env.example` ఫైల్‌ను కాపీ చేయవచ్చు:

```bash
cp .env.example .env
``` 

ఈ డిప్లాయ్‌మెంట్ సెట్టింగ్‌లను పూరించండి:

| వేరియబుల్ | దాని అర్థం | ఎక్కడ కనుగొనాలి |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | మీ Foundry **ప్రాజెక్ట్** ఎండ్‌పాయింట్; చివరలో `/api/projects/<project>` | Foundry పోర్టల్ → మీ ప్రాజెక్ట్ → **అవలోకనం** → *ఎండ్‌పాయింట్లు* |
| `FOUNDRY_MODEL` | మీ ఏజెంట్లు నడిచే మోడల్ డిప్లాయ్‌మెంట్ పేరు (ఉదాహరణకు `gpt-5.1`) | Foundry పోర్టల్ → **మోడళ్లు + ఎండ్‌పాయింట్లు** |
| `FOUNDRY_CODING_MODEL` | కోడింగ్ కోసం ఉపయోగించే డిప్లాయ్‌మెంట్ (దీనికి డిఫాల్ట్ అవుతుంది `gpt-5-codex`) | అదే ప్రాజెక్ట్ → **మోడళ్లు + ఎండ్‌పాయింట్లు** |

### ఉద్యోగుల వెక్టర్ స్టోర్‌ను సృష్టించండి

ఉద్యోగుల ఏజెంట్, హ్యాండ్ఆఫ్ వర్క్‌ఫ్లో, పాఠం 3 — ఇవన్నీ ఒక
Microsoft Foundry **వెక్టర్ స్టోర్**. లో ఉంచిన ఉద్యోగుల డైరెక్టరీని శోధిస్తాయి. దాన్ని ఒక్కసారి సృష్టించి, అది చూపించే IDని మీ `.env`
లో ఇలా `VECTOR_STORE_ID` (గా కాపీ చేయండి. రిపాజిటరీ రూట్ నుంచి నడపండి; అప్పుడు అది మీ `.env`):

```bash
python setup_vector_store.py
```

ని గుర్తిస్తుంది. సెటప్ కోసం ఉన్న రెండు ఎంట్రీ పాయింట్లూ ఒకే [`data/employees.md`](../data/employees.md) ను కొత్త స్టోర్‌కు అప్‌లోడ్ చేస్తాయి; వాటిలో ఒకదాన్నే నడపండి. మీ స్వంత స్టోరేజ్ ఖాతాను ఉపయోగిస్తే, [ఫైల్ శోధన అనుమతులను](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)పరిశీలించండి; అందులో **Storage Blob Data Contributor** అప్‌లోడ్‌ల కోసం అవసరం.

### ఒక నమూనాను నడపండి

ప్రతి ఏజెంట్ తన స్వంత స్థానిక DevUIని నడుపుతుంది. ఉదాహరణకు:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

తెరవండి `http://localhost:8090`. DevUI బేరర్ టోకెన్ అడిగితే, మీ Azure లేదా GitHub ఆధారాలను కాకుండా, టెర్మినల్‌లోని **స్థానిక DevUI టోకెన్‌** ను అతికించండి. “AI Engineering Teamకు మేనేజర్ ఎవరు?” అని అడిగి, సమాధానాన్ని దీనితో సరిపోల్చి చూడండి: [`data/employees.md`](../data/employees.md). సర్వర్‌ను Ctrl+Cతో ఆపండి. పాఠం 3 కోసం వెక్టర్ స్టోర్‌ను మళ్లీ ఉపయోగించండి; కోర్సు పూర్తయ్యాక ప్రాజెక్ట్ నుంచి దాన్ని, అప్‌లోడ్ చేసిన ఫైల్‌ను తొలగించండి.

## ఈ పాఠంలోని ఏజెంట్లు

ప్రతి నమూనా Microsoft Agent Frameworkతో రూపొందించిన స్వతంత్ర ఏజెంట్. ఇవన్నీ కలిసి
మీరు రూపొందించిన దృశ్యాలను అమలు చేస్తాయి [పాఠం 1](../lesson-1-agent-design/README.md):

| నమూనా | పాఠం 1 దృశ్యం | ఉపయోగించిన టూల్ | పోర్ట్ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | దృశ్యం 1 — ఉద్యోగి శోధన | Foundry హోస్ట్ చేసిన **ఫైల్ శోధన** వెక్టర్ స్టోర్‌లో | 8090 |
| `task-recommendation-agent.py` | దృశ్యం 2 — టాస్క్ సిఫార్సు | **GitHub MCP** సర్వర్ (హోస్ట్ చేసిన MCP టూల్) | 8095 |
| `azure-learning-agent.py` | దృశ్యం 3 — కోడ్ అసిస్టెంట్ (పరిశోధన) | **Microsoft Learn MCP** సర్వర్ (హోస్ట్ చేసిన MCP టూల్) | 8092 |
| `coding-agent.py` | దృశ్యం 3 — కోడ్ అసిస్టెంట్ (కోడ్) | కోడింగ్ మోడల్ నేరుగా; Code Interpreter టూల్ లేదు | 8093 |
| `learning-recommendation-agent.py` | సహాయక ఏజెంట్ | Learn MCP + తార్కిక విశ్లేషణ | 8091 |
| `agent-orchestration.py` | వ్యక్తులు, అభ్యాసం, కోడింగ్‌కు సంబంధించిన ప్రశ్నలను మళ్లిస్తుంది (GitHubను కాల్ చేయదు) | బహుళ-ఏజెంట్ **హ్యాండ్ఆఫ్** ఆర్కెస్ట్రేషన్ | 8094 |

హ్యాండ్ఆఫ్‌ను ప్రయత్నించడానికి, దీన్ని ప్రారంభించండి `python lesson-2-agent-development/agent-orchestration.py` మరియు పోర్ట్ 8094ను తెరవండి. “HTTP ట్రిగ్గర్‌తో పనిచేసే Azure Functionకు Python ఉదాహరణ చూపించు” అని అడగండి. డాక్యుమెంటేషన్ కోసం ట్రయాజ్ అభ్యర్థనను అభ్యాస ఏజెంట్‌కు, ఆ తర్వాత కోడ్ స్నిపెట్ కోసం కోడింగ్ ఏజెంట్‌కు అప్పగించడాన్ని గమనించండి. రూపొందించిన కోడ్‌ను మీరే నడిపే ముందు సమీక్షించండి.

> **టాస్క్ సిఫార్సు ఏజెంట్ గురించి గమనిక.** `task-recommendation-agent.py` కు ఒక
> `GITHUB_PERSONAL_ACCESS_TOKEN` అవసరం `.env` (దీన్ని ఇక్కడ సృష్టించండి
> <https://github.com/settings/personal-access-tokens/new>). మీరు పేర్కొన్న రిపాజిటరీలోని డెవలపర్ ఇటీవలి
> GitHub కమిట్‌లు, ఓపెన్ ఇష్యూలను ఇది చదువుతుంది. చదవడానికి మాత్రమే అనుమతులున్న, స్వల్పకాలిక
> టోకెన్‌ను ఉపయోగించండి; దానికి కావాల్సినవి **Contents** మరియు **Issues** — అవి మీకు కావాల్సిన రిపాజిటరీలకు మాత్రమే యాక్సెస్ ఇవ్వాలి.
> ఏజెంట్ టోకెన్‌ను Foundry ద్వారా GitHubకు పంపుతుంది. దాన్ని DevUIలో అతికించవద్దు.

ఈ ప్రక్రియలో నడిచే ఏజెంట్లను Foundryలోని వెర్షన్ చేయబడిన వనరుతో పోల్చడానికి, తర్వాతి భాగానికి వెళ్లండి: [సేవ్ చేసిన ప్రాంప్ట్ ఏజెంట్ మరియు Microsoft Copilot హార్నెస్ ఉదాహరణలు](./saved-agents/README.md). టైప్ చేయడానికి బదులుగా వినియోగదారు ఏజెంట్‌తో మాట్లాడాలంటే, చూడండి [పాఠం 11: వాయిస్ ఏజెంట్లు](../lesson-11-voice-agents/README.md).

## వనరులు

- [Foundry Agent Service అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceలో ప్రాంప్ట్ ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ప్రాంప్ట్ ఏజెంట్లతో Microsoft Copilot హార్నెస్‌ను ఉపయోగించండి (ప్రివ్యూ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot హార్నెస్ ప్రకటన మరియు హోస్ట్ చేసిన ఏజెంట్ స్థిరత్వం](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioలో Microsoft Copilot హార్నెస్‌తో పనిచేసే ఏజెంట్లు](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot కోసం డిక్లరేటివ్, కస్టమ్ ఇంజిన్ ఏజెంట్లను పోల్చండి](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceతో Microsoft Agent Framework ఇంటిగ్రేషన్](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryలో పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->