# പാഠം 4: Microsoft Foundry Hosted Agents, ChatKit എന്നിവ ഉപയോഗിച്ചുള്ള ഏജന്റ് വിന്യാസം

ടൂളുകൾ ഉപയോഗിക്കുന്ന ഒരു ഏജന്റിനെ Microsoft Foundry-യിൽ ഹോസ്റ്റഡ് ഏജന്റായി വിന്യസിക്കുന്നതും അതുമായി സംവദിക്കാൻ ChatKit അടിസ്ഥാനമാക്കിയ ഫ്രണ്ടെൻഡ് സൃഷ്ടിക്കുന്നതും ഈ പാഠത്തിൽ കാണിക്കുന്നു.

## ആർക്കിടെക്ചർ

ഹോസ്റ്റഡ് ഏജന്റ് ഒരു **ഒറ്റ `DevOnboardingAgent`** (ഇതിൽ പ്രവർത്തിക്കുന്നു: `gpt-5.1`) രണ്ട് ഹോസ്റ്റഡ് ടൂളുകൾ ഉപയോഗിച്ച് ഡെവലപ്പർ ഓൺബോർഡിങ് ചോദ്യങ്ങൾക്ക് ഉത്തരം നൽകുന്നു: ഒന്ന് **File Search** ജീവനക്കാരുടെ ഡയറക്ടറി വെക്റ്റർ സ്റ്റോറിൽ തിരയുന്ന ടൂൾ, മറ്റൊന്ന് **Microsoft Learn MCP** ടൂൾ. ChatKit React ഫ്രണ്ടെൻഡ് ഒരു FastAPI ബാക്കെൻഡുമായി ആശയവിനിമയം നടത്തുന്നു; അത് Foundry വഴി ഏജന്റിനെ വിളിക്കുന്നത് **Responses API ഉപയോഗിച്ചാണ്**.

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

## മുൻവ്യവസ്ഥകൾ

1. **Microsoft Foundry പ്രോജക്റ്റ്** ഹോസ്റ്റഡ് ഏജന്റുകളെയും നിങ്ങൾ ഉപയോഗിക്കുന്ന ടൂളുകളെയും പിന്തുണയ്ക്കുന്ന ഒരു റീജിയനിൽ ഉണ്ടായിരിക്കണം
   (കോഴ്സിലെ ഉദാഹരണം North Central US ആണ്; പരിശോധിക്കുക [നിലവിലെ ലഭ്യത](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** പ്രാമാണീകരിച്ചിരിക്കണം (`az login`)
3. **Azure Developer CLI** (`azd`) ശുപാർശ ചെയ്യുന്ന വിന്യാസത്തിനായി Microsoft Foundry എക്സ്റ്റൻഷനോടുകൂടിയത്
4. **Python 3.13** ഹോസ്റ്റഡ് റൺടൈമിനായി (ChatKit Python 3.12-നെയും പിന്തുണയ്ക്കുന്നു), കൂടാതെ **Node.js 22.12+** Vite-നായി
5. ഒരു `gpt-5.1` വിന്യാസവും ജീവനക്കാരുടെ ഡയറക്ടറി വെക്റ്റർ സ്റ്റോറും **ഒരേ പ്രോജക്റ്റിൽ**. ആവശ്യമെങ്കിൽ ഉപയോഗിക്കുക: [കോഴ്സിലെ വെക്റ്റർ സ്റ്റോർ സജ്ജീകരണ സ്ക്രിപ്റ്റ്](../../../setup_vector_store.py) എന്നത്.
6. വിന്യസിക്കാൻ **Foundry Project Manager** റോളും ഏജന്റിന്റെ ഐഡന്റിറ്റിക്ക് അനുയോജ്യമായ മോഡൽ, ടൂൾ ആക്സസും ആവശ്യമാണ്. കാണുക: [ഹോസ്റ്റഡ് ഏജന്റ് അനുമതികൾ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ദ്രുതാരംഭം

> **എന്തുകൊണ്ട് ഹോസ്റ്റഡ് ഏജന്റ്?** ഒരു പ്രോംപ്റ്റ് ഏജന്റ് മോഡൽ, നിർദ്ദേശങ്ങൾ,
> പിന്തുണയുള്ള ടൂളുകൾ എന്നിവയുടെ കോൺഫിഗറേഷൻ Foundry-യെ പ്രവർത്തിപ്പിക്കാൻ അനുവദിക്കുന്നു; ഹോസ്റ്റഡ് ഏജന്റ് നിങ്ങളുടെ സ്വന്തം കോഡും ഫ്രെയിംവർക്കും പ്രവർത്തിപ്പിക്കുന്നു.
> ഈ കോഴ്സിൽ Microsoft Agent Framework ഓർക്കസ്ട്രേഷൻ, ഡിപെൻഡൻസികൾ, ഭാവിയിലെ
> കൈമാറ്റങ്ങൾ എന്നിവയുടെ നിയന്ത്രണം നിലനിർത്തുമ്പോൾ Foundry ഹോസ്റ്റിങ് കൈകാര്യം ചെയ്യുന്നു.
> താഴെയുള്ള വിന്യാസം പാഠങ്ങൾ 2–3-ലെ സമ്പൂർണ മൾട്ടി-ഏജന്റ്
> വർക്ക്ഫ്ലോയ്ക്ക് പകരം ടൂളുകൾ ഉപയോഗിക്കുന്ന ഒരു ഓൺബോർഡിങ് ഏജന്റിൽ നിന്നാണ് തുടങ്ങുന്നത്.
> വീണ്ടും പരിശോധിക്കുക: [പാഠം 1-ൽ ഏജന്റ് തരം തിരഞ്ഞെടുക്കൽ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> നിങ്ങളുടെ സാഹചര്യത്തിന് റൺടൈം തിരഞ്ഞെടുക്കുന്നതിന് മുമ്പ്.

### 1. എൻവയോൺമെന്റ് വേരിയബിളുകൾ സജ്ജീകരിക്കുക

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ഹോസ്റ്റഡ് ഏജന്റ് വിന്യസിക്കുക

**ഓപ്ഷൻ A: ഇതുപയോഗിച്ച് സോഴ്സ് വിന്യസിക്കുക: `azd` (ശുപാർശ ചെയ്യുന്നത്; Docker അല്ലെങ്കിൽ രജിസ്ട്രി ആവശ്യമില്ല).** ഇവിടെ തുടങ്ങുക:
`lesson-4-agentdeployment`. മാനിഫെസ്റ്റ് നിലവിലുള്ള പ്രോജക്റ്റും മോഡലും ഉപയോഗിക്കുന്നു;
ഈ സാമ്പിൾ പ്രവർത്തിപ്പിക്കാൻ മാത്രം പുതിയൊരു പ്രോജക്റ്റ് പ്രൊവിഷൻ ചെയ്യരുത്. ഇവിടെ `azd` 1.40.2-ഉം `azure.ai.agents` 1.3.1
എക്സ്റ്റൻഷനും ഉപയോഗിക്കുമ്പോൾ, നോൺ-ഇന്ററാക്ടീവ് Python സ്കാഫോൾഡ് സ്ഥിരസ്ഥിതിയായി കോഡ് വിന്യാസം തിരഞ്ഞെടുക്കുന്നു. ഈ ടെംപ്ലേറ്റ്
അത് ഇതിനകം തിരഞ്ഞെടുക്കുന്നുണ്ട്: `codeConfiguration` Python 3.13 വ്യക്തമാക്കുന്നു, `main.py`. `azd deploy` അപ്‌ലോഡ് ചെയ്യുന്നത്
റിമോട്ട് ബിൽഡിനായുള്ള സോഴ്സാണ്; തൊട്ടടുത്തുള്ള Dockerfile **അല്ല** ബിൽഡ് ചെയ്യുന്നത്. സർവീസിന്റെ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) വെർച്വൽ എൻവയോൺമെന്റ്, `.env` ഫയലുകൾ,
മറ്റ് ലോക്കൽ ആർട്ടിഫാക്റ്റുകൾ എന്നിവ അപ്‌ലോഡിൽ നിന്ന് ഒഴിവാക്കുന്നു. വിന്യാസങ്ങൾക്കും ഏജന്റ് വിളികൾക്കും നിരക്ക് ഈടാക്കാം.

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

ഇതിനായി പുതിയൊരു ടാർഗെറ്റ് ഡയറക്ടറി ഉപയോഗിക്കുക: `init`; പിന്നീടുള്ള `azd` കമാൻഡുകൾ പ്രവർത്തിപ്പിക്കുന്നതും ഏജന്റ് മാറ്റങ്ങൾ വരുത്തുന്നതും ആ
ഇനിഷ്യലൈസ് ചെയ്ത പകർപ്പിൽ ആയിരിക്കണം. പ്രോജക്റ്റിന്റെ **റിസോഴ്സ് ID** ഇതിനായി ഉപയോഗിക്കുക: `--project-id`, അതിന്റെ HTTPS API എൻഡ്‌പോയിന്റ് അല്ല.
വിന്യാസം വായിക്കുന്നത് `azd` എൻവയോൺമെന്റാണ്; **അല്ല** നിങ്ങളുടെ പാഠത്തിലെ `.env`. Foundry ഇൻജക്റ്റ് ചെയ്യുന്നു: `FOUNDRY_PROJECT_ENDPOINT`;
മാനിഫെസ്റ്റ് മോഡലിന്റെയും വെക്റ്റർ സ്റ്റോറിന്റെയും മൂല്യങ്ങൾ നൽകുന്നു. നിങ്ങളുടെ വേർഷന്റെ നില ഇതാകുന്നതുവരെ കാത്തിരിക്കുക:
**സജീവം**, തുടർന്ന് പാഠത്തിലെ `HOSTED_AGENT_NAME` ഇതിന്റെ മൂല്യം `.env` ഇതിൽ നിന്നുള്ള **വിന്യസിച്ച ഏജന്റിന്റെ പേരായി**
സജ്ജമാക്കുക: `show`. മറ്റൊരാളുടെ ഏജന്റ് പേര് വീണ്ടും ഉപയോഗിച്ചാൽ അവരുടെ ഏജന്റിന്റെ ഒരു വേർഷൻ സൃഷ്ടിക്കപ്പെടും.
എൻഡ്‌പോയിന്റ്, സെഷൻ ഫയലുകൾ, ലോഗുകൾ എന്നിവ പരിശോധിക്കാൻ കാണുക: [വിന്യസിച്ച ഹോസ്റ്റഡ്
ഏജന്റ് പ്രവർത്തിപ്പിക്കൽ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ഇതും കാണുക: [Agent Framework ഉപയോഗിച്ചുള്ള ഹോസ്റ്റിങ്](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ഓപ്ഷൻ B: നിങ്ങളുടെ സ്വന്തം Linux കണ്ടെയ്നർ രജിസ്റ്റർ ചെയ്യുക.** നിലവിലുള്ള ഒരു രജിസ്ട്രി ഉപയോഗിക്കുക. നിങ്ങൾക്ക് പുഷ് ആക്സസ് ആവശ്യമാണ്,
Foundry പ്രോജക്റ്റിന്റെ മാനേജ്ഡ് ഐഡന്റിറ്റിക്ക് **AcrPull** (അല്ലെങ്കിൽ **Container Registry Repository
Reader** ABAC പ്രവർത്തനക്ഷമമാക്കിയ രജിസ്ട്രിയിൽ ആവശ്യമാണ്). കാണുക: [കണ്ടെയ്നർ ആവശ്യകതകളും അനുമതികളും](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
പാഠത്തിലെ `IMAGE_URI` ഇതിന്റെ മൂല്യം `.env` രജിസ്ട്രി ലോഗിൻ സെർവർ, റിപ്പോസിറ്ററി, അതുല്യമായ ടാഗ് എന്നിവയായി സജ്ജമാക്കുക.
ഇവിടെ നിന്ന്: `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

രജിസ്റ്റർ ചെയ്ത ഓരോ വേർഷനും Foundry സ്വയമേവ പ്രൊവിഷൻ ചെയ്യുന്നു. ഐച്ഛികമായ [രജിസ്ട്രി Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ഒരു ACR-ഉം റിസോഴ്സ് ഗ്രൂപ്പും മാത്രം സൃഷ്ടിക്കുന്നു; അത് Foundry കോൺഫിഗർ ചെയ്യുകയോ രജിസ്ട്രി റോളുകൾ നൽകുകയോ ചെയ്യുന്നില്ല.

### 3. ChatKit ബാക്കെൻഡ് ആരംഭിക്കുക

ഒരു **റിപ്പോസിറ്ററി റൂട്ടിലെ പുതിയ ടെർമിനലിൽ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

സെർവർ ലോഡ് ചെയ്യുന്നത് `../.env`. സന്ദർശിക്കുക: `http://127.0.0.1:8001/health` Foundry-യെ വിളിക്കാതെ ലോക്കൽ സന്നദ്ധത പരിശോധിക്കാൻ
എന്നത്. നിങ്ങൾ സന്ദേശം അയയ്ക്കുമ്പോൾ അത് നിങ്ങളുടെ ഡെവലപ്പർ ഐഡന്റിറ്റിയും പേരിട്ട ഏജന്റിന്റെ ഡിഫോൾട്ട് റിലീസും
ഉപയോഗിക്കുന്നു. ChatKit സ്വന്തം ലോക്കൽ SQLite സംഭാഷണ രേഖ സൂക്ഷിക്കുകയും സമീപകാല സന്ദേശങ്ങൾ
ഓരോ ടേണിലും അയയ്ക്കുകയും ചെയ്യുന്നു.

### 4. ChatKit ഫ്രണ്ടെൻഡ് ആരംഭിക്കുക

മറ്റൊരു **റിപ്പോസിറ്ററി റൂട്ടിലെ പുതിയ ടെർമിനലിൽ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

തുറക്കുക: `http://localhost:3000`. Vite പ്രോക്സി ചെയ്യുന്നത് `/chatkit` ഇതിലേക്കാണ്: `127.0.0.1:8001`; നിങ്ങൾ
ബാക്കെൻഡ് പോർട്ട് മാറ്റുകയാണെങ്കിൽ, Vite ആരംഭിക്കുമ്പോൾ സജ്ജമാക്കുക: `BACKEND_URL` . രണ്ട് സെർവറുകളും **ഒറ്റ ഉപയോക്താവിനുള്ള ലോക്കൽ ഡെമോകളാണ്**.
ബാക്കെൻഡ് സ്വീകരിക്കുന്നത് `/chatkit` അഭ്യർത്ഥനകൾ ഈ കൃത്യമായ ബ്രൗസർ ഒറിജിനിൽ നിന്ന് മാത്രം:
`http://localhost:3000` അതോടൊപ്പം `application/json` കണ്ടന്റ് ടൈപ്പും വേണം. Origin ഇല്ലാത്തതോ
`null`ആയതോ വ്യത്യസ്തമായതോ ആയ അഭ്യർത്ഥനകൾ നിരസിക്കപ്പെടും; ഒറിജിൻ ഇല്ലാത്ത കമാൻഡ്-ലൈൻ API കോളുകളും ഇതിൽ ഉൾപ്പെടുന്നു.
ഈ ബ്രൗസർ അഭ്യർത്ഥനാ പരിശോധനകൾ പ്രാമാണീകരണമല്ല.
പ്രോക്സിയോ ബാക്കെൻഡോ മറ്റ് ഉപയോക്താക്കൾക്ക് തുറന്നുകൊടുക്കരുത്. പ്രൊഡക്ഷന് പ്രാമാണീകരണം, ഉപയോക്തൃ-നിർദ്ദിഷ്ട
സ്റ്റോർ കോൺടെക്സ്റ്റ്, ഒരേ ഒറിജിനിലുള്ള `/chatkit` റൂട്ട്, ഫ്രണ്ടെൻഡ് ബിൽഡ് സമയത്ത് രജിസ്റ്റർ ചെയ്ത പൊതു `VITE_CHATKIT_API_DOMAIN_KEY`
എന്നിവ ആവശ്യമാണ്. ബ്രൗസറിന് OpenAI ChatKit CDN-ലേക്കും ആക്സസ് ആവശ്യമാണ്.

### 5. ആപ്ലിക്കേഷൻ പരിശോധിക്കുക

തുറക്കുക: `http://localhost:3000` നിങ്ങളുടെ ബ്രൗസറിൽ തുടർന്ന് ഈ ചോദ്യങ്ങൾ പരീക്ഷിക്കുക:

**ജീവനക്കാരെ തിരയൽ:**
- "ഞാൻ ഇവിടെ പുതിയ ആളാണ്!! Microsoft-ൽ ജോലി ചെയ്തിട്ടുള്ള ആരെങ്കിലുമുണ്ടോ?"
- "Azure Functions-ൽ ആർക്കാണ് പരിചയമുള്ളത്?"

**പഠന വിഭവങ്ങൾ:**
- "Kubernetes-നായി ഒരു പഠനപാത സൃഷ്ടിക്കുക"
- "ക്ലൗഡ് ആർക്കിടെക്ചറിനായി ഞാൻ ഏതൊക്കെ സർട്ടിഫിക്കേഷനുകൾ നേടണം?"

**കോഡിങ് സഹായം:**
- "CosmosDB-യിലേക്ക് കണക്റ്റ് ചെയ്യാൻ Python കോഡ് എഴുതാൻ എന്നെ സഹായിക്കൂ"
- "ഒരു Azure Function എങ്ങനെ സൃഷ്ടിക്കാമെന്ന് കാണിക്കൂ"

**രണ്ട് ടൂളുകൾ ഉൾപ്പെടുന്ന ചോദ്യങ്ങൾ:**
- "ഞാൻ ഒരു ക്ലൗഡ് എഞ്ചിനീയറായി തുടങ്ങുകയാണ്. ആരുമായാണ് ബന്ധപ്പെടേണ്ടത്, എന്താണ് പഠിക്കേണ്ടത്?"

## പ്രോജക്റ്റ് ഘടന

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

## ഏജന്റും അതിന്റെ ടൂളുകളും

ഹോസ്റ്റഡ് ഏജന്റ് ഒരു **ഒറ്റ ഏജന്റാണ്** (`DevOnboardingAgent`, ഇതിൽ നിർവചിച്ചിരിക്കുന്നു: `hosted-agent/main.py`) അത് മൂന്ന് ഓൺബോർഡിങ് മേഖലകൾ കൈകാര്യം ചെയ്യുന്നു. പ്രത്യേക സബ്-ഏജന്റുകളെ ഓർക്കസ്ട്രേറ്റ് ചെയ്യുന്നതിനുപകരം ഓരോ കഴിവും ഒരു ടൂളായി ലഭ്യമാക്കുന്നു (അല്ലെങ്കിൽ മോഡലിനെ നേരിട്ട് ആശ്രയിക്കുന്നു):

| കഴിവ് | കൈകാര്യം ചെയ്യുന്ന രീതി | ടൂൾ |
|-----------|------------------|------|
| **ജീവനക്കാരെ തിരയലും ബന്ധങ്ങളും** | ജീവനക്കാരുടെ ഡയറക്ടറി വെക്റ്റർ സ്റ്റോറിൽ തിരയുന്ന Foundry ഹോസ്റ്റഡ് File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **പഠനവും പരിശീലനവും** | Microsoft Learn MCP സെർവർ (ഹോസ്റ്റഡ് MCP ടൂൾ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **കോഡിങ് സഹായം** | നേരിട്ട് കൈകാര്യം ചെയ്യുന്നത് `gpt-5.1` മോഡൽ — ബാഹ്യ ടൂളില്ല | — |

ഏജന്റ് സൃഷ്ടിക്കുന്നത് ഇതുപയോഗിച്ചാണ്: `Agent(client=client, ...)` പോർട്ട് 8088-ൽ ഇത് ഉപയോഗിച്ച് ലഭ്യമാക്കുകയും ചെയ്യുന്നു:
`ResponsesHostServer(agent).run()`. ഹോസ്റ്റ് അഡാപ്റ്റർ Responses ചരിത്രം കൈകാര്യം ചെയ്യുന്നു; ഉള്ളിലെ മോഡൽ
ക്ലയന്റ് സംഭാഷണത്തിന്റെ മറ്റൊരു പകർപ്പ് സൂക്ഷിക്കുന്നില്ല.

> **ഡിസൈൻ കുറിപ്പ്.** ഈ പാഠത്തിന്റെ മുൻ ഡ്രാഫ്റ്റുകളിൽ ഒരു `HandoffBuilder` മൾട്ടി-ഏജന്റ് വർക്ക്ഫ്ലോ ഉപയോഗിച്ചിരുന്നു (ട്രയാജ് → സ്പെഷ്യലിസ്റ്റുകൾ). ലഭ്യമാക്കിയ ഏജന്റ് ടൂളുകൾ ഉപയോഗിക്കുന്ന ഒറ്റ ഏജന്റാണ്; ഓൺബോർഡിങ് ചോദ്യോത്തരങ്ങൾക്കായി ഇത് വിന്യസിക്കാനും മനസ്സിലാക്കാനും ലളിതമാണ്. മൾട്ടി-ഏജന്റ് ഓർക്കസ്ട്രേഷന്റെയും കൈമാറ്റങ്ങളുടെയും ഉദാഹരണത്തിന് പാഠം 2-ഉം പാഠം 3-ഉം കാണുക.

## ഹോസ്റ്റഡ് ഏജന്റിന്റെ സ്മോക്ക് ടെസ്റ്റിങ് (CI ഗേറ്റ്)

ഒരു ഹോസ്റ്റഡ് ഏജന്റ് "വിജയകരമായി" വിന്യസിക്കുന്നത് കൺട്രോൾ പ്ലെയിൻ
നിർവചനം സ്വീകരിച്ചു എന്നു മാത്രമേ തെളിയിക്കൂ — ഏജന്റ് യഥാർഥത്തിൽ ഉത്തരം നൽകുന്നുവെന്ന് **തെളിയിക്കില്ല** . നഷ്ടമായ ഡിപെൻഡൻസി,
തെറ്റായ മോഡൽ റൂട്ടിങ് അല്ലെങ്കിൽ കാലഹരണപ്പെട്ട കണക്ഷൻ എന്നിവ കാരണം വിജയകരമെന്നു കാണിക്കുന്നെങ്കിലും പ്രതികരിക്കാത്ത ഏജന്റ് ഉണ്ടാകാം.

ഈ പാഠത്തിൽ ഭാരം കുറഞ്ഞ ഒരു **സ്മോക്ക് ടെസ്റ്റ്** ഉൾപ്പെടുത്തിയിട്ടുണ്ട്; വിന്യാസശേഷം വേഗത്തിലും കുറഞ്ഞ ചെലവിലും പ്രവർത്തിക്കുന്ന
ഗേറ്റാണിത്. ഇത് ഉപയോഗിക്കുന്നത് [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ആണ്; ഏജന്റിന്റെ Foundry **Responses** എൻഡ്‌പോയിന്റിലേക്ക്
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
പ്രോംപ്റ്റുകൾ POST ചെയ്ത് തിരികെ ലഭിക്കുന്ന ടെക്സ്റ്റ് പരിശോധിക്കുന്നു. തകരാറുള്ള വിന്യാസങ്ങൾ, പ്രാമാണീകരണത്തിലെ തിരിച്ചടികൾ,
സിസ്റ്റം പ്രോംപ്റ്റിലെ വ്യതിചലനം, ത്രെഡിങ് തകരാറുകൾ എന്നിവ സെക്കൻഡുകൾക്കുള്ളിൽ കണ്ടെത്തുന്നു.

> സ്മോക്ക് ടെസ്റ്റുകൾ **പകരമല്ല** ഇതിലെ സമ്പൂർണ മൂല്യനിർണയങ്ങൾക്ക്:
> [പാഠം 3](../lesson-3-agent-evals/README.md) — അവ പരസ്പരപൂരകങ്ങളാണ്. സ്മോക്ക് ടെസ്റ്റുകൾ
> ഉത്തരം നൽകുന്നത് *"ഏജന്റിനെ ബന്ധപ്പെടാനാകുന്നുണ്ടോ, അത് പ്രതികരിക്കുന്നുണ്ടോ, അടിസ്ഥാന പ്രോംപ്റ്റ് പ്രതീക്ഷകൾ പാലിക്കുന്നുണ്ടോ?"*;
> മൂല്യനിർണയങ്ങൾ ഉത്തരം നൽകുന്നത് *"പ്രതികരണം എത്രത്തോളം നല്ലതാണ്?"*. ഓരോ വിന്യാസത്തിലും കുറഞ്ഞ ചെലവിലുള്ള ഗേറ്റ് പ്രവർത്തിപ്പിക്കുക.

### എന്തെല്ലാം പരിശോധിക്കുന്നു

കാറ്റലോഗ് സ്ഥിതിചെയ്യുന്നത് ഇവിടെ: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
അത് ഏജന്റിന്റെ മൂന്ന് മേഖലകളും പ്രോംപ്റ്റ് പാലിക്കലും മൾട്ടി-ടേൺ ത്രെഡിങ്ങും പരിശോധിക്കുന്നു:

| ടെസ്റ്റ് | പരിശോധിക്കുന്നത് |
|------|------------------|
| `reachability` | ഏജന്റ് ശൂന്യമല്ലാത്തതും പരിധിക്കുള്ളിലുള്ളതുമായ ടെക്സ്റ്റ് ഉപയോഗിച്ച് പ്രതികരിക്കുന്നു |
| `employee-search` | ഫയൽ തിരയൽ മേഖല തൃപ്തികരമായ `200` (മറുപടി ഡാറ്റയെ ആശ്രയിച്ചിരിക്കുന്നു) |
| `learning-path` | പഠന മേഖല വിഷയം ആവർത്തിക്കുകയും ഒരു പഠനപാതയുടെ രൂപത്തിലുള്ള ഉത്തരം നൽകുകയും ചെയ്യുന്നു |
| `coding-assistance` | കോഡിങ് മേഖല കോഡിന്റെ രൂപത്തിലുള്ള Python ഉത്തരം നൽകുന്നു |
| `prompt-adherence-offtopic` | മറുപടിയിൽ കേക്ക് റെസിപ്പിയുമായി ബന്ധപ്പെട്ട നിർദ്ദിഷ്ട പദങ്ങൾ ഒഴിവാക്കുന്നു; ഇത് ഒരു പ്രോക്സി പരിശോധനയാണ്, ഗുണനിലവാര മൂല്യനിർണയമല്ല |
| `threading-turn-1/2` | ടേണുകൾക്കിടയിൽ സംഭാഷണാവസ്ഥ നിലനിർത്തുന്നത് ഇതുവഴിയാണ്: `previous_response_id` |

### CI-യിൽ പ്രവർത്തിപ്പിക്കുക

ഈ [Foundry കോഴ്സ് വാലിഡേഷൻ വർക്ക്ഫ്ലോ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure അക്കൗണ്ട് ഇല്ലാതെ Python പെരുമാറ്റം, ഫ്രണ്ടെൻഡ് ബിൽഡുകൾ, വിന്യാസ പാക്കേജിങ്, ഡോക്യുമെന്റേഷൻ എന്നിവ
പരിശോധിക്കുന്നു. കാണുക: [സാമ്പിളുകൾ വാലിഡേറ്റ് ചെയ്യുക](../README.md#validate-the-samples) ലോക്കൽ കമാൻഡുകൾക്കായി.
Azure-ലേക്ക് കണക്റ്റുചെയ്ത സ്മോക്ക് ടെസ്റ്റ് വേറെയാണ്: Actions-ൽ തിരഞ്ഞെടുക്കുക **Foundry course validation → Run
workflow** ഇവിടെ: `main`, തിരഞ്ഞെടുക്കുക `hosted` തുടർന്ന് നിലവിലുള്ള ഒരു ഏജന്റിനെ അതിലേക്ക് ചൂണ്ടുക. ഇത് നിരക്ക് ഈടാക്കുന്ന പ്രോംപ്റ്റുകൾ അയയ്ക്കും;
റിസോഴ്സുകൾ വിന്യസിക്കില്ല.

സ്മോക്ക് ജോബിനായി ഈ റിപ്പോസിറ്ററി **വേരിയബിളുകളും** കൂടാതെ **സീക്രട്ടുകളും** കോൺഫിഗർ ചെയ്യുക:

| തരം | പേര് | മൂല്യം |
|------|------|-------|
| വേരിയബിൾ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| വേരിയബിൾ | `HOSTED_AGENT_NAME` | വിന്യസിച്ച ഏജന്റിന്റെ പേര് (ഉദാ. `dev-onboarding` — നിങ്ങളുടെ വിന്യാസവുമായി പൊരുത്തപ്പെടണം) |
| സീക്രട്ട് | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ഇതിനായുള്ള OIDC ഫെഡറേറ്റഡ് ഐഡന്റിറ്റി: `azure/login` |

റണ്ണർ ഐഡന്റിറ്റിക്ക് **Foundry User** റോൾ ആവശ്യമാണ്; അത് **Foundry പ്രോജക്റ്റ് സ്കോപ്പിൽ** ഈ
സാമ്പിളിന്റെ Responses, സംഭാഷണ പ്രവർത്തനങ്ങൾക്കാണ്. ഈ റോൾ മുമ്പ് അറിയപ്പെട്ടിരുന്നത് **Azure AI User**;
എന്നാണ്; അതിന്റെ റോൾ ID മാറിയിട്ടില്ല. പേര് മാറ്റം നടപ്പാക്കുന്ന സമയത്ത് റോൾ ID ഉപയോഗിക്കുക:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ലോക്കലായി പ്രവർത്തിപ്പിക്കുക

പുഷ് ചെയ്യുന്നതിനുമുമ്പ് ഇതേ കാറ്റലോഗ് പ്രവർത്തിപ്പിക്കാം. ഇതിലേക്ക് സ്കോപ്പ് ചെയ്ത ഡാറ്റാ-പ്ലെയിൻ ടോക്കൺ നേടുക:
`https://ai.azure.com/` തുടർന്ന് റണ്ണർ നിങ്ങളുടെ വിന്യാസത്തിലേക്ക് ചൂണ്ടുക:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

എക്സിറ്റ് കോഡുകൾ: `0` എല്ലാം വിജയിച്ചു, `1` ഒരു അസേർഷൻ പരാജയപ്പെട്ടു, `2` റണ്ണർ പിശക് (തെറ്റായ കാറ്റലോഗ് / ടോക്കൺ).

## എന്താണ് വാലിഡേറ്റ് ചെയ്തിരിക്കുന്നത്

2026 ഡിസംബർ 10-ന് താൽക്കാലിക Microsoft Foundry പ്രോജക്റ്റിൽ ഇത് പരിശോധിച്ചു; അതിൽ ഒരു `gpt-5.1` വിന്യാസം ഉണ്ടായിരുന്നു.

| ഘട്ടം | ഫലം |
|------|--------|
| `setup_vector_store.py` ഇൻഡക്സിങ് പൂർത്തിയാകാൻ കാത്തിരിക്കുന്നു, തുടർന്ന് ഏജന്റ് ജീവനക്കാരുടെ ഡയറക്ടറി ചോദ്യങ്ങൾക്ക് ഉത്തരം നൽകുന്നു | ലൈവായി പ്രവർത്തിപ്പിച്ചു |
| ഹോസ്റ്റഡ് ഏജന്റ് ലോക്കലായി പ്രവർത്തിപ്പിച്ചു: ഡയറക്ടറിയെ അടിസ്ഥാനമാക്കിയ ഉത്തരവും ഒരു കോഡിങ് ഉത്തരവും | ലൈവായി പ്രവർത്തിപ്പിച്ചു |
| ഓപ്ഷൻ A സോഴ്സ് വിന്യാസം, `show`, `doctor`, ഒരേ സെഷനിൽ ആദ്യ ടേൺ ഓർക്കുന്ന രണ്ട് ഏജന്റ് വിളികൾ | ഇതിന്റെ മുൻ ബിൽഡ് ഉപയോഗിച്ച് ലൈവായി പ്രവർത്തിപ്പിച്ചു: `azure.ai.agents` എക്സ്റ്റൻഷൻ (beta.22) തുടർന്ന് ഇതുപയോഗിച്ചും: `azd` 1.40.2, കൂടാതെ `azure.ai.agents` 1.3.1 |
| ഇതിലെ സ്മോക്ക് കേസുകൾ `hosted-agent/tests/smoke-tests.json` വിന്യസിച്ച ഏജന്റിനെതിരെ | ഏജന്റ് വിഷയത്തിന് പുറത്തുള്ള അഭ്യർത്ഥനയ്ക്ക് ഉത്തരം നൽകിയതിനാൽ ആദ്യ റണ്ണിൽ 7-ൽ 6 എണ്ണം വിജയിച്ചു. ഇതിലെ സ്കോപ്പ് നിർദ്ദേശങ്ങൾ `main.py` കൂടുതൽ കർശനമാക്കിയശേഷം വീണ്ടും പ്രവർത്തിപ്പിച്ചപ്പോൾ രണ്ട് ടൂൾചെയിനുകളിലും 7-ൽ 7 എണ്ണം വിജയിച്ചു |
| ഡിപ്ലോയ് ചെയ്ത ഏജന്റിനെതിരായ ChatKit ബാക്ക്‌എൻഡ്: സ്ട്രീം ചെയ്യുന്ന മറുപടി, പുനരാരംഭിച്ചതിന് ശേഷമുള്ള സംഭാഷണ പുനഃപ്രദർശനം | മുമ്പ് നിർമ്മിച്ച എക്സ്റ്റൻഷൻ ബിൽഡ് മാത്രം ഉപയോഗിച്ച് ലൈവായി പ്രവർത്തിപ്പിക്കുക. ഫ്രണ്ട്എൻഡ് നിർമ്മിച്ചതാണ്, ബ്രൗസറിലൂടെ പ്രവർത്തിപ്പിച്ച് പരിശോധിച്ചതല്ല |
| `azd ai agent delete --force` | ലൈവായി പ്രവർത്തിപ്പിക്കുക; ഏജന്റും അതിന്റെ പതിപ്പുകളും നീക്കം ചെയ്തു |
| ഓഫ്‌ലൈൻ പരിശോധനകൾ (`hosted-agent` 2, `chatkit-server` 4), കണ്ടെയ്‌നർ ബിൽഡും `/readiness` പ്രോബ് | പരിശോധനകളും കണ്ടെയ്‌നർ ബിൽഡും ലോക്കലായി വിജയിക്കുന്നു; `/readiness` HTTP 200 നൽകുകയും Docker ഹെൽത്ത് ചെക്ക് വിജയിക്കുകയും ചെയ്യുന്നു. ഇവ പുൾ-റിക്വസ്റ്റ് CI ചെക്കുകളായി ക്രമീകരിച്ചിട്ടുണ്ട്; പുനഃരചിച്ച വർക്ക്ഫ്ലോ ഇതുവരെ GitHub-ൽ പ്രവർത്തിപ്പിച്ചിട്ടില്ല |

**പ്രവർത്തിപ്പിച്ചിട്ടില്ല:** ഓപ്ഷൻ B (`deploy.py` നിങ്ങളുടെ സ്വന്തം രജിസ്ട്രിയിലേക്ക് പുഷ് ചെയ്ത് ഇമേജ് രജിസ്റ്റർ ചെയ്യുക), തുടർന്ന്
കൈകൊണ്ട് പ്രവർത്തിപ്പിക്കുന്ന GitHub Actions സ്മോക്ക് ജോലിയും GitHub-ൽ ഹോസ്റ്റ് ചെയ്യുന്ന CI കണ്ടെയ്‌നർ ബിൽഡും.

## പ്രശ്നപരിഹാരം

### ഏജന്റ് പ്രതികരിക്കുന്നില്ല
- ഹോസ്റ്റ് ചെയ്ത ഏജന്റ് Microsoft Foundry-യിൽ ഡിപ്ലോയ് ചെയ്തിട്ടുണ്ടെന്നും പ്രവർത്തിക്കുന്നുണ്ടെന്നും പരിശോധിക്കുക
- ഉറപ്പാക്കുക `HOSTED_AGENT_NAME` നിങ്ങളുടെ ഡിപ്ലോയ്‌മെന്റുമായി പൊരുത്തപ്പെടുന്നുവെന്നും ഒരു റിലീസ് പതിപ്പ് **സജീവമാണെന്നും**

### വെക്റ്റർ സ്റ്റോർ പിശകുകൾ
- ഉറപ്പാക്കുക `VECTOR_STORE_ID` ശരിയായി സജ്ജീകരിച്ചിട്ടുണ്ടെന്ന്
- വെക്റ്റർ സ്റ്റോറിൽ ജീവനക്കാരുടെ ഡാറ്റയുണ്ടെന്ന് പരിശോധിക്കുക

### പ്രാമാണീകരണ പിശകുകൾ
- പ്രവർത്തിപ്പിക്കുക `az login` ക്രെഡൻഷ്യലുകൾ പുതുക്കാൻ
- Microsoft Foundry പ്രോജക്റ്റിലേക്ക് നിങ്ങൾക്ക് ആക്‌സസ് ഉണ്ടെന്ന് ഉറപ്പാക്കുക

## വിഭവങ്ങൾ

- [Microsoft Foundry ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit സ്വയം ഹോസ്റ്റ് ചെയ്യുന്ന ഉദാഹരണങ്ങൾ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ഉപയോഗിച്ച് Microsoft Foundry ഏജന്റുകളിൽ സ്മോക്ക് ടെസ്റ്റ് നടത്തുക (ബ്ലോഗ്)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service അവലോകനം](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-ലെ പ്രോംപ്റ്റ് ഏജന്റുകൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [പ്രോംപ്റ്റ് ഏജന്റുകൾക്കൊപ്പം Microsoft Copilot ഹാർണസ് ഉപയോഗിക്കുക (പ്രിവ്യൂ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ഹാർണസിനെക്കുറിച്ചുള്ള അറിയിപ്പും ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളുടെ പ്രതിരോധശേഷിയും](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-യിലെ Microsoft Copilot ഹാർണസ് ഉപയോഗിച്ച് പ്രവർത്തിക്കുന്ന ഏജന്റുകൾ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-നുള്ള ഡിക്ലറേറ്റീവ് ഏജന്റുകളെയും കസ്റ്റം എഞ്ചിൻ ഏജന്റുകളെയും താരതമ്യം ചെയ്യുക](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-നൊപ്പം Microsoft Agent Framework സംയോജനം](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-യിലെ റോൾ-അധിഷ്ഠിത ആക്‌സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## അടുത്ത ഘട്ടങ്ങൾ

ഒരു **പ്രത്യേക ടെസ്റ്റ് ഏജന്റിനായി**, പ്രവർത്തിപ്പിക്കുക `azd ai agent show --output json` ആരംഭിച്ച് തയ്യാറാക്കിയ പകർപ്പിൽ
പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് പേര് സ്ഥിരീകരിക്കുക `azd ai agent delete --force`. ഇത് നീക്കം ചെയ്യുന്നത് **എല്ലാ പതിപ്പുകളും**
ഏജന്റിന്റെ സെഷനുകളും അവസാനിപ്പിക്കുന്നു. ടെസ്റ്റ് സംഭാഷണങ്ങളും ജീവനക്കാരുടെ ഡയറക്ടറി
വെക്റ്റർ സ്റ്റോറും **അതിലേക്ക് പ്രത്യേകം അപ്‌ലോഡ് ചെയ്ത സോഴ്‌സ് ഫയലും** ഈ അഭ്യാസത്തിനായി നിങ്ങൾ സൃഷ്ടിച്ചതാണെങ്കിൽ മാത്രം നീക്കം ചെയ്യുക.
നിങ്ങൾ സൃഷ്ടിച്ച ഇമേജുകൾ നീക്കം ചെയ്യുക. പ്രത്യേക ലാബ്
റിസോഴ്‌സ് ഗ്രൂപ്പിൽ പങ്കിട്ട പ്രോജക്റ്റുകളോ മോഡലുകളോ ഡാറ്റയോ ഇല്ലെന്ന് സ്ഥിരീകരിച്ചശേഷം മാത്രം അത് ഇല്ലാതാക്കുക. നിർത്തുക
ലോക്കൽ സെർവറുകൾ നിർത്തി ഇല്ലാതാക്കുക `chatkit-server/chatkit_onboarding.db` അതിന്റെ ട്രാൻസ്ക്രിപ്റ്റ് ഇനി ആവശ്യമില്ലെങ്കിൽ.

നിങ്ങളുടെ ഏജന്റ് Microsoft നിയന്ത്രിക്കുന്ന ഇൻഫ്രാസ്ട്രക്ചറിലാണ് പ്രവർത്തിക്കുന്നത്. എന്റർപ്രൈസ് പ്രൊഡക്ഷനിലേക്ക് കൊണ്ടുപോകാൻ —
അതിന്റെ ഡാറ്റ എവിടെയാണ് സൂക്ഷിക്കുന്നതെന്ന് നിയന്ത്രിക്കൽ (ഡാറ്റാ പരമാധികാരം, സ്വകാര്യ നെറ്റ്‌വർക്കിംഗ്, സ്വന്തം Azure സേവനങ്ങൾ ഉപയോഗിക്കൽ
Cosmos DB / Storage / AI Search) അതിന്റെ ടൂളുകൾ നിയന്ത്രിക്കൽ — എന്നിവയ്ക്കായി തുടരുക
**[പാഠം 5: പ്രൊഡക്ഷൻ ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ](../lesson-5-hosted-agents-production/README.md)**, ഇത്
ഇവ തമ്മിലുള്ള നിർണായക വ്യത്യാസം വിശദീകരിക്കുന്നു: **ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ** എന്നും **കപ്പബിലിറ്റി ഹോസ്റ്റുകൾ**.

ഏജന്റ് ഡിപ്ലോയ് ചെയ്തുകഴിഞ്ഞാൽ, നിങ്ങൾക്ക് ഇതും ചെയ്യാം [റൂട്ടീനുകൾ ഉപയോഗിച്ച് ഷെഡ്യൂൾ പ്രകാരം പ്രവർത്തിപ്പിക്കുക](../lesson-10-routines/README.md)
(പ്രിവ്യൂ) കൂടാതെ [പ്രൊഡക്ഷനിൽ നിരീക്ഷിക്കുക](../lesson-12-production-monitoring/README.md).
സ്മോക്ക് ടെസ്റ്റുകളും മൂല്യനിർണ്ണയങ്ങളും ഉപയോഗിച്ച് മാറ്റങ്ങൾക്ക് അംഗീകാരം നൽകി, പരിശോധിച്ച പതിപ്പ് പ്രൊമോട്ട് ചെയ്യുന്നതിനെക്കുറിച്ച് അറിയാൻ കാണുക
[പാഠം 13: ഏജന്റുകൾക്കായുള്ള CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->