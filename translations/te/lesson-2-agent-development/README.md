# పాఠం 2: ఏజెంట్ అభివృద్ధి

పాఠం 1లో, మీరు ఆన్‌బోర్డింగ్ ప్రశ్నలను టూల్స్‌తో అనుసంధానించారు. ఇక్కడ మీరు మీ మొదటి స్థానిక ఏజెంట్‌ను కాన్ఫిగర్ చేసి, ఉద్యోగుల డైరెక్టరీలో సమాధానాన్ని ధృవీకరించి, ఒక కోఆర్డినేటర్ అభ్యర్థనను ప్రత్యేక ఏజెంట్‌కు ఎలా అప్పగిస్తాడో చూస్తారు.

## టూల్స్ మరియు సెటప్ సూచనలు

### Microsoft Foundry

నమూనాలు మీ Python ప్రక్రియలో నడుస్తాయి మరియు [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) మోడల్ ఇన్‌ఫరెన్స్ మరియు హోస్ట్ చేసిన టూల్స్ కోసం ఉపయోగిస్తాయి. వాటి DevUIని తెరవడం వల్ల ఏజెంట్ డిప్లాయ్ కాదు. సందేశాలు పంపడం, ఫైళ్లను నిల్వ చేయడం వల్ల ఛార్జీలు రావచ్చు.

### OpenAI మోడళ్లు

ఈ కోర్సులోని ఏజెంట్ కోడ్ నమూనాలు OpenAI మోడళ్లను ఉపయోగించేలా సెటప్ చేయబడ్డాయి; అవి వీటి ద్వారా పనిచేస్తాయి [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

అనుసరించండి [Microsoft Foundry వనరులను సెటప్ చేయండి](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) డిప్లాయ్ చేయడానికి `gpt-5.1` చాట్ కోసం. కోడింగ్ అభ్యర్థనల కోసం, ఇదే ప్రాజెక్ట్‌లో `gpt-5-codex` ను కూడా డిప్లాయ్ చేయండి. నమోదు చేసుకోండి **డిప్లాయ్‌మెంట్ పేర్లు**, ఇవి మోడల్ పేర్లతో ఒకేలా ఉండాల్సిన అవసరం లేదు.

### Microsoft Agent Framework

ముందుగా పేర్కొన్నట్లుగా, మేము [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ను మా AI ఏజెంట్లను సృష్టించడానికి, వాటి పని క్రమబద్ధీకరించడానికి ఉపయోగిస్తాము.

రిపాజిటరీ రూట్ నుంచి, దీనితో వర్చువల్ ఎన్విరాన్‌మెంట్‌ను సృష్టించండి **Python 3.12 లేదా ఆ తర్వాతి వెర్షన్** మరియు దాన్ని యాక్టివేట్ చేయండి. తర్వాత నిర్దిష్ట కోర్సు ప్యాకేజీలను ఇన్‌స్టాల్ చేయండి:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azureతో ప్రమాణీకరించండి

ఏజెంట్లు మీ Azure CLI క్రెడెన్షియల్స్‌ను ఉపయోగించి Microsoft Foundryతో ప్రమాణీకరిస్తాయి
(`AzureCliCredential`)కాబట్టి ఏ నమూనానైనా అమలు చేయడానికి ముందు సైన్ ఇన్ చేయాలి:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

మీ ఖాతాకు Foundry ప్రాజెక్ట్‌లో **Foundry User** పాత్ర ఉందని నిర్ధారించుకోండి; దాంతో అది ఏజెంట్లను రూపొందించగలదు
మరియు పరీక్షించగలదు. ఈ పాత్రను ఇంతకుముందు ఇలా పిలిచేవారు **Azure AI User**; ; దాని పాత్ర ID, ప్రధాన
అనుమతులు మారలేదు. చూడండి [Foundry పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
పేరు మార్పు అమలవుతున్న సమయంలో పోర్టల్‌లో పాత పేరు కనిపిస్తే.

### Setup .env Variables

ఈ కోర్సులోని కోడ్ నమూనాలను అమలు చేయడానికి, మీరు ఒక `.env` ఫైల్‌ను ఈ ప్రాజెక్ట్ రూట్ డైరెక్టరీలో సృష్టించాలి. 

సులభంగా చేయడానికి, అందించిన `.env.example` ఫైల్‌ను కాపీ చేయవచ్చు:

```bash
cp .env.example .env
``` 

ఈ డిప్లాయ్‌మెంట్ సెట్టింగ్‌లను పూరించండి:

| వేరియబుల్ | దాని అర్థం | ఎక్కడ కనుగొనాలి |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | మీ Foundry **ప్రాజెక్ట్** ఎండ్‌పాయింట్; చివరలో ఉండేది `/api/projects/<project>` | Foundry పోర్టల్ → మీ ప్రాజెక్ట్ → **అవలోకనం** → *ఎండ్‌పాయింట్లు* |
| `FOUNDRY_MODEL` | మీ ఏజెంట్లు నడిచే మోడల్ డిప్లాయ్‌మెంట్ పేరు (ఉదాహరణకు `gpt-5.1`) | Foundry పోర్టల్ → **మోడళ్లు + ఎండ్‌పాయింట్లు** |
| `FOUNDRY_CODING_MODEL` | కోడింగ్ కోసం ఉపయోగించే డిప్లాయ్‌మెంట్ (డిఫాల్ట్‌గా ఉంటుంది `gpt-5-codex`) | అదే ప్రాజెక్ట్ → **మోడళ్లు + ఎండ్‌పాయింట్లు** |

### ఉద్యోగుల వెక్టర్ స్టోర్‌ను సృష్టించండి

ఉద్యోగి ఏజెంట్, హ్యాండ్ఆఫ్ వర్క్‌ఫ్లో, అలాగే పాఠం 3, ఒక
Microsoft Foundry **వెక్టర్ స్టోర్‌లో**. నిల్వ చేసిన ఉద్యోగుల డైరెక్టరీలో వెతుకుతాయి. దీన్ని ఒక్కసారి సృష్టించి, అది చూపించే IDని కాపీ చేసి మీ `.env`
లో ఇలా `VECTOR_STORE_ID` (కు జోడించండి. రిపాజిటరీ రూట్ నుంచి అమలు చేయండి, అప్పుడు అది మీ `.env`):

```bash
python setup_vector_store.py
```

సెటప్ ఎంట్రీ పాయింట్లలో రెండూ ఒకే [`data/employees.md`](../data/employees.md) ను కొత్త స్టోర్‌కు అప్‌లోడ్ చేస్తాయి; వాటిలో ఒక్కదాన్నే అమలు చేయండి. మీ స్వంత నిల్వ ఖాతాను ఉపయోగిస్తే, [ఫైల్ శోధన అనుమతులను](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)సహా, పరిశీలించండి **Storage Blob Data Contributor** అప్‌లోడ్‌ల కోసం అవసరం.

### ఒక నమూనాను అమలు చేయండి

ప్రతి ఏజెంట్ దాని స్వంత స్థానిక DevUIని నడుపుతుంది. ఉదాహరణకు:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

తెరవండి `http://localhost:8090`. DevUI బేరర్ టోకెన్ అడిగితే, టెర్మినల్‌లోని **స్థానిక DevUI టోకెన్** ను అతికించండి; మీ Azure లేదా GitHub క్రెడెన్షియల్స్‌ను కాదు. “AI Engineering Teamకు ఎవరు మేనేజర్?” అని అడిగి, ఉద్యోగుల డైరెక్టరీలో సమాధానాన్ని ధృవీకరించండి [`data/employees.md`](../data/employees.md). సర్వర్‌ను ఆపడానికి Ctrl+C నొక్కండి. పాఠం 3 కోసం వెక్టర్ స్టోర్‌ను మళ్లీ ఉపయోగించండి; కోర్సు పూర్తయ్యాక దాన్ని, అప్‌లోడ్ చేసిన ఫైల్‌ను ప్రాజెక్ట్ నుంచి తొలగించండి.

## ఈ పాఠంలోని ఏజెంట్లు

ప్రతి నమూనా Microsoft Agent Frameworkతో రూపొందించిన స్వతంత్ర ఏజెంట్. ఇవన్నీ కలిసి
మీరు రూపొందించిన సందర్భాలను అమలు చేస్తాయి [పాఠం 1](../lesson-1-agent-design/README.md):

| నమూనా | పాఠం 1 సందర్భం | ఉపయోగించిన టూల్ | పోర్ట్ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | సందర్భం 1 — ఉద్యోగుల శోధన | Foundry హోస్ట్ చేసిన **ఫైల్ శోధన** వెక్టర్ స్టోర్‌లో | 8090 |
| `task-recommendation-agent.py` | సందర్భం 2 — పని సిఫార్సు | **GitHub MCP** సర్వర్ (హోస్ట్ చేసిన MCP టూల్) | 8095 |
| `azure-learning-agent.py` | సందర్భం 3 — కోడ్ అసిస్టెంట్ (పరిశోధన) | **Microsoft Learn MCP** సర్వర్ (హోస్ట్ చేసిన MCP టూల్) | 8092 |
| `coding-agent.py` | సందర్భం 3 — కోడ్ అసిస్టెంట్ (కోడ్) | కోడింగ్ మోడల్‌ను నేరుగా ఉపయోగిస్తుంది; Code Interpreter టూల్ లేదు | 8093 |
| `learning-recommendation-agent.py` | సహాయక ఏజెంట్ | Learn MCP + రీజనింగ్ | 8091 |
| `agent-orchestration.py` | వ్యక్తులు, అభ్యాసం, కోడింగ్‌కు సంబంధించిన ప్రశ్నలను రూట్ చేస్తుంది (GitHubను కాల్ చేయదు) | బహుళ-ఏజెంట్ **హ్యాండ్ఆఫ్** ఆర్కెస్ట్రేషన్ | 8094 |

హ్యాండ్ఆఫ్‌ను ప్రయత్నించడానికి, ప్రారంభించండి `python lesson-2-agent-development/agent-orchestration.py` మరియు పోర్ట్ 8094ను తెరవండి. “HTTP-ట్రిగ్గర్ చేయబడిన Azure Functionకు Python ఉదాహరణ చూపించు” అని అడగండి. డాక్యుమెంటేషన్ కోసం ట్రయాజ్ అభ్యర్థనను అభ్యాస ఏజెంట్‌కు, ఆపై కోడ్ స్నిపెట్ కోసం కోడింగ్ ఏజెంట్‌కు అప్పగించడాన్ని గమనించండి. రూపొందించిన కోడ్‌ను మీరే అమలు చేయడానికి ముందు సమీక్షించండి.

> **పని సిఫార్సు ఏజెంట్ గురించి గమనిక.** `task-recommendation-agent.py` కు ఒక
> `GITHUB_PERSONAL_ACCESS_TOKEN` లో అవసరం `.env` (దీన్ని ఇక్కడ సృష్టించండి
> <https://github.com/settings/personal-access-tokens/new>). ఇది మీరు పేర్కొన్న రిపాజిటరీలో డెవలపర్ ఇటీవలి
> GitHub కమిట్‌లు, తెరిచి ఉన్న ఇష్యూలను చదువుతుంది. చదవడానికి మాత్రమే అనుమతులున్న, స్వల్పకాలిక, నిర్దిష్ట-వివరాల
> టోకెన్‌ను ఉపయోగించండి; దానికి **విషయాలు** మరియు **ఇష్యూలు** అనుమతులను కావలసిన రిపాజిటరీలకు మాత్రమే ఇవ్వండి.
> ఏజెంట్ టోకెన్‌ను Foundry ద్వారా GitHubకు పంపుతుంది. దాన్ని DevUIలో అతికించవద్దు.

ఈ ప్రక్రియలో నడిచే ఏజెంట్లను Foundryలోని వెర్షన్ చేయబడిన వనరుతో పోల్చడానికి, కొనసాగి [సేవ్ చేసిన ప్రాంప్ట్ ఏజెంట్, Microsoft Copilot హార్నెస్ ఉదాహరణలను](./saved-agents/README.md)చూడండి. టైప్ చేయడానికి బదులుగా వినియోగదారుడు ఏజెంట్‌తో మాట్లాడేలా చేయడానికి, చూడండి [పాఠం 11: వాయిస్ ఏజెంట్లు](../lesson-11-voice-agents/README.md).

## వనరులు

- [Foundry Agent Service అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceలో ప్రాంప్ట్ ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ప్రాంప్ట్ ఏజెంట్లతో Microsoft Copilot హార్నెస్‌ను ఉపయోగించండి (ప్రివ్యూ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot హార్నెస్ ప్రకటన, హోస్ట్ చేసిన ఏజెంట్ స్థిరత్వం](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioలో Microsoft Copilot హార్నెస్‌తో పనిచేసే ఏజెంట్లు](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot కోసం డిక్లరేటివ్, కస్టమ్ ఇంజిన్ ఏజెంట్లను పోల్చండి](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceతో Microsoft Agent Framework అనుసంధానం](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryలో పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->