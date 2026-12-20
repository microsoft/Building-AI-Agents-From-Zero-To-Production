# పాఠం 4: Microsoft Foundry Hosted Agents + ChatKitతో ఏజెంట్ డిప్లాయ్‌మెంట్

టూల్స్‌ను ఉపయోగించే ఏజెంట్‌ను Microsoft Foundryలో హోస్టెడ్ ఏజెంట్‌గా డిప్లాయ్ చేసి, దానితో సంభాషించడానికి ChatKit ఆధారిత ఫ్రంటెండ్‌ను ఎలా సృష్టించాలో ఈ పాఠం చూపిస్తుంది.

## ఆర్కిటెక్చర్

హోస్టెడ్ ఏజెంట్ ఒక **ఒకే `DevOnboardingAgent`** (దీనిపై నడుస్తుంది: `gpt-5.1`) ఇది రెండు హోస్టెడ్ టూల్స్‌ను ఉపయోగించి డెవలపర్ ఆన్‌బోర్డింగ్ ప్రశ్నలకు సమాధానమిస్తుంది: ఒకటి **File Search** టూల్, ఇది ఉద్యోగుల డైరెక్టరీ వెక్టర్ స్టోర్‌పై పనిచేస్తుంది; మరొకటి **Microsoft Learn MCP** టూల్. ChatKit React ఫ్రంటెండ్ FastAPI బ్యాకెండ్‌తో సంభాషిస్తుంది; అది Foundry ద్వారా ఏజెంట్‌ను పిలుస్తుంది: **Responses API**.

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

1. **Microsoft Foundry ప్రాజెక్ట్** హోస్టెడ్ ఏజెంట్లు మరియు మీరు ఉపయోగించే టూల్స్‌కు మద్దతు ఇచ్చే ప్రాంతంలో ఉండాలి
   (ఈ కోర్సులో North Central US ఉదాహరణగా ఉపయోగించబడింది; తనిఖీ చేయండి: [ప్రస్తుత లభ్యత](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ప్రామాణీకరించబడినది (`az login`)
3. **Azure Developer CLI** (`azd`) సిఫార్సు చేసిన డిప్లాయ్‌మెంట్ కోసం Microsoft Foundry ఎక్స్‌టెన్షన్‌తో సహా
4. **Python 3.13** హోస్టెడ్ రన్‌టైమ్ కోసం (ChatKit Python 3.12కు కూడా మద్దతు ఇస్తుంది), అలాగే **Node.js 22.12+** Vite కోసం
5. ఒక `gpt-5.1` డిప్లాయ్‌మెంట్ మరియు ఉద్యోగుల డైరెక్టరీ వెక్టర్ స్టోర్ **ఒకే ప్రాజెక్ట్‌లో ఉండాలి**. అవసరమైతే దీన్ని ఉపయోగించండి: [కోర్సు వెక్టర్ స్టోర్ సెటప్ స్క్రిప్ట్](../../../setup_vector_store.py) .
6. డిప్లాయ్ చేయడానికి **Foundry Project Manager** పాత్ర, అలాగే ఏజెంట్ గుర్తింపునకు తగిన మోడల్ మరియు టూల్ యాక్సెస్ అవసరం. చూడండి: [హోస్టెడ్ ఏజెంట్ అనుమతులు](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## త్వరిత ప్రారంభం

> **హోస్టెడ్ ఏజెంట్ ఎందుకు?** ప్రమ్ప్ట్ ఏజెంట్‌తో మోడల్, సూచనలు
> మరియు మద్దతు ఉన్న టూల్స్ కాన్ఫిగరేషన్‌ను Foundry నడుపుతుంది; హోస్టెడ్ ఏజెంట్ మీ స్వంత కోడ్ మరియు ఫ్రేమ్‌వర్క్‌ను నడుపుతుంది.
> ఈ కోర్సులో Microsoft Agent Framework ఆర్కెస్ట్రేషన్, డిపెండెన్సీలు మరియు భవిష్యత్తులో
> హ్యాండాఫ్‌ల యాజమాన్యం మీ వద్దే ఉంటుంది; Foundry హోస్టింగ్‌ను నిర్వహిస్తుంది.
> దిగువ డిప్లాయ్‌మెంట్ ఒకే టూల్-ఉపయోగించే ఆన్‌బోర్డింగ్ ఏజెంట్‌తో మొదలవుతుంది; పాఠాలు 2–3లోని పూర్తి బహుళ-ఏజెంట్
> వర్క్‌ఫ్లోతో కాదు.
> మళ్లీ చూడండి: [పాఠం 1లో ఏజెంట్ రకాన్ని ఎంచుకోవడం](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> మీ స్వంత వినియోగ సందర్భానికి రన్‌టైమ్ ఎంచుకునే ముందు.

### 1. ఎన్విరాన్‌మెంట్ వేరియబుల్స్‌ను సెటప్ చేయండి

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. హోస్టెడ్ ఏజెంట్‌ను డిప్లాయ్ చేయండి

**ఎంపిక A: దీనితో సోర్స్‌ను డిప్లాయ్ చేయండి: `azd` (సిఫార్సు చేయబడింది; Docker లేదా రిజిస్ట్రీ అవసరం లేదు).** ఇక్కడ ప్రారంభించండి:
`lesson-4-agentdeployment`. మానిఫెస్ట్ ఇప్పటికే ఉన్న ప్రాజెక్ట్ మరియు మోడల్‌ను ఉపయోగిస్తుంది; కేవలం ఈ నమూనాను అమలు చేయడానికి
కొత్త ప్రాజెక్ట్‌ను ప్రొవిజన్ చేయవద్దు. దీనితో: `azd` 1.40.2 మరియు `azure.ai.agents` 1.3.1
ఎక్స్‌టెన్షన్‌తో, నాన్-ఇంటరాక్టివ్ Python స్కాఫోల్డ్ డిఫాల్ట్‌గా కోడ్ డిప్లాయ్‌మెంట్‌ను ఎంచుకుంటుంది. ఇక్కడ టెంప్లేట్
ఇప్పటికే దాన్ని ఎంచుకుంది: `codeConfiguration` Python 3.13ను నిర్దేశిస్తుంది మరియు `main.py`. `azd deploy` అప్‌లోడ్ చేస్తుంది
రిమోట్ బిల్డ్ కోసం సోర్స్‌ను; ఇది పక్కనున్న Dockerfileను బిల్డ్ **చేయదు** . సేవ యొక్క
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) అప్‌లోడ్ నుంచి వర్చువల్ ఎన్విరాన్‌మెంట్, `.env` ఫైళ్లు మరియు
ఇతర స్థానిక ఆర్టిఫాక్ట్‌లను మినహాయిస్తుంది. డిప్లాయ్‌మెంట్లు మరియు ఇన్‌వొకేషన్‌లకు ఛార్జీలు వర్తించవచ్చు.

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

దీని కోసం కొత్త టార్గెట్ డైరెక్టరీని ఉపయోగించండి: `init`; ఆ తర్వాత `azd` కమాండ్‌లను ఆ ప్రారంభించిన కాపీలో అమలు చేసి, ఏజెంట్ మార్పులను అందులోనే చేయండి.
దీని కోసం ప్రాజెక్ట్ **రిసోర్స్ IDని** ఉపయోగించండి: `--project-id`, దాని HTTPS API ఎండ్‌పాయింట్‌ను కాదు.
డిప్లాయ్‌మెంట్ ఈ ఎన్విరాన్‌మెంట్‌ను చదువుతుంది: `azd` , మీ పాఠంలోని **కాదు** ఈ ఫైల్‌ను: `.env`. Foundry దీన్ని ఇంజెక్ట్ చేస్తుంది: `FOUNDRY_PROJECT_ENDPOINT`;
మానిఫెస్ట్ మోడల్ మరియు వెక్టర్ స్టోర్ విలువలను అందిస్తుంది. మీ వెర్షన్ ఇలా చూపించే వరకు వేచి ఉండండి:
**యాక్టివ్**, తర్వాత పాఠంలోని `HOSTED_AGENT_NAME` లో `.env` విలువను **డిప్లాయ్ చేసిన ఏజెంట్ పేరు**
గా సెట్ చేయండి; దాన్ని ఇక్కడి నుంచి తీసుకోండి: `show`. వేరొకరి ఏజెంట్ పేరును మళ్లీ ఉపయోగిస్తే వారి ఏజెంట్‌కు కొత్త వెర్షన్ సృష్టించబడుతుంది.
ఎండ్‌పాయింట్, సెషన్ ఫైళ్లు మరియు లాగ్‌లను పరిశీలించడానికి చూడండి: [డిప్లాయ్ చేసిన హోస్టెడ్
ఏజెంట్‌ను నిర్వహించడం](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ఇది కూడా చూడండి: [Agent Frameworkతో హోస్టింగ్](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ఎంపిక B: మీ స్వంత Linux కంటైనర్‌ను నమోదు చేయండి.** ఇప్పటికే ఉన్న రిజిస్ట్రీని ఉపయోగించండి. మీకు పుష్ యాక్సెస్ అవసరం,
అలాగే Foundry ప్రాజెక్ట్ మేనేజ్డ్ ఐడెంటిటీకి **AcrPull** (లేదా **Container Registry Repository
Reader** పాత్ర ABAC ప్రారంభించబడిన రిజిస్ట్రీపై అవసరం). చూడండి: [కంటైనర్ అవసరాలు మరియు అనుమతులు](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
పాఠంలోని `IMAGE_URI` లో `.env` విలువను రిజిస్ట్రీ లాగిన్ సర్వర్, రిపోజిటరీ మరియు ప్రత్యేక ట్యాగ్‌కు సెట్ చేయండి.
ఇక్కడి నుంచి: `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

నమోదైన ప్రతి వెర్షన్‌ను Foundry స్వయంచాలకంగా ప్రొవిజన్ చేస్తుంది. ఐచ్ఛికమైన [రిజిస్ట్రీ Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ACR మరియు రిసోర్స్ గ్రూప్‌ను మాత్రమే సృష్టిస్తుంది; Foundryని కాన్ఫిగర్ చేయదు లేదా రిజిస్ట్రీ పాత్రలను కేటాయించదు.

### 3. ChatKit బ్యాకెండ్‌ను ప్రారంభించండి

రిపోజిటరీ రూట్‌లోని **కొత్త టెర్మినల్‌లో**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

సర్వర్ దీన్ని లోడ్ చేస్తుంది: `../.env`. సందర్శించండి: `http://127.0.0.1:8001/health` స్థానికంగా సిద్ధంగా ఉందో లేదో తనిఖీ చేయడానికి,
Foundryని పిలవకుండానే. మీరు సందేశాన్ని పంపినప్పుడు ఇది మీ డెవలపర్ గుర్తింపును, పేరు పేర్కొన్న ఏజెంట్ డిఫాల్ట్ విడుదలను ఉపయోగిస్తుంది.
ChatKit తన స్వంత స్థానిక SQLite ట్రాన్‌స్క్రిప్ట్‌ను ఉంచుతుంది మరియు ఇటీవలి సందేశాలను
ప్రతి టర్న్‌తో పంపుతుంది.

### 4. ChatKit ఫ్రంటెండ్‌ను ప్రారంభించండి

రిపోజిటరీ రూట్‌లోని మరో **కొత్త టెర్మినల్‌లో**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

తెరవండి: `http://localhost:3000`. Vite దీన్ని ప్రాక్సీ చేస్తుంది: `/chatkit` దీనికి: `127.0.0.1:8001`; మీరు బ్యాకెండ్ పోర్ట్‌ను మార్చితే,
Viteను ప్రారంభించేటప్పుడు దీన్ని సెట్ చేయండి: `BACKEND_URL` . రెండు సర్వర్లు కూడా **ఒకే వినియోగదారు కోసం స్థానిక డెమోలు**.
. బ్యాకెండ్ ఈ రకమైన అభ్యర్థనలను మాత్రమే అంగీకరిస్తుంది: `/chatkit` , అవి ఖచ్చితంగా ఈ బ్రౌజర్ ఆరిజిన్ నుంచి రావాలి:
`http://localhost:3000` మరియు ఈ కంటెంట్ రకాన్ని కలిగి ఉండాలి: `application/json` . Origin లేని,
`null`, లేదా వేరే Origin ఉన్న అభ్యర్థనలు తిరస్కరించబడతాయి; ఆరిజిన్ లేని కమాండ్-లైన్ API కాల్స్ కూడా ఇందులో ఉంటాయి.
ఈ బ్రౌజర్ అభ్యర్థన తనిఖీలు ప్రామాణీకరణ కావు.
ప్రాక్సీ లేదా బ్యాకెండ్‌ను ఇతర వినియోగదారులకు అందుబాటులో ఉంచవద్దు. ప్రొడక్షన్‌కు ప్రామాణీకరణ, వినియోగదారు-నిర్దిష్ట
స్టోర్ సందర్భం, ఒకే ఆరిజిన్ ఉన్న `/chatkit` రూట్ మరియు ఫ్రంటెండ్ బిల్డ్ సమయంలో నమోదిత పబ్లిక్ `VITE_CHATKIT_API_DOMAIN_KEY`
అవసరం. బ్రౌజర్‌కు OpenAI ChatKit CDN యాక్సెస్ కూడా అవసరం.

### 5. అప్లికేషన్‌ను పరీక్షించండి

తెరవండి: `http://localhost:3000` మీ బ్రౌజర్‌లో, ఈ ప్రశ్నలను ప్రయత్నించండి:

**ఉద్యోగుల శోధన:**
- "నేను ఇక్కడ కొత్తగా చేరాను! ! ఎవరైనా Microsoftలో పనిచేశారా?"
- "Azure Functionsలో ఎవరికి అనుభవం ఉంది?"

**అభ్యాస వనరులు:**
- "Kubernetes కోసం ఒక అభ్యాస మార్గాన్ని సృష్టించండి"
- "క్లౌడ్ ఆర్కిటెక్చర్ కోసం నేను ఏ సర్టిఫికేషన్‌లను పొందాలి?"

**కోడింగ్ సహాయం:**
- "CosmosDBకి కనెక్ట్ కావడానికి Python కోడ్ రాయడంలో సహాయపడండి"
- "Azure Functionను ఎలా సృష్టించాలో చూపించండి"

**రెండు టూల్స్‌కు సంబంధించిన ప్రశ్నలు:**
- "నేను క్లౌడ్ ఇంజినీర్‌గా ప్రారంభిస్తున్నాను. నేను ఎవరిని సంప్రదించాలి, ఏమి నేర్చుకోవాలి?"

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

## ఏజెంట్ మరియు దాని టూల్స్

హోస్టెడ్ ఏజెంట్ ఒక **ఒకే ఏజెంట్** (`DevOnboardingAgent`, ఇది ఇక్కడ నిర్వచించబడింది: `hosted-agent/main.py`) ఇది మూడు ఆన్‌బోర్డింగ్ రంగాలను నిర్వహిస్తుంది. వేర్వేరు ఉప-ఏజెంట్లను ఆర్కెస్ట్రేట్ చేయకుండా, ప్రతి సామర్థ్యాన్ని ఒక టూల్‌గా అందిస్తుంది (లేదా నేరుగా మోడల్‌పై ఆధారపడుతుంది):

| సామర్థ్యం | ఎలా నిర్వహించబడుతుంది | టూల్ |
|-----------|------------------|------|
| **ఉద్యోగుల శోధన & పరిచయాలు** | ఉద్యోగుల డైరెక్టరీ వెక్టర్ స్టోర్‌పై Foundry హోస్టెడ్ File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **అభ్యాసం & శిక్షణ** | Microsoft Learn MCP సర్వర్ (హోస్టెడ్ MCP టూల్) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **కోడింగ్ సహాయం** | దీని ద్వారా నేరుగా నిర్వహించబడుతుంది: `gpt-5.1` మోడల్ — బాహ్య టూల్ లేదు | — |

ఏజెంట్ దీని ద్వారా సృష్టించబడుతుంది: `Agent(client=client, ...)` మరియు పోర్ట్ 8088లో దీని ద్వారా అందించబడుతుంది:
`ResponsesHostServer(agent).run()`. హోస్ట్ అడాప్టర్ Responses చరిత్రను నిర్వహిస్తుంది; అంతర్గత మోడల్
క్లయింట్ మరో నకిలీ ట్రాన్‌స్క్రిప్ట్‌ను నిల్వ చేయదు.

> **డిజైన్ గమనిక.** ఈ పాఠం మునుపటి డ్రాఫ్ట్‌లలో `HandoffBuilder` బహుళ-ఏజెంట్ వర్క్‌ఫ్లో (ట్రయాజ్ → నిపుణులు)ఉపయోగించబడింది. అందించిన ఏజెంట్ ఒకే టూల్-ఉపయోగించే ఏజెంట్; ఆన్‌బోర్డింగ్ తరహా ప్రశ్నోత్తరాల కోసం దీన్ని డిప్లాయ్ చేయడం, అర్థం చేసుకోవడం సులభం. బహుళ-ఏజెంట్ ఆర్కెస్ట్రేషన్ మరియు హ్యాండాఫ్‌ల ఉదాహరణ కోసం పాఠం 2 మరియు పాఠం 3 చూడండి.

## హోస్టెడ్ ఏజెంట్ స్మోక్ టెస్టింగ్ (CI గేట్)

హోస్టెడ్ ఏజెంట్‌ను "విజయవంతంగా" డిప్లాయ్ చేయడం వల్ల కంట్రోల్ ప్లేన్ నిర్వచనాన్ని
అంగీకరించిందని మాత్రమే తెలుస్తుంది — ఏజెంట్ నిజంగా సమాధానమిస్తుందని అది **నిరూపించదు** . డిపెండెన్సీ లేకపోవడం,
తప్పు మోడల్ రూటింగ్ లేదా గడువు ముగిసిన కనెక్షన్ వల్ల ఏజెంట్ స్థితి సరిగ్గా కనిపించినా స్పందించకపోవచ్చు.

ఈ పాఠంలో తేలికైన **స్మోక్ టెస్ట్** అందించబడింది; ఇది డిప్లాయ్‌మెంట్ తర్వాత వేగవంతమైన, తక్కువ ఖర్చుతో కూడిన
గేట్‌గా పనిచేస్తుంది. ఇది [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Actionను ఉపయోగించి ఏజెంట్ Foundry **Responses** ఎండ్‌పాయింట్‌కు ప్రమ్ప్ట్‌లను POST చేస్తుంది
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
మరియు తిరిగి వచ్చిన టెక్స్ట్‌ను ధ్రువీకరిస్తుంది. ఇది విఫలమైన డిప్లాయ్‌మెంట్లు, ప్రామాణీకరణ లోపాలు,
సిస్టమ్ ప్రమ్ప్ట్‌లో అనూహ్య మార్పులు మరియు థ్రెడింగ్ వైఫల్యాలను కొన్ని సెకన్లలో గుర్తిస్తుంది.

> స్మోక్ టెస్టులు **ప్రత్యామ్నాయం కావు** ఇక్కడి పూర్తి మూల్యాంకనాలకు:
> [పాఠం 3](../lesson-3-agent-evals/README.md) — అవి వాటికి పూరకంగా ఉంటాయి. స్మోక్ టెస్టులు
> ఈ ప్రశ్నకు సమాధానమిస్తాయి: *"ఏజెంట్‌ను చేరుకోగలమా, అది స్పందిస్తోందా, ప్రాథమిక ప్రమ్ప్ట్ అంచనాలను అనుసరిస్తోందా?"*;
> మూల్యాంకనాలు ఈ ప్రశ్నకు సమాధానమిస్తాయి: *"సమాధానం ఎంత బాగుంది?"*. . ప్రతి డిప్లాయ్‌మెంట్‌లో తక్కువ ఖర్చుతో కూడిన గేట్‌ను అమలు చేయండి.

### ఏమి పరీక్షించబడుతుంది

కేటలాగ్ ఇక్కడ ఉంది: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ఇది ఏజెంట్ మూడు రంగాలతో పాటు ప్రమ్ప్ట్‌కు కట్టుబడి ఉండటం మరియు బహుళ-టర్న్ థ్రెడింగ్‌ను పరీక్షిస్తుంది:

| పరీక్ష | ఏమి ధ్రువీకరిస్తుంది |
|------|------------------|
| `reachability` | ఏజెంట్ ఖాళీ కాని, పరిధికి సంబంధించిన టెక్స్ట్‌తో స్పందిస్తుంది |
| `employee-search` | ఫైల్ శోధన రంగం చెల్లుబాటు అయ్యే దీన్ని అందిస్తుంది: `200` (సమాధానం డేటాపై ఆధారపడి ఉంటుంది) |
| `learning-path` | అభ్యాస రంగం అంశాన్ని పునరుద్ఘాటించి, మార్గం తరహా సమాధానాన్ని ఇస్తుంది |
| `coding-assistance` | కోడింగ్ రంగం కోడ్ రూపంలో Python సమాధానాన్ని ఇస్తుంది |
| `prompt-adherence-offtopic` | సమాధానం నిర్దిష్ట కేక్ రెసిపీ పదాలను నివారిస్తుంది; ఇది సూచన మాత్రమే, నాణ్యత మూల్యాంకనం కాదు |
| `threading-turn-1/2` | టర్న్‌ల మధ్య సంభాషణ స్థితి దీని ద్వారా నిలుపుకోబడుతుంది: `previous_response_id` |

### CIలో అమలు చేయండి

ఈ [Foundry కోర్సు ధ్రువీకరణ వర్క్‌ఫ్లో](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure ఖాతా లేకుండానే Python ప్రవర్తన, ఫ్రంటెండ్ బిల్డ్‌లు, డిప్లాయ్‌మెంట్ ప్యాకేజింగ్ మరియు డాక్యుమెంటేషన్‌ను తనిఖీ చేస్తుంది.
స్థానిక కమాండ్‌ల కోసం చూడండి: [నమూనాలను ధ్రువీకరించడం](../README.md#validate-the-samples) .
Azureకు అనుసంధానమైన స్మోక్ టెస్ట్ వేరుగా ఉంటుంది: Actionsలో **Foundry course validation → Run
workflow** ఎంచుకుని, దీనిపై: `main`, దీన్ని ఎంచుకోండి: `hosted` మరియు ఇప్పటికే ఉన్న ఏజెంట్‌ను సూచించండి. ఇది ఛార్జీలు వర్తించే ప్రమ్ప్ట్‌లను పంపుతుంది;
రిసోర్స్‌లను డిప్లాయ్ చేయదు.

స్మోక్ జాబ్ కోసం ఈ రిపోజిటరీ **వేరియబుల్స్** మరియు **సీక్రెట్లను** కాన్ఫిగర్ చేయండి:

| రకం | పేరు | విలువ |
|------|------|-------|
| వేరియబుల్ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| వేరియబుల్ | `HOSTED_AGENT_NAME` | డిప్లాయ్ చేసిన ఏజెంట్ పేరు (ఉదా. `dev-onboarding` — మీ డిప్లాయ్‌మెంట్‌తో సరిపోలాలి) |
| సీక్రెట్ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | దీని కోసం OIDC ఫెడరేటెడ్ ఐడెంటిటీ: `azure/login` |

ఈ నమూనా Responses మరియు సంభాషణ ఆపరేషన్ల కోసం రన్నర్ గుర్తింపునకు **Foundry User** పాత్ర **Foundry ప్రాజెక్ట్ స్కోప్‌లో** అవసరం.
ఈ పాత్రను గతంలో **Azure AI User**;
అని పిలిచేవారు; దాని పాత్ర ID మారలేదు. పేరు మార్పు అమలవుతున్న సమయంలో పాత్ర IDని ఉపయోగించండి:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### స్థానికంగా అమలు చేయండి

పుష్ చేయడానికి ముందు ఇదే కేటలాగ్‌ను అమలు చేయవచ్చు. దీనికి స్కోప్ చేయబడిన డేటా-ప్లేన్ టోకెన్‌ను పొందండి:
`https://ai.azure.com/` మరియు రన్నర్‌ను మీ డిప్లాయ్‌మెంట్‌కు సూచించండి:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

ఎగ్జిట్ కోడ్‌లు: `0` అన్నీ ఉత్తీర్ణమయ్యాయి, `1` ఒక అసర్షన్ విఫలమైంది, `2` రన్నర్ లోపం (చెల్లని కేటలాగ్ / టోకెన్).

## ఏమి ధ్రువీకరించబడింది

10 డిసెంబర్ 2026న తాత్కాలిక Microsoft Foundry ప్రాజెక్ట్‌లోని `gpt-5.1` డిప్లాయ్‌మెంట్‌తో తనిఖీ చేయబడింది.

| దశ | ఫలితం |
|------|--------|
| `setup_vector_store.py` ఇండెక్సింగ్ కోసం వేచి ఉంటుంది, ఆపై ఏజెంట్ ఉద్యోగుల డైరెక్టరీ ప్రశ్నలకు సమాధానమిస్తుంది | లైవ్‌లో అమలు చేయబడింది |
| హోస్టెడ్ ఏజెంట్ స్థానికంగా అమలు చేయబడింది: డైరెక్టరీ ఆధారిత సమాధానం మరియు కోడింగ్ సమాధానం | లైవ్‌లో అమలు చేయబడింది |
| ఎంపిక A సోర్స్ డిప్లాయ్‌మెంట్, `show`, `doctor`, ఒకే సెషన్‌లో మొదటి టర్న్‌ను గుర్తుంచుకునే రెండు ఇన్‌వొకేషన్‌లు | దీని మునుపటి బిల్డ్‌తో లైవ్‌లో అమలు చేయబడింది: `azure.ai.agents` ఎక్స్‌టెన్షన్ (beta.22) మరియు మళ్లీ వీటితో: `azd` 1.40.2 మరియు `azure.ai.agents` 1.3.1 |
| ఇక్కడి స్మోక్ కేసులు: `hosted-agent/tests/smoke-tests.json` డిప్లాయ్ చేసిన ఏజెంట్‌పై | ఏజెంట్ సంబంధం లేని అభ్యర్థనకు సమాధానమివ్వడంతో మొదటి అమలులో 7లో 6 ఉత్తీర్ణమయ్యాయి. ఇక్కడి పరిధి సూచనలు: `main.py` మరింత కట్టుదిట్టం చేయబడ్డాయి; ఆ తర్వాత పునఃపరీక్షలో రెండు టూల్‌చైన్‌లపైనా 7కి 7 ఉత్తీర్ణమయ్యాయి |
| నియోగించిన ఏజెంట్‌తో ChatKit బ్యాకెండ్: స్ట్రీమ్ చేసిన ప్రత్యుత్తరం, పునఃప్రారంభం తర్వాత సంభాషణ పునరావృతం | మునుపటి ఎక్స్‌టెన్షన్ బిల్డ్‌తో మాత్రమే లైవ్‌లో రన్ చేయండి. ఫ్రంట్‌ఎండ్‌ను బిల్డ్ చేశారు, కానీ బ్రౌజర్ ద్వారా పరీక్షించలేదు |
| `azd ai agent delete --force` | లైవ్‌లో రన్ చేయండి; ఏజెంట్‌ను, దాని వెర్షన్‌లను తొలగించారు |
| ఆఫ్‌లైన్ పరీక్షలు (`hosted-agent` 2, `chatkit-server` 4), కంటైనర్ బిల్డ్ మరియు `/readiness` ప్రోబ్ | పరీక్షలు, కంటైనర్ బిల్డ్ స్థానికంగా విజయవంతమయ్యాయి; `/readiness` HTTP 200ను అందించి, Docker హెల్త్ చెక్‌లో ఉత్తీర్ణమవుతుంది. వీటిని పుల్ రిక్వెస్ట్ CI తనిఖీలుగా కాన్ఫిగర్ చేశారు; తిరిగి రాసిన వర్క్‌ఫ్లో ఇంకా GitHubలో రన్ కాలేదు |

**రన్ చేయలేదు:** ఎంపిక B (`deploy.py` మీ స్వంత రిజిస్ట్రీకి పుష్ చేసి, ఇమేజ్‌ను నమోదు చేయడం), అలాగే
మాన్యువల్ GitHub Actions స్మోక్ జాబ్, GitHubలో హోస్ట్ చేసిన CI కంటైనర్ బిల్డ్.

## ట్రబుల్‌షూటింగ్

### ఏజెంట్ స్పందించడం లేదు
- హోస్ట్ చేసిన ఏజెంట్ Microsoft Foundryలో డిప్లాయ్ చేయబడి, రన్ అవుతోందని నిర్ధారించండి
- తనిఖీ చేయండి `HOSTED_AGENT_NAME` మీ డిప్లాయ్‌మెంట్‌కు సరిపోతుందని, విడుదల వెర్షన్ **సక్రియంగా ఉందని**

### వెక్టర్ స్టోర్ లోపాలు
- నిర్ధారించండి `VECTOR_STORE_ID` సరిగ్గా సెట్ అయిందని
- వెక్టర్ స్టోర్‌లో ఉద్యోగుల డేటా ఉందని నిర్ధారించండి

### ప్రామాణీకరణ లోపాలు
- రన్ చేయండి `az login` ఆధారాలను రిఫ్రెష్ చేయడానికి
- Microsoft Foundry ప్రాజెక్ట్‌ను యాక్సెస్ చేయగలరని నిర్ధారించండి

## వనరులు

- [Microsoft Foundry హోస్ట్ చేసిన ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit స్వీయ-హోస్టింగ్ ఉదాహరణలు](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actionsతో Microsoft Foundry ఏజెంట్ల స్మోక్ టెస్ట్ (బ్లాగ్)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceలో ప్రాంప్ట్ ఏజెంట్లు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ప్రాంప్ట్ ఏజెంట్లతో Microsoft Copilot హార్నెస్‌ను ఉపయోగించండి (ప్రివ్యూ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot హార్నెస్ ప్రకటన మరియు హోస్ట్ చేసిన ఏజెంట్‌ల స్థిరత్వం](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioలో Microsoft Copilot హార్నెస్‌తో పనిచేసే ఏజెంట్లు](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot కోసం డిక్లరేటివ్, కస్టమ్ ఇంజిన్ ఏజెంట్లను పోల్చండి](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceతో Microsoft Agent Framework సమన్వయం](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryలో పాత్ర-ఆధారిత యాక్సెస్ నియంత్రణ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## తదుపరి దశలు

ఒక ప్రత్యేకమైన పరీక్షా **ఏజెంట్**, రన్ చేయడానికి `azd ai agent show --output json` ప్రారంభించిన కాపీలో
రన్ చేయడానికి ముందు పేరును నిర్ధారించండి `azd ai agent delete --force`. ఇది తొలగిస్తుంది **అన్ని వెర్షన్‌లను**
మరియు ఏజెంట్ సెషన్‌లను ముగిస్తుంది. ఏవైనా పరీక్షా సంభాషణలు, ఉద్యోగుల డైరెక్టరీ
వెక్టర్ స్టోర్ **మరియు దానికి విడిగా అప్‌లోడ్ చేసిన మూల ఫైల్‌ను తొలగించండి** ఈ అభ్యాసం కోసం మీరు వాటిని సృష్టించినట్లయితే మాత్రమే.
మీరు సృష్టించిన ఏవైనా ఇమేజ్‌లను తొలగించండి. ప్రత్యేక ల్యాబ్
రిసోర్స్ గ్రూప్‌లో భాగస్వామ్య ప్రాజెక్ట్‌లు, మోడల్‌లు లేదా డేటా లేవని నిర్ధారించిన తర్వాతే దాన్ని తొలగించండి. మీ
స్థానిక సర్వర్‌లను ఆపి, తొలగించండి `chatkit-server/chatkit_onboarding.db` దాని ట్రాన్స్‌క్రిప్ట్ ఇక అవసరం లేకపోతే.

మీ ఏజెంట్ Microsoft నిర్వహించే మౌలిక సదుపాయాలపై రన్ అవుతుంది. ఎంటర్‌ప్రైజ్ ప్రొడక్షన్‌కు తీసుకెళ్లడానికి —
దాని డేటా ఎక్కడ నిల్వ ఉంటుందో నియంత్రించడం (డేటా సార్వభౌమత్వం, మీ స్వంత Azureను ఉపయోగించే ప్రైవేట్ నెట్‌వర్కింగ్
Cosmos DB / Storage / AI Search) మరియు దాని టూల్స్‌ను నిర్వహించడం — కొనసాగించండి:
**[పాఠం 5: ప్రొడక్షన్ హోస్ట్ చేసిన ఏజెంట్లు](../lesson-5-hosted-agents-production/README.md)**, ఇది
మధ్య ఉన్న కీలకమైన తేడాను వివరిస్తుంది **హోస్ట్ చేసిన ఏజెంట్లు** మరియు **సామర్థ్య హోస్ట్‌లు**.

ఏజెంట్‌ను డిప్లాయ్ చేసిన తర్వాత, మీరు దీన్ని కూడా [రొటీన్‌లతో షెడ్యూల్ ప్రకారం రన్ చేయవచ్చు](../lesson-10-routines/README.md)
(ప్రివ్యూ) మరియు [ప్రొడక్షన్‌లో పర్యవేక్షించవచ్చు](../lesson-12-production-monitoring/README.md).
స్మోక్ టెస్ట్‌లు, మూల్యాంకనాలతో మార్పులను నియంత్రించి, పరీక్షించిన వెర్షన్‌ను ప్రమోట్ చేయడానికి, చూడండి
[పాఠం 13: CI/ఏజెంట్ల కోసం CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->