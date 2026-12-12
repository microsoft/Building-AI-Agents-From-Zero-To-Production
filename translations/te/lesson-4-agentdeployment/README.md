# పాఠం 4: Microsoft Foundry Hosted Agents + ChatKitతో ఏజెంట్ విస్తరణ

టూల్‌లను ఉపయోగించే ఏజెంట్‌ను Microsoft Foundryకి hosted agentగా విస్తరించడం, దానితో పరస్పర చర్య చేయడానికి ChatKit ఆధారిత ఫ్రంట్‌ఎండ్‌ను సృష్టించడం ఈ పాఠంలో చూపిస్తాము.

## ఆర్కిటెక్చర్

hosted agent అనేది **సింగిల్ `DevOnboardingAgent`** (నడుస్తూ `gpt-5.1`) రెండు hosted టూల్‌లను ఉపయోగించి డెవలపర్ ఆన్‌బోర్డింగ్ ప్రశ్నలకు సమాధానమిస్తుంది: ఒక **File Search** employee-directory vector storeపై పనిచేసే టూల్, అలాగే **Microsoft Learn MCP** టూల్. ChatKit React ఫ్రంట్‌ఎండ్ FastAPI బ్యాకెండ్‌తో మాట్లాడుతుంది; అది Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## ముందస్తు అవసరాలు

1. **Microsoft Foundry ప్రాజెక్ట్** మీరు ఉపయోగించే hosted agentలు, టూల్‌లకు మద్దతిచ్చే ప్రాంతంలో
   (ఈ కోర్సు ఉదాహరణ North Central US; తనిఖీ చేయండి [ప్రస్తుత లభ్యత](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ధృవీకరించబడిన (`az login`)
3. **Azure Developer CLI** (`azd`) సిఫార్సు చేసిన విస్తరణ కోసం Microsoft Foundry ఎక్స్‌టెన్షన్‌తో
4. **Python 3.13** hosted runtime కోసం (ChatKit Python 3.12కు కూడా మద్దతిస్తుంది), మరియు **Node.js 22.12+** Vite కోసం
5. ఒక `gpt-5.1` విస్తరణ మరియు employee-directory vector store **అదే ప్రాజెక్ట్‌లో**. అవసరమైతే [కోర్సు vector-store సెటప్ స్క్రిప్ట్‌ను](../../../setup_vector_store.py) ఉపయోగించండి.
6. ఈ **Foundry Project Manager** విస్తరణకు పాత్ర, అలాగే ఏజెంట్ ఐడెంటిటీకి తగిన మోడల్ మరియు టూల్ యాక్సెస్ అవసరం. చూడండి [hosted agent అనుమతులు](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## త్వరిత ప్రారంభం

> **hosted agent ఎందుకు?** prompt agent ద్వారా Foundry మోడల్, సూచనలు
> మరియు మద్దతున్న టూల్‌ల కాన్ఫిగరేషన్‌ను అమలు చేస్తుంది; hosted agent మీ స్వంత కోడ్, ఫ్రేమ్‌వర్క్‌ను నడుపుతుంది.
> ఈ కోర్సులో Microsoft Agent Framework ఆర్కెస్ట్రేషన్, డిపెండెన్సీలు, భవిష్యత్
> హ్యాండ్‌ఆఫ్‌లపై నియంత్రణ మీ వద్దే ఉంటుంది; హోస్టింగ్‌ను Foundry నిర్వహిస్తుంది.
> క్రింద చూపిన విస్తరణ ఒక టూల్‌ను ఉపయోగించే సింగిల్ ఆన్‌బోర్డింగ్ ఏజెంట్‌తో ప్రారంభమవుతుంది; పాఠాలు 2–3లోని పూర్తి మల్టీ-ఏజెంట్
> వర్క్‌ఫ్లోతో కాదు.
> మళ్లీ చూడండి [పాఠం 1లో ఏజెంట్ రకాన్ని ఎంచుకోవడం](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> మీ స్వంత సందర్భానికి రన్‌టైమ్‌ను ఎంచుకునే ముందు.

### 1. ఎన్విరాన్‌మెంట్ వేరియబుల్స్ సెటప్ చేయండి

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agentను విస్తరించండి

**ఎంపిక A: సోర్స్‌ను విస్తరించండి `azd` (సిఫార్సు చేయబడింది; Docker లేదా రిజిస్ట్రీ అవసరం లేదు).** ప్రారంభించండి
`lesson-4-agentdeployment`. మానిఫెస్ట్ ఇప్పటికే ఉన్న ప్రాజెక్ట్, మోడల్‌ను ఉపయోగిస్తుంది; ఈ నమూనాను అమలు చేయడానికి
కొత్త ప్రాజెక్ట్‌ను కేటాయించవద్దు. దీనితో `azd` 1.40.2 మరియు `azure.ai.agents` 1.3.1
ఎక్స్‌టెన్షన్‌ను ఉపయోగిస్తే, ఇంటరాక్టివ్ కాని Python స్కాఫోల్డ్ డిఫాల్ట్‌గా కోడ్ విస్తరణను ఎంచుకుంటుంది. ఇక్కడ టెంప్లేట్
ఇప్పటికే దానినే ఎంచుకుంది: `codeConfiguration` Python 3.13ను పేర్కొంటుంది మరియు `main.py`. `azd deploy` అప్‌లోడ్ చేస్తుంది
రిమోట్ బిల్డ్ కోసం సోర్స్‌ను; పక్కనే ఉన్న Dockerfileను అది **బిల్డ్** చేయదు. సేవలోని
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) వర్చువల్ ఎన్విరాన్‌మెంట్, `.env` ఫైళ్లను,
ఇతర స్థానిక ఆర్టిఫాక్ట్‌లను అప్‌లోడ్ నుంచి మినహాయిస్తుంది. విస్తరణలు, ఇన్‌వొకేషన్‌లకు ఛార్జీలు విధించవచ్చు.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

దీని కోసం కొత్త టార్గెట్ డైరెక్టరీని `init`ఉపయోగించండి; తర్వాతి `azd` కమాండ్‌లను అమలు చేసి, ఏజెంట్ మార్పులను ఆ
ప్రారంభించిన కాపీలో చేయండి. ప్రాజెక్ట్ **రిసోర్స్ IDని** దీని కోసం `--project-id`ఉపయోగించండి; దాని HTTPS API ఎండ్‌పాయింట్‌ను కాదు.
విస్తరణ ఈ `azd` ఎన్విరాన్‌మెంట్‌ను **చదువుతుంది;** మీ పాఠంలోని `.env`దాన్ని కాదు. Foundry `FOUNDRY_PROJECT_ENDPOINT`;
విలువలను మానిఫెస్ట్ అందిస్తుంది. మీ వెర్షన్
**సక్రియంగా**, ఉన్నట్లు చూపించే వరకు వేచి ఉండి, ఆపై `HOSTED_AGENT_NAME` పాఠంలో `.env` దీన్ని **విస్తరించిన ఏజెంట్ పేరుకు**
సెట్ చేయండి; ఆ పేరు `show`నుంచి తీసుకోండి. మరొకరి ఏజెంట్ పేరును మళ్లీ ఉపయోగిస్తే, వారి ఏజెంట్‌కు కొత్త వెర్షన్ ఏర్పడుతుంది.
ఎండ్‌పాయింట్, సెషన్ ఫైళ్లు, లాగ్‌లను పరిశీలించడానికి చూడండి [విస్తరించిన hosted
ఏజెంట్‌ను నిర్వహించడం](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
చూడండి [Agent Frameworkతో హోస్టింగ్](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ఎంపిక B: మీ స్వంత Linux కంటైనర్‌ను నమోదు చేయండి.** ఇప్పటికే ఉన్న రిజిస్ట్రీని ఉపయోగించండి. దానికి పుష్ యాక్సెస్ అవసరం
మరియు Foundry ప్రాజెక్ట్ యొక్క managed identityకి **AcrPull** (లేదా **Container Registry Repository
Reader** ABAC-సక్రియం చేసిన రిజిస్ట్రీలో). చూడండి [కంటైనర్ అవసరాలు, అనుమతులు](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
దీన్ని `IMAGE_URI` పాఠంలో `.env` రిజిస్ట్రీ లాగిన్ సర్వర్, రిపాజిటరీ, ప్రత్యేకమైన ట్యాగ్‌కు సెట్ చేయండి.
నుంచి `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ప్రతి నమోదిత వెర్షన్‌ను స్వయంచాలకంగా కేటాయిస్తుంది. ఐచ్ఛిక [రిజిస్ట్రీ Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ACR, రిసోర్స్ గ్రూప్ మాత్రమే సృష్టిస్తుంది; Foundryని కాన్ఫిగర్ చేయదు లేదా రిజిస్ట్రీ పాత్రలను కేటాయించదు.

### 3. ChatKit బ్యాకెండ్‌ను ప్రారంభించండి

ఒక **రిపాజిటరీ రూట్‌లోని కొత్త టెర్మినల్‌లో**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

సర్వర్ లోడ్ చేస్తుంది `../.env`. స్థానికంగా సిద్ధంగా ఉందో తనిఖీ చేయడానికి సందర్శించండి `http://127.0.0.1:8001/health` Foundryని కాల్ చేయకుండానే
మీరు సందేశం పంపినప్పుడు ఇది మీ డెవలపర్ ఐడెంటిటీని, పేర్కొన్న ఏజెంట్ యొక్క డిఫాల్ట్ విడుదలను ఉపయోగిస్తుంది.
ChatKit తన స్వంత స్థానిక SQLite ట్రాన్స్‌క్రిప్ట్‌ను ఉంచుతుంది; ప్రతి టర్న్‌తో ఇటీవలి సందేశాలను పంపుతుంది.
ప్రతి టర్న్‌తో.

### 4. ChatKit ఫ్రంట్‌ఎండ్‌ను ప్రారంభించండి

మరొక **రిపాజిటరీ రూట్‌లోని కొత్త టెర్మినల్‌లో**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

తెరవండి `http://localhost:3000`. Vite ప్రాక్సీ చేస్తుంది `/chatkit` కు `127.0.0.1:8001`; మీరు
బ్యాకెండ్ పోర్ట్‌ను మార్చితే, Vite ప్రారంభించేటప్పుడు సెట్ చేయండి `BACKEND_URL` . రెండు సర్వర్‌లూ **ఒకే వినియోగదారు ఉపయోగించే స్థానిక డెమోలు**.
ప్రాక్సీని లేదా బ్యాకెండ్‌ను ఇతర వినియోగదారులకు అందుబాటులో ఉంచవద్దు. ప్రొడక్షన్‌లో ప్రామాణీకరణ, వినియోగదారునికి ప్రత్యేకమైన
స్టోర్ సందర్భం, అదే మూలానికి చెందిన `/chatkit` రూట్, నమోదిత పబ్లిక్ `VITE_CHATKIT_API_DOMAIN_KEY`
ఫ్రంట్‌ఎండ్ బిల్డ్ సమయంలో అవసరం. బ్రౌజర్‌కు OpenAI ChatKit CDNకు యాక్సెస్ కూడా అవసరం.

### 5. అప్లికేషన్‌ను పరీక్షించండి

తెరవండి `http://localhost:3000` మీ బ్రౌజర్‌లో, ఈ ప్రశ్నలను ప్రయత్నించండి:

**ఉద్యోగి శోధన:**
- "నేను ఇక్కడ కొత్తగా చేరాను! ఎవరైనా Microsoftలో పనిచేశారా?"
- "Azure Functionsలో అనుభవం ఉన్నవారు ఎవరు?"

**అభ్యాస వనరులు:**
- "Kubernetes కోసం అభ్యాస మార్గాన్ని రూపొందించండి"
- "క్లౌడ్ ఆర్కిటెక్చర్ కోసం నేను ఏ సర్టిఫికేషన్‌లు పొందాలి?"

**కోడింగ్ సహాయం:**
- "CosmosDBకు కనెక్ట్ చేయడానికి Python కోడ్ రాయడంలో సహాయం చేయండి"
- "Azure Functionను ఎలా సృష్టించాలో చూపించండి"

**రెండు టూల్‌లను కలిపి ఉపయోగించే ప్రశ్నలు:**
- "నేను క్లౌడ్ ఇంజినీర్‌గా పని ప్రారంభిస్తున్నాను. ఎవరితో పరిచయం చేసుకోవాలి, ఏమి నేర్చుకోవాలి?"

## ప్రాజెక్ట్ నిర్మాణం

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## ఏజెంట్ మరియు దాని టూల్‌లు

hosted agent అనేది **సింగిల్ ఏజెంట్** (`DevOnboardingAgent`, ఇందులో నిర్వచించబడింది `hosted-agent/main.py`) మూడు ఆన్‌బోర్డింగ్ రంగాలను నిర్వహిస్తుంది. వేర్వేరు సబ్-ఏజెంట్‌లను ఆర్కెస్ట్రేట్ చేయడానికి బదులుగా, ప్రతి సామర్థ్యాన్ని ఒక టూల్‌గా అందిస్తుంది (లేదా నేరుగా మోడల్‌పైనే ఆధారపడుతుంది):

| సామర్థ్యం | ఇది ఎలా నిర్వహించబడుతుంది | టూల్ |
|-----------|------------------|------|
| **ఉద్యోగుల శోధన, పరిచయాలు** | employee-directory vector storeపై Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **అభ్యాసం, శిక్షణ** | Microsoft Learn MCP సర్వర్ (hosted MCP టూల్) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **కోడింగ్ సహాయం** | నేరుగా `gpt-5.1` మోడల్ ద్వారా నిర్వహించబడుతుంది — బాహ్య టూల్ లేదు | — |

ఏజెంట్‌ను దీనితో సృష్టిస్తారు `Agent(client=client, ...)` మరియు దీనితో పోర్ట్ 8088లో అందిస్తారు
`ResponsesHostServer(agent).run()`. హోస్ట్ అడాప్టర్ Responses చరిత్రను నిర్వహిస్తుంది; అంతర్గత మోడల్
క్లయింట్ మరో నకిలీ ట్రాన్స్‌క్రిప్ట్‌ను కూడా నిల్వ చేయదు.

> **డిజైన్ గమనిక.** ఈ పాఠం యొక్క మునుపటి డ్రాఫ్ట్‌లలో `HandoffBuilder` మల్టీ-ఏజెంట్ వర్క్‌ఫ్లో (ట్రయాజ్ → స్పెషలిస్టులు)ఉపయోగించారు. విడుదలైన ఏజెంట్ ఒక టూల్‌ను ఉపయోగించే సింగిల్ ఏజెంట్; ఆన్‌బోర్డింగ్ తరహా ప్రశ్నోత్తరాల కోసం దీన్ని విస్తరించడం, అర్థం చేసుకోవడం సులభం. మల్టీ-ఏజెంట్ ఆర్కెస్ట్రేషన్, హ్యాండ్‌ఆఫ్‌ల ఉదాహరణ కోసం పాఠం 2, పాఠం 3 చూడండి.

## Hosted Agentను ప్రాథమికంగా పరీక్షించడం (CI గేట్)

hosted agentను “విజయవంతంగా” విస్తరించామని చెప్పడం వల్ల కంట్రోల్ ప్లేన్
నిర్వచనాన్ని అంగీకరించిందని మాత్రమే తెలుస్తుంది; అది **కాదు** ఏజెంట్ నిజంగా సమాధానమిస్తుందని నిరూపించదు. డిపెండెన్సీ లేకపోవడం,
తప్పు మోడల్ రూటింగ్ లేదా గడువు ముగిసిన కనెక్షన్ వల్ల విజయవంతంగా కనిపించినా స్పందించని ఏజెంట్ ఏర్పడవచ్చు.

ఈ పాఠంలో తేలికైన **స్మోక్ టెస్ట్** ఉంది; ఇది వేగవంతమైన, తక్కువ ఖర్చుతో కూడిన పోస్ట్-డిప్లాయ్
గేట్‌గా పనిచేస్తుంది. ఇది [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Actionను ఉపయోగించి ఏజెంట్‌కు ప్రాంప్ట్‌లను POST చేస్తుంది; Foundry **Responses** ఎండ్‌పాయింట్‌కు
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
తిరిగి వచ్చిన టెక్స్ట్‌పై నిర్ధారణ చేస్తుంది. ఇది విఫలమైన విస్తరణలు, ప్రామాణీకరణలోని రిగ్రెషన్‌లు,
సిస్టమ్-ప్రాంప్ట్ మార్పులు, థ్రెడింగ్ సమస్యలను క్షణాల్లో గుర్తిస్తుంది.

> స్మోక్ టెస్ట్‌లు **కావు** లోని పూర్తి మూల్యాంకనాలకు ప్రత్యామ్నాయం
> [పాఠం 3](../lesson-3-agent-evals/README.md) — అవి వాటికి అనుబంధంగా ఉంటాయి. స్మోక్ టెస్ట్‌లు ఈ ప్రశ్నలకు
> సమాధానమిస్తాయి: *"ఏజెంట్‌ను చేరుకోగలమా, అది స్పందిస్తుందా, ప్రాథమిక ప్రాంప్ట్ అంచనాలను పాటిస్తుందా?"*;
> మూల్యాంకనాలు ఈ ప్రశ్నకు సమాధానమిస్తాయి: *"సమాధానం ఎంత బాగుంది?"*. ప్రతి విస్తరణలో తక్కువ ఖర్చుతో కూడిన గేట్‌ను అమలు చేయండి.

### ఏమి పరీక్షించబడుతుంది

క్యాటలాగ్ ఇక్కడ ఉంది [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
మరియు ఏజెంట్‌లోని మూడు రంగాలతో పాటు ప్రాంప్ట్‌కు కట్టుబడి ఉండటం, బహుళ-టర్న్ థ్రెడింగ్‌ను పరీక్షిస్తుంది:

| పరీక్ష | ఇది నిర్ధారించేది |
|------|------------------|
| `reachability` | ఏజెంట్ ఖాళీ కాని, అంశానికి సంబంధించిన టెక్స్ట్‌తో స్పందిస్తుంది |
| `employee-search` | File-search రంగం ఆరోగ్యకరమైన `200` (ప్రతిస్పందన ఇస్తుంది; ఇది డేటాపై ఆధారపడి ఉంటుంది) |
| `learning-path` | అభ్యాస రంగం అంశాన్ని ప్రస్తావించి, మార్గం-తరహా సమాధానాన్ని ఇస్తుంది |
| `coding-assistance` | కోడింగ్ రంగం కోడ్ ఆకృతిలోని Python సమాధానాన్ని ఇస్తుంది |
| `prompt-adherence-offtopic` | ప్రత్యేకమైన కేక్ రెసిపీ పదాలను సమాధానంలో ఉపయోగించదు; ఇది నాణ్యత మూల్యాంకనం కాదు, ఒక ప్రాక్సీ మాత్రమే |
| `threading-turn-1/2` | సంభాషణ స్థితి టర్న్‌ల మధ్య దీని ద్వారా నిల్వ ఉంటుంది `previous_response_id` |

### CIలో అమలు చేయండి

ఈ [Foundry కోర్సు ధృవీకరణ వర్క్‌ఫ్లో](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
ఖాతా లేకుండానే Python ప్రవర్తన, ఫ్రంట్‌ఎండ్ బిల్డ్‌లు, విస్తరణ ప్యాకేజింగ్, డాక్యుమెంటేషన్‌ను తనిఖీ చేస్తుంది. చూడండి [నమూనాలను ధృవీకరించడం](../README.md#validate-the-samples) స్థానిక కమాండ్‌ల కోసం.
Azureకు కనెక్ట్ అయ్యే స్మోక్ టెస్ట్ వేరుగా ఉంటుంది: Actionsలో **Foundry course validation → Run
workflowను** ఎంచుకోండి `main`నుండి, `hosted` ఎంచుకుని, ఇప్పటికే ఉన్న ఏజెంట్‌ను దానికి సూచించండి. ఇది ఛార్జీ విధించే ప్రాంప్ట్‌లను పంపుతుంది;
రిసోర్స్‌లను విస్తరించదు.

ఈ రిపాజిటరీ **వేరియబుల్స్** మరియు **సీక్రెట్‌లను** స్మోక్ జాబ్ కోసం కాన్ఫిగర్ చేయండి:

| రకం | పేరు | విలువ |
|------|------|-------|
| వేరియబుల్ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| వేరియబుల్ | `HOSTED_AGENT_NAME` | విస్తరించిన ఏజెంట్ పేరు (ఉదా. `dev-onboarding` — మీ విస్తరణ పేరుతో సరిపోలాలి) |
| సీక్రెట్ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | దీని కోసం OIDC ఫెడరేటెడ్ ఐడెంటిటీ `azure/login` |

రన్నర్ ఐడెంటిటీకి **Foundry User** పాత్రను **Foundry ప్రాజెక్ట్ పరిధిలో** ఈ
నమూనా యొక్క Responses, conversation ఆపరేషన్‌ల కోసం అవసరం. ఈ పాత్రను గతంలో ఇలా పిలిచేవారు **Azure AI User**;
; పాత్ర ID మారలేదు. పేరు మార్పు అమలులో ఉన్నప్పుడు పాత్ర IDని ఉపయోగించండి:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### స్థానికంగా అమలు చేయండి

పుష్ చేయడానికి ముందు ఇదే క్యాటలాగ్‌ను అమలు చేయవచ్చు. పరిధి
`https://ai.azure.com/` కు స్కోప్ చేసిన డేటా-ప్లేన్ టోకెన్‌ను పొందండి; మీ విస్తరణకు రన్నర్‌ను సూచించండి:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

నిష్క్రమణ కోడ్‌లు: `0` అన్నీ విజయవంతమయ్యాయి, `1` ఒక నిర్ధారణ విఫలమైంది, `2` రన్నర్ లోపం (తప్పు క్యాటలాగ్ / టోకెన్).

## ఏమి ధృవీకరించబడింది

10 డిసెంబర్ 2026న తాత్కాలిక Microsoft Foundry ప్రాజెక్ట్‌లో `gpt-5.1` విస్తరణతో తనిఖీ చేయబడింది.

| దశ | ఫలితం |
|------|--------|
| `setup_vector_store.py` ఇండెక్సింగ్ కోసం వేచి ఉండి, ఆపై ఏజెంట్ employee-directory ప్రశ్నలకు సమాధానమిస్తుంది | ప్రత్యక్షంగా అమలు చేయండి |
| hosted agent స్థానికంగా అమలు: ఆధారాలతో కూడిన డైరెక్టరీ సమాధానం, కోడింగ్ సమాధానం | ప్రత్యక్షంగా అమలు చేయండి |
| ఎంపిక A సోర్స్ విస్తరణ, `show`, `doctor`, ఒక సెషన్‌లో రెండు ఇన్‌వొకేషన్‌లు; మొదటి టర్న్‌ను గుర్తుచేసుకుంటాయి | దీని మునుపటి బిల్డ్‌తో ప్రత్యక్షంగా అమలు చేయండి `azure.ai.agents` ఎక్స్‌టెన్షన్ (beta.22) మరియు మళ్లీ `azd` 1.40.2తో, అలాగే `azure.ai.agents` 1.3.1 |
| లోని స్మోక్ కేసులు `hosted-agent/tests/smoke-tests.json` విస్తరించిన ఏజెంట్‌పై | మొదటి రన్‌లో 7లో 6 విజయవంతమయ్యాయి, ఎందుకంటే ఏజెంట్ అంశానికి సంబంధం లేని అభ్యర్థనకు సమాధానమిచ్చింది. లోని పరిధి సూచనలను `main.py` మరింత కఠినతరం చేసిన తర్వాత, రెండు టూల్‌చెయిన్‌లలోనూ మళ్లీ అమలు చేసిన పరీక్షలు 7లో 7 విజయవంతమయ్యాయి |
| విస్తరించిన ఏజెంట్‌తో ChatKit బ్యాకెండ్: స్ట్రీమ్ చేసిన సమాధానం, రీస్టార్ట్ తర్వాత సంభాషణ పునరావృతం | మునుపటి ఎక్స్‌టెన్షన్ బిల్డ్‌తో మాత్రమే ప్రత్యక్షంగా అమలు. ఫ్రంట్‌ఎండ్‌ను బిల్డ్ చేశారు, కానీ బ్రౌజర్‌లో నడిపి పరీక్షించలేదు |
| `azd ai agent delete --force` | ప్రత్యక్షంగా అమలు; ఏజెంట్, దాని వెర్షన్‌లు తొలగించబడ్డాయి |
| ఆఫ్‌లైన్ పరీక్షలు (`hosted-agent` 2, `chatkit-server` 4), కంటైనర్ బిల్డ్ మరియు `/readiness` ప్రోబ్ | పరీక్షలు మరియు కంటైనర్ బిల్డ్ స్థానికంగా విజయవంతమయ్యాయి; `/readiness` HTTP 200ని అందించి, Docker హెల్త్ చెక్ కూడా విజయవంతమవుతుంది. ఇవి పుల్ రిక్వెస్ట్ CI చెక్‌లుగా కాన్ఫిగర్ చేయబడ్డాయి; తిరగరాసిన వర్క్‌ఫ్లో ఇంకా GitHubలో నడవలేదు |

**నడపలేదు:** ఎంపిక B (`deploy.py` మీ స్వంత రిజిస్ట్రీకి పుష్ చేసి, ఇమేజ్‌ను నమోదు చేయడం),
మాన్యువల్ GitHub Actions స్మోక్ జాబ్ మరియు GitHub-హోస్ట్ చేసిన CI కంటైనర్ బిల్డ్.

## ట్రబుల్‌షూటింగ్

### ఏజెంట్ స్పందించడం లేదు
- హోస్ట్ చేసిన ఏజెంట్ Microsoft Foundryలో డిప్లాయ్ చేయబడి, నడుస్తోందో నిర్ధారించండి
- తనిఖీ చేయండి `HOSTED_AGENT_NAME` మీ డిప్లాయ్‌మెంట్‌కు సరిపోతుందో, అలాగే విడుదల వెర్షన్ **సక్రియంగా ఉందో**

### వెక్టర్ స్టోర్ లోపాలు
- నిర్ధారించండి `VECTOR_STORE_ID` సరిగ్గా సెట్ చేయబడిందని
- వెక్టర్ స్టోర్‌లో ఉద్యోగుల డేటా ఉందో నిర్ధారించండి

### ప్రామాణీకరణ లోపాలు
- నడపండి `az login` ఆధారాలను రిఫ్రెష్ చేయడానికి
- Microsoft Foundry ప్రాజెక్ట్‌కు మీకు యాక్సెస్ ఉందని నిర్ధారించండి

## వనరులు

- [Microsoft Foundry హోస్ట్ చేసిన ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit స్వీయ-హోస్ట్ ఉదాహరణలు](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI స్మోక్ టెస్ట్ GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actionsతో Microsoft Foundry ఏజెంట్లకు స్మోక్ టెస్ట్ చేయండి (బ్లాగ్)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceలో ప్రాంప్ట్ ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ప్రాంప్ట్ ఏజెంట్లతో Microsoft Copilot harnessను ఉపయోగించండి (ప్రివ్యూ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ప్రకటన మరియు హోస్ట్ చేసిన ఏజెంట్ స్థితిస్థాపకత](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioలో Microsoft Copilot harness ద్వారా శక్తినొందిన ఏజెంట్లు](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot కోసం డిక్లరేటివ్ మరియు కస్టమ్ ఇంజిన్ ఏజెంట్లను పోల్చండి](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceతో Microsoft Agent Framework ఇంటిగ్రేషన్](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryలో పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## తదుపరి దశలు

ప్రత్యేకంగా **పరీక్షా ఏజెంట్‌ను**, నడపడానికి `azd ai agent show --output json` ప్రారంభించిన కాపీలో
నడిపే ముందు పేరును నిర్ధారించండి `azd ai agent delete --force`. ఇది తొలగిస్తుంది **అన్ని వెర్షన్‌లను**
మరియు ఏజెంట్ సెషన్‌లను ముగిస్తుంది. ఏవైనా పరీక్ష సంభాషణలు, ఉద్యోగుల డైరెక్టరీ
వెక్టర్ స్టోర్ **మరియు విడిగా అప్‌లోడ్ చేసిన దాని సోర్స్ ఫైల్‌ను** ఈ అభ్యాసం కోసం మీరే సృష్టించి ఉంటేనే తొలగించండి.
మీరు సృష్టించిన ఏవైనా ఇమేజ్‌లను తొలగించండి. ప్రత్యేక ల్యాబ్
రిసోర్స్ గ్రూప్‌లో భాగస్వామ్య ప్రాజెక్ట్‌లు, మోడల్‌లు లేదా డేటా ఏవీ లేవని నిర్ధారించిన తర్వాత మాత్రమే దాన్ని తొలగించండి. ఆపివేయండి
లోకల్ సర్వర్‌లను, తొలగించండి `chatkit-server/chatkit_onboarding.db` దాని ట్రాన్స్‌క్రిప్ట్ ఇకపై అవసరం లేకపోతే.

మీ ఏజెంట్ Microsoft నిర్వహించే మౌలిక సదుపాయాలపై నడుస్తుంది. సంస్థ-స్థాయి ప్రొడక్షన్‌కు తీసుకెళ్లడానికి —
దాని డేటా ఎక్కడ నిల్వ అవుతుందో నియంత్రించడం (డేటా సార్వభౌమత్వం, ప్రైవేట్ నెట్‌వర్కింగ్, మీ స్వంత Azure
Cosmos DB / Storage / AI Search) మరియు దాని టూల్‌లను నియంత్రించడం — వీటిని కొనసాగించడానికి
**[పాఠం 5: ప్రొడక్షన్ హోస్ట్ చేసిన ఏజెంట్లు](../lesson-5-hosted-agents-production/README.md)**, ఇది
వీటి మధ్య కీలకమైన వ్యత్యాసాన్ని వివరిస్తుంది **హోస్ట్ చేసిన ఏజెంట్లు** మరియు **కెపాబిలిటీ హోస్ట్‌లు**.

ఏజెంట్‌ను డిప్లాయ్ చేసిన తర్వాత, మీరు దీన్ని కూడా [రొటీన్‌లతో షెడ్యూల్ ప్రకారం నడపవచ్చు](../lesson-10-routines/README.md)
(ప్రివ్యూ) మరియు [ప్రొడక్షన్‌లో పర్యవేక్షించవచ్చు](../lesson-12-production-monitoring/README.md).
మార్పులను స్మోక్ టెస్ట్‌లు మరియు మూల్యాంకనాలతో గేట్ చేసి, పరీక్షించిన వెర్షన్‌ను ప్రమోట్ చేయడానికి, చూడండి
[పాఠం 13: ఏజెంట్ల కోసం CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->