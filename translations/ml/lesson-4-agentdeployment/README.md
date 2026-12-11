# പാഠം 4: Microsoft Foundry Hosted Agents + ChatKit ഉപയോഗിച്ചുള്ള ഏജന്റ് വിന്യാസം

ഒരു ടൂൾ ഉപയോഗിക്കുന്ന ഏജന്റിനെ Microsoft Foundry-യിൽ ഹോസ്റ്റഡ് ഏജന്റായി വിന്യസിക്കുന്നതും അതുമായി ഇടപഴകാൻ ChatKit അടിസ്ഥാനമാക്കിയ ഫ്രണ്ട്‌എൻഡ് സൃഷ്ടിക്കുന്നതും ഈ പാഠത്തിൽ കാണിക്കുന്നു.

## ആർക്കിടെക്ചർ

ഹോസ്റ്റഡ് ഏജന്റ് ഒരു **ഒറ്റ `DevOnboardingAgent`** (പ്രവർത്തിക്കുന്ന `gpt-5.1`) രണ്ട് ഹോസ്റ്റഡ് ടൂളുകൾ ഉപയോഗിച്ച് ഡെവലപ്പർ ഓൺബോർഡിങ് ചോദ്യങ്ങൾക്ക് ഉത്തരം നൽകുന്നു: ഒരു **File Search** എംപ്ലോയി ഡയറക്ടറി വെക്ടർ സ്റ്റോറിലെ ടൂളും **Microsoft Learn MCP** ടൂളും. ChatKit React ഫ്രണ്ട്‌എൻഡ് FastAPI ബാക്ക്‌എൻഡുമായി ആശയവിനിമയം നടത്തുന്നു; അത് Foundry **Responses API**.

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

1. **Microsoft Foundry പ്രോജക്റ്റ്** ഹോസ്റ്റഡ് ഏജന്റുകളെയും നിങ്ങൾ ഉപയോഗിക്കുന്ന ടൂളുകളെയും പിന്തുണയ്ക്കുന്ന മേഖലയിലായിരിക്കണം
   (കോഴ്‌സിലെ ഉദാഹരണമായി North Central US ഉപയോഗിക്കുന്നു; പരിശോധിക്കുക [നിലവിലെ ലഭ്യത](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** പ്രാമാണീകരിച്ച (`az login`)
3. **Azure Developer CLI** (`azd`) ശുപാർശ ചെയ്യുന്ന വിന്യാസത്തിനായി Microsoft Foundry എക്സ്റ്റൻഷനോടുകൂടിയത്
4. **Python 3.13** ഹോസ്റ്റഡ് റൺടൈമിനായി (ChatKit Python 3.12-നെയും പിന്തുണയ്ക്കുന്നു)കൂടാതെ **Node.js 22.12+** Vite-നായി
5. ഒരു `gpt-5.1` വിന്യാസവും എംപ്ലോയി ഡയറക്ടറി വെക്ടർ സ്റ്റോറും **അതേ പ്രോജക്റ്റിൽ**. ആവശ്യമെങ്കിൽ ഉപയോഗിക്കുക [കോഴ്‌സിന്റെ വെക്ടർ-സ്റ്റോർ സജ്ജീകരണ സ്ക്രിപ്റ്റ്](../../../setup_vector_store.py) .
6. ആവശ്യമായ **Foundry Project Manager** വിന്യസിക്കുന്നതിനുള്ള റോളും ഏജന്റിന്റെ ഐഡന്റിറ്റിക്ക് അനുയോജ്യമായ മോഡൽ, ടൂൾ ആക്‌സസും. കാണുക [ഹോസ്റ്റഡ് ഏജന്റ് അനുമതികൾ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ദ്രുതാരംഭം

> **ഹോസ്റ്റഡ് ഏജന്റ് എന്തിന്?** ഒരു പ്രോംപ്റ്റ് ഏജന്റ് മോഡൽ, നിർദ്ദേശങ്ങൾ
> എന്നിവയുടെയും പിന്തുണയ്ക്കുന്ന ടൂളുകളുടെയും ക്രമീകരണം Foundry-യെ പ്രവർത്തിപ്പിക്കാൻ അനുവദിക്കുന്നു; ഹോസ്റ്റഡ് ഏജന്റ് നിങ്ങളുടെ സ്വന്തം കോഡും ഫ്രെയിംവർക്കും പ്രവർത്തിപ്പിക്കുന്നു.
> ഈ കോഴ്‌സ് Microsoft Agent Framework ഓർക്കസ്ട്രേഷൻ, ഡിപെൻഡൻസികൾ, ഭാവിയിലെ
> ഹാൻഡ്ഓഫുകൾ എന്നിവയുടെ നിയന്ത്രണം കൈവശം വയ്ക്കുമ്പോൾ, ഹോസ്റ്റിങ് Foundry കൈകാര്യം ചെയ്യുന്നു.
> താഴെയുള്ള വിന്യാസം ഒരു ടൂൾ ഉപയോഗിക്കുന്ന ഒറ്റ ഓൺബോർഡിങ് ഏജന്റിൽ നിന്നാണ് തുടങ്ങുന്നത്; പാഠങ്ങൾ 2–3-ലെ പൂർണ്ണ മൾട്ടി-ഏജന്റ്
> വർക്ക്ഫ്ലോയിൽ നിന്നല്ല.
> വീണ്ടും പരിശോധിക്കുക [പാഠം 1-ലെ ഏജന്റ് തരം തിരഞ്ഞെടുക്കൽ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> നിങ്ങളുടെ സാഹചര്യത്തിന് റൺടൈം തിരഞ്ഞെടുക്കുന്നതിന് മുമ്പ്.

### 1. പരിസ്ഥിതി വേരിയബിളുകൾ സജ്ജമാക്കുക

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ഹോസ്റ്റഡ് ഏജന്റിനെ വിന്യസിക്കുക

**ഐച്ഛികം A: സോഴ്‌സ് വിന്യസിക്കുക `azd` (ശുപാർശ ചെയ്യുന്നത്; Docker-ഓ രജിസ്ട്രിയോ ആവശ്യമില്ല).** ആരംഭിക്കുക
`lesson-4-agentdeployment`. മാനിഫെസ്റ്റ് നിലവിലുള്ള പ്രോജക്റ്റും മോഡലും ഉപയോഗിക്കുന്നു; ഈ സാമ്പിൾ പ്രവർത്തിപ്പിക്കാൻ മാത്രം
പുതിയ പ്രോജക്റ്റ് സജ്ജീകരിക്കരുത്. ഉപയോഗിച്ച് `azd` 1.40.2-ഉം `azure.ai.agents` 1.3.1
എക്സ്റ്റൻഷനുമുള്ളപ്പോൾ, ഇന്ററാക്ടീവ് അല്ലാത്ത Python സ്കാഫോൾഡ് ഡിഫോൾട്ടായി കോഡ് വിന്യാസം തിരഞ്ഞെടുക്കുന്നു. ഇവിടെ ടെംപ്ലേറ്റ്
ഇതിനകം അത് തിരഞ്ഞെടുക്കുന്നു: `codeConfiguration` Python 3.13 വ്യക്തമാക്കുകയും `main.py`. `azd deploy` അപ്‌ലോഡ് ചെയ്യുകയും
റിമോട്ട് ബിൽഡിനായി സോഴ്‌സ്; അടുത്തുള്ള Dockerfile അത് **നിർമ്മിക്കുന്നില്ല.** സേവനത്തിന്റെ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) വെർച്വൽ എൻവയോൺമെന്റിനെയും `.env` ഫയലുകളെയും
മറ്റ് പ്രാദേശിക ആർട്ടിഫാക്റ്റുകളെയും അപ്‌ലോഡിൽ നിന്ന് ഒഴിവാക്കുന്നു. വിന്യാസങ്ങൾക്കും അഭ്യർത്ഥനകൾക്കും നിരക്കുകൾ ഈടാക്കാം.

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

ഇതിനായി പുതിയ ലക്ഷ്യ ഡയറക്ടറി ഉപയോഗിക്കുക `init`; തുടർന്ന് `azd` കമാൻഡുകൾ പ്രവർത്തിപ്പിക്കുകയും ആ
ആരംഭിച്ച പകർപ്പിൽ ഏജന്റിൽ മാറ്റങ്ങൾ വരുത്തുകയും ചെയ്യുക. പ്രോജക്റ്റിന്റെ **റിസോഴ്‌സ് ഐഡി** ഉപയോഗിക്കുക `--project-id`, അതിന്റെ HTTPS API എൻഡ്‌പോയിന്റല്ല.
വിന്യാസം വായിക്കുന്നത് `azd` പരിസ്ഥിതിയാണ്, **അല്ല** നിങ്ങളുടെ പാഠം `.env`. Foundry ചേർക്കുന്നു `FOUNDRY_PROJECT_ENDPOINT`;
മാനിഫെസ്റ്റ് മോഡലിന്റെയും വെക്ടർ-സ്റ്റോറിന്റെയും മൂല്യങ്ങൾ നൽകുന്നു. നിങ്ങളുടെ പതിപ്പ് റിപ്പോർട്ട് ചെയ്യുന്നതുവരെ കാത്തിരിക്കുക
**സജീവം**, തുടർന്ന് സജ്ജമാക്കുക `HOSTED_AGENT_NAME` പാഠത്തിൽ `.env` ആയി **വിന്യസിച്ച ഏജന്റിന്റെ പേര്**
ഇതിൽ നിന്ന് `show`. മറ്റൊരാളുടെ ഏജന്റ് പേര് വീണ്ടും ഉപയോഗിച്ചാൽ അവരുടെ ഏജന്റിന്റെ ഒരു പതിപ്പ് സൃഷ്ടിക്കപ്പെടും.
എൻഡ്‌പോയിന്റ്, സെഷൻ ഫയലുകൾ, ലോഗുകൾ എന്നിവ പരിശോധിക്കാൻ കാണുക [വിന്യസിച്ച ഹോസ്റ്റഡ് ഏജന്റിനെ പ്രവർത്തിപ്പിക്കുക
ഏജന്റ്](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
കാണുക [Agent Framework ഉപയോഗിച്ചുള്ള ഹോസ്റ്റിങ്](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ഐച്ഛികം B: നിങ്ങളുടെ സ്വന്തം Linux കണ്ടെയ്‌നർ രജിസ്റ്റർ ചെയ്യുക.** നിലവിലുള്ള ഒരു രജിസ്ട്രി ഉപയോഗിക്കുക. അതിലേക്ക് പുഷ് ചെയ്യാനുള്ള ആക്‌സസ് ആവശ്യമാണ്
Foundry പ്രോജക്റ്റിന്റെ മാനേജ്ഡ് ഐഡന്റിറ്റിക്ക് **AcrPull** (അല്ലെങ്കിൽ **Container Registry Repository
Reader** ABAC സജ്ജമാക്കിയ രജിസ്ട്രിയിൽ). കാണുക [കണ്ടെയ്‌നർ ആവശ്യകതകളും അനുമതികളും](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
സജ്ജമാക്കുക `IMAGE_URI` പാഠത്തിൽ `.env` രജിസ്ട്രിയുടെ ലോഗിൻ സെർവർ, റിപ്പോസിറ്ററി, സവിശേഷമായ ടാഗ് എന്നിവയിലേക്ക്.
ഇതിൽ നിന്ന് `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry രജിസ്റ്റർ ചെയ്ത ഓരോ പതിപ്പും സ്വയമേവ സജ്ജമാക്കുന്നു. ഐച്ഛികമായ [രജിസ്ട്രി Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ACR-ഉം റിസോഴ്‌സ് ഗ്രൂപ്പും മാത്രമാണ് സൃഷ്ടിക്കുന്നത്; Foundry ക്രമീകരിക്കുകയോ രജിസ്ട്രി റോളുകൾ നൽകുകയോ ചെയ്യുന്നില്ല.

### 3. ChatKit ബാക്ക്‌എൻഡ് ആരംഭിക്കുക

ഒരു **റിപ്പോസിറ്ററി റൂട്ടിലെ പുതിയ ടെർമിനലിൽ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

സെർവർ ലോഡ് ചെയ്യുന്നത് `../.env`. പ്രാദേശിക സജ്ജാവസ്ഥ പരിശോധിക്കാൻ സന്ദർശിക്കുക `http://127.0.0.1:8001/health` Foundry വിളിക്കാതെ
നിങ്ങൾ സന്ദേശം അയയ്ക്കുമ്പോൾ അത് ഡെവലപ്പർ ഐഡന്റിറ്റിയും പേരിട്ട ഏജന്റിന്റെ ഡിഫോൾട്ട് റിലീസും ഉപയോഗിക്കുന്നു
ChatKit സ്വന്തം പ്രാദേശിക SQLite ട്രാൻസ്ക്രിപ്റ്റ് സൂക്ഷിക്കുകയും ഓരോ ടേണിലും സമീപകാല സന്ദേശങ്ങൾ അയയ്ക്കുകയും ചെയ്യുന്നു.
ഓരോ ടേണിലും.

### 4. ChatKit ഫ്രണ്ട്‌എൻഡ് ആരംഭിക്കുക

മറ്റൊരു **റിപ്പോസിറ്ററി റൂട്ടിലെ പുതിയ ടെർമിനലിൽ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

തുറക്കുക `http://localhost:3000`. Vite പ്രോക്സി ചെയ്യുന്നത് `/chatkit` ലേക്ക് `127.0.0.1:8001`; നിങ്ങൾ
ബാക്ക്‌എൻഡ് പോർട്ട് മാറ്റുകയാണെങ്കിൽ, Vite ആരംഭിക്കുമ്പോൾ സജ്ജമാക്കുക `BACKEND_URL` . രണ്ട് സെർവറുകളും **ഒരാൾക്കുള്ള പ്രാദേശിക ഡെമോകളാണ്**.
മറ്റ് ഉപയോക്താക്കൾക്ക് പ്രോക്സിയോ ബാക്ക്‌എൻഡോ തുറന്നുകൊടുക്കരുത്. പ്രൊഡക്ഷന് പ്രാമാണീകരണം, ഉപയോക്താവിന് പ്രത്യേകമായ
സ്റ്റോർ കോൺടെക്സ്റ്റ്, ഒരേ-ഒറിജിൻ `/chatkit` റൂട്ട്, രജിസ്റ്റർ ചെയ്ത പൊതു `VITE_CHATKIT_API_DOMAIN_KEY`
എന്നിവ ഫ്രണ്ട്‌എൻഡ് ബിൽഡ് സമയത്ത് ആവശ്യമാണ്. ബ്രൗസറിന് OpenAI ChatKit CDN-ലേക്കുള്ള ആക്‌സസും വേണം.

### 5. ആപ്ലിക്കേഷൻ പരീക്ഷിക്കുക

തുറക്കുക `http://localhost:3000` നിങ്ങളുടെ ബ്രൗസറിൽ, തുടർന്ന് ഈ ചോദ്യങ്ങൾ പരീക്ഷിക്കുക:

**എംപ്ലോയി തിരയൽ:**
- "ഞാൻ ഇവിടെ പുതുതാണ്! ആർക്കെങ്കിലും Microsoft-ൽ ജോലി ചെയ്തിട്ടുണ്ടോ?"
- "Azure Functions-ൽ ആർക്കാണ് പരിചയമുള്ളത്?"

**പഠന വിഭവങ്ങൾ:**
- "Kubernetes-നായി ഒരു പഠനപാത തയ്യാറാക്കുക"
- "ക്ലൗഡ് ആർക്കിടെക്ചറിനായി ഞാൻ ഏത് സർട്ടിഫിക്കേഷനുകളാണ് നേടേണ്ടത്?"

**കോഡിങ് സഹായം:**
- "CosmosDB-ലേക്ക് കണക്റ്റ് ചെയ്യാനുള്ള Python കോഡ് എഴുതാൻ സഹായിക്കൂ"
- "Azure Function സൃഷ്ടിക്കുന്നത് എങ്ങനെയെന്ന് കാണിക്കൂ"

**രണ്ട് ടൂളുകൾ ഉൾപ്പെടുന്ന ചോദ്യങ്ങൾ:**
- "ഞാൻ ഒരു ക്ലൗഡ് എഞ്ചിനീയറായി തുടങ്ങുകയാണ്. ആരുമായി ബന്ധപ്പെടണം, എന്താണ് പഠിക്കേണ്ടത്?"

## പ്രോജക്റ്റിന്റെ ഘടന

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

ഹോസ്റ്റഡ് ഏജന്റ് ഒരു **ഒറ്റ ഏജന്റാണ്** (`DevOnboardingAgent`, നിർവചിച്ചിരിക്കുന്നത് `hosted-agent/main.py`) മൂന്ന് ഓൺബോർഡിങ് മേഖലകൾ കൈകാര്യം ചെയ്യാൻ. വേർതിരിച്ച സബ്-ഏജന്റുകളെ ഓർക്കസ്ട്രേറ്റ് ചെയ്യുന്നതിനുപകരം, ഓരോ കഴിവും അത് ഒരു ടൂളായി നൽകുന്നു (അല്ലെങ്കിൽ മോഡലിനെ നേരിട്ട് ആശ്രയിക്കുന്നു):

| കഴിവ് | എങ്ങനെ കൈകാര്യം ചെയ്യുന്നു | ടൂൾ |
|-----------|------------------|------|
| **ജീവനക്കാരുടെ തിരയലും ബന്ധങ്ങളും** | എംപ്ലോയി ഡയറക്ടറി വെക്ടർ സ്റ്റോറിലെ Foundry ഹോസ്റ്റഡ് File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **പഠനവും പരിശീലനവും** | Microsoft Learn MCP സെർവർ (ഹോസ്റ്റഡ് MCP ടൂൾ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **കോഡിങ് സഹായം** | നേരിട്ട് കൈകാര്യം ചെയ്യുന്നത് `gpt-5.1` മോഡലാണ് — ബാഹ്യ ടൂൾ ഇല്ല | — |

ഏജന്റ് സൃഷ്ടിച്ചിരിക്കുന്നത് `Agent(client=client, ...)` ആണ്; ഇത് 8088 പോർട്ടിൽ പ്രവർത്തിപ്പിക്കുന്നത്
`ResponsesHostServer(agent).run()`. ഹോസ്റ്റ് അഡാപ്റ്റർ Responses ചരിത്രം കൈകാര്യം ചെയ്യുന്നു; ഉള്ളിലെ മോഡൽ
ക്ലയന്റ് മറ്റൊരു ഡ്യൂപ്ലിക്കേറ്റ് ട്രാൻസ്ക്രിപ്റ്റ് സൂക്ഷിക്കുന്നില്ല.

> **രൂപകൽപ്പനാ കുറിപ്പ്.** ഈ പാഠത്തിന്റെ ആദ്യ കരടുകളിൽ `HandoffBuilder` മൾട്ടി-ഏജന്റ് വർക്ക്ഫ്ലോ (ട്രയേജ് → വിദഗ്ധർ)ഉപയോഗിച്ചിരുന്നു. പുറത്തിറക്കിയ ഏജന്റ് ഒറ്റ ടൂൾ-ഉപയോഗിക്കുന്ന ഏജന്റാണ്; ഓൺബോർഡിങ് രീതിയിലുള്ള ചോദ്യോത്തരങ്ങൾക്ക് വിന്യസിക്കാനും ന്യായീകരിക്കാനും ഇത് ലളിതമാണ്. മൾട്ടി-ഏജന്റ് ഓർക്കസ്ട്രേഷന്റെയും ഹാൻഡ്ഓഫുകളുടെയും ഉദാഹരണത്തിന് പാഠം 2, പാഠം 3 എന്നിവ കാണുക.

## ഹോസ്റ്റഡ് ഏജന്റിന്റെ അടിസ്ഥാന പരിശോധന (CI ഗേറ്റ്)

ഹോസ്റ്റഡ് ഏജന്റിനെ "വിജയകരമായി" വിന്യസിച്ചതിലൂടെ കൺട്രോൾ പ്ലെയിൻ
നിർവചനം സ്വീകരിച്ചെന്ന് മാത്രമേ ഉറപ്പാകൂ; അത് **ഉറപ്പാക്കുന്നില്ല** ഏജന്റ് യഥാർത്ഥത്തിൽ ഉത്തരം നൽകുന്നുവെന്ന്. ഒരു ഡിപെൻഡൻസി നഷ്ടമായതോ,
മോഡൽ റൂട്ടിങ് തെറ്റായതോ, കണക്ഷൻ കാലഹരണപ്പെട്ടതോ ആണെങ്കിൽ പച്ചനിറം കാണിച്ചിട്ടും പ്രതികരിക്കാത്ത ഏജന്റാകാം.

ഈ പാഠത്തിൽ ലളിതമായൊരു **സ്മോക്ക് ടെസ്റ്റ്** ഉൾപ്പെടുത്തിയിട്ടുണ്ട്; വിന്യാസത്തിനു ശേഷമുള്ള വേഗമേറിയതും കുറഞ്ഞ ചെലവുള്ളതുമായ
ഗേറ്റായി ഇത് പ്രവർത്തിക്കുന്നു. ഇത് [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ഉപയോഗിച്ച് ഏജന്റിന്റെ Foundry **Responses** എൻഡ്‌പോയിന്റിലേക്ക് പ്രോംപ്റ്റുകൾ POST ചെയ്യുകയും
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
മടങ്ങിയെത്തുന്ന വാചകം പരിശോധിക്കുകയും ചെയ്യുന്നു. തകരാറുള്ള വിന്യാസങ്ങൾ, പ്രാമാണീകരണത്തിലെ തിരിച്ചടികൾ,
സിസ്റ്റം-പ്രോംപ്റ്റിലെ വ്യതിയാനങ്ങൾ, ത്രെഡിങ് തകരാറുകൾ എന്നിവ നിമിഷങ്ങൾക്കുള്ളിൽ കണ്ടെത്തുന്നു.

> സ്മോക്ക് ടെസ്റ്റുകൾ **അല്ല** ഇതിലെ പൂർണ്ണ മൂല്യനിർണയങ്ങൾക്ക് പകരം
> [പാഠം 3](../lesson-3-agent-evals/README.md) — അവയുടെ പൂരകമാണ്. സ്മോക്ക് ടെസ്റ്റുകൾക്ക്
> ഉത്തരം നൽകുന്നത് *"ഏജന്റിനെ ബന്ധപ്പെടാനാകുമോ, അത് പ്രതികരിക്കുന്നുണ്ടോ, അടിസ്ഥാന പ്രോംപ്റ്റ് പ്രതീക്ഷകൾ പാലിക്കുന്നുണ്ടോ?"*;
> എന്നും മൂല്യനിർണയങ്ങൾ ചോദിക്കുന്നത് *"പ്രതികരണം എത്രത്തോളം നല്ലതാണ്?"*. ഓരോ വിന്യാസത്തിലും കുറഞ്ഞ ചെലവുള്ള ഗേറ്റ് പ്രവർത്തിപ്പിക്കുക.

### പരിശോധിക്കപ്പെടുന്നത് എന്തൊക്കെ

കാറ്റലോഗ് ഇവിടെയാണ് [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ഇത് ഏജന്റിന്റെ മൂന്ന് മേഖലകളും പ്രോംപ്റ്റ് പാലനവും ഒന്നിലധികം ടേണുകളിലെ ത്രെഡിങ്ങും പരീക്ഷിക്കുന്നു:

| പരിശോധന | എന്താണ് പരിശോധിക്കുന്നത് |
|------|------------------|
| `reachability` | ഏജന്റ് ശൂന്യമല്ലാത്തതും വിഷയത്തിന് യോജിച്ചതുമായ വാചകത്തോടെ പ്രതികരിക്കുന്നു |
| `employee-search` | File Search മേഖലയിലെ മറുപടി സാധുവായ `200` (മറുപടിയാണ്; അത് ഡാറ്റയെ ആശ്രയിച്ചിരിക്കുന്നു) |
| `learning-path` | പഠന മേഖല വിഷയം ആവർത്തിക്കുകയും പഠനപാത പോലുള്ള മറുപടി നൽകുകയും ചെയ്യുന്നു |
| `coding-assistance` | കോഡിങ് മേഖല കോഡ് രൂപത്തിലുള്ള Python മറുപടി നൽകുന്നു |
| `prompt-adherence-offtopic` | മറുപടിയിൽ പ്രത്യേക കേക്ക് പാചകക്കുറിപ്പ് പദങ്ങൾ വരുന്നത് ഒഴിവാക്കുന്നു; ഇത് ഗുണനിലവാര മൂല്യനിർണയമല്ല, ഒരു പ്രോക്സിയാണ് |
| `threading-turn-1/2` | സംഭാഷണാവസ്ഥ ടേണുകൾക്കിടയിൽ നിലനിർത്തുന്നു; ഇത് ചെയ്യുന്നത് `previous_response_id` |

### CI-യിൽ പ്രവർത്തിപ്പിക്കുക

ഈ [Foundry കോഴ്‌സ് സാധുതാ പരിശോധന വർക്ക്ഫ്ലോ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure അക്കൗണ്ടില്ലാതെ Python പെരുമാറ്റം, ഫ്രണ്ട്‌എൻഡ് ബിൽഡുകൾ, വിന്യാസ പാക്കേജിങ്, ഡോക്യുമെന്റേഷൻ എന്നിവ പരിശോധിക്കുന്നു. കാണുക
കാണുക [സാമ്പിളുകൾ സാധൂകരിക്കുക](../README.md#validate-the-samples) പ്രാദേശിക കമാൻഡുകൾക്കായി.
Azure-ലേക്ക് കണക്റ്റ് ചെയ്യുന്ന സ്മോക്ക് ടെസ്റ്റ് വേറെയാണ്: Actions-ൽ തിരഞ്ഞെടുക്കുക **Foundry കോഴ്‌സ് സാധുതാ പരിശോധന → പ്രവർത്തിപ്പിക്കുക
വർക്ക്ഫ്ലോ** ൽ `main`, തിരഞ്ഞെടുക്കുക `hosted` ഇതിനകം നിലവിലുള്ള ഒരു ഏജന്റിലേക്ക് ബന്ധിപ്പിക്കുക. ഇതിലൂടെ നിരക്ക് ഈടാക്കുന്ന പ്രോംപ്റ്റുകൾ അയയ്ക്കും;
റിസോഴ്‌സുകൾ വിന്യസിക്കില്ല.

റിപ്പോസിറ്ററിയിലെ ഈ **വേരിയബിളുകളും** ഈ **സീക്രട്ടുകളും** സ്മോക്ക് ജോബിനായി ക്രമീകരിക്കുക:

| തരം | പേര് | മൂല്യം |
|------|------|-------|
| വേരിയബിൾ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| വേരിയബിൾ | `HOSTED_AGENT_NAME` | വിന്യസിച്ച ഏജന്റിന്റെ പേര് (ഉദാ. `dev-onboarding` — ഇത് നിങ്ങളുടെ വിന്യാസവുമായി പൊരുത്തപ്പെടണം) |
| സീക്രട്ട് | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ഇതിനായുള്ള OIDC ഫെഡറേറ്റഡ് ഐഡന്റിറ്റി `azure/login` |

റണ്ണർ ഐഡന്റിറ്റിക്ക് **Foundry User** റോൾ ആവശ്യമാണ് **Foundry പ്രോജക്റ്റ് സ്കോപ്പിൽ** ഈ
സാമ്പിളിന്റെ Responses, conversation പ്രവർത്തനങ്ങൾക്കായി. മുമ്പ് ഈ റോളിന്റെ പേര് **Azure AI User**;
എന്നായിരുന്നു; റോൾ ഐഡി മാറ്റമില്ല. പേരുമാറ്റം നടപ്പിലാക്കുന്ന കാലയളവിൽ റോൾ ഐഡി ഉപയോഗിക്കുക:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### പ്രാദേശികമായി പ്രവർത്തിപ്പിക്കുക

പുഷ് ചെയ്യുന്നതിന് മുമ്പ് ഇതേ കാറ്റലോഗ് പ്രവർത്തിപ്പിക്കാം. ഇതിലേക്ക് സ്കോപ്പ് ചെയ്ത ഒരു ഡാറ്റാ-പ്ലെയിൻ ടോക്കൺ നേടുക
`https://ai.azure.com/` റണ്ണറിനെ നിങ്ങളുടെ വിന്യാസത്തിലേക്ക് ബന്ധിപ്പിക്കുക:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

എക്സിറ്റ് കോഡുകൾ: `0` എല്ലാം വിജയിച്ചു, `1` ഒരു അസർഷൻ പരാജയപ്പെട്ടു, `2` റണ്ണർ പിശക് (തെറ്റായ കാറ്റലോഗ് / ടോക്കൺ).

## എന്താണ് സാധൂകരിച്ചത്

2026 ഡിസംബർ 10-ന് താൽക്കാലിക Microsoft Foundry പ്രോജക്റ്റിൽ ഇത് പരിശോധിച്ചു; അതിൽ `gpt-5.1` വിന്യാസമുണ്ടായിരുന്നു.

| ഘട്ടം | ഫലം |
|------|--------|
| `setup_vector_store.py` ഇൻഡക്സിങ് പൂർത്തിയാകുന്നത് കാത്തിരിക്കുന്നു; തുടർന്ന് ഏജന്റ് എംപ്ലോയി ഡയറക്ടറിയെക്കുറിച്ചുള്ള ചോദ്യങ്ങൾക്ക് ഉത്തരം നൽകുന്നു | ലൈവായി പ്രവർത്തിപ്പിക്കുക |
| ഹോസ്റ്റഡ് ഏജന്റ് പ്രാദേശികമായി പ്രവർത്തിപ്പിച്ചു: ഡയറക്ടറിയിൽ നിന്നുള്ള അടിസ്ഥാനമുള്ള മറുപടിയും കോഡിങ് മറുപടിയും | ലൈവായി പ്രവർത്തിപ്പിക്കുക |
| ഐച്ഛികം A സോഴ്‌സ് വിന്യാസം, `show`, `doctor`, ഒരേ സെഷനിലെ രണ്ട് അഭ്യർത്ഥനകൾ; ആദ്യ ടേൺ ഓർത്തെടുക്കുന്നു | ഇതിന്റെ പഴയ ബിൽഡ് ഉപയോഗിച്ച് ലൈവായി പ്രവർത്തിപ്പിക്കുക `azure.ai.agents` എക്സ്റ്റൻഷൻ (beta.22) കൂടാതെ വീണ്ടും `azd` 1.40.2 ഉപയോഗിച്ച് `azure.ai.agents` 1.3.1 |
| സ്മോക്ക് കേസുകൾ `hosted-agent/tests/smoke-tests.json` വിന്യസിച്ച ഏജന്റിനെതിരെ | ആദ്യ റൺ 7-ൽ 6 കേസുകളിൽ വിജയിച്ചു; കാരണം ഏജന്റ് വിഷയത്തിന് പുറത്തുള്ള ഒരു അഭ്യർത്ഥനയ്ക്ക് ഉത്തരം നൽകി. ഇതിലെ സ്കോപ്പ് നിർദ്ദേശങ്ങൾ `main.py` കൂടുതൽ കർശനമാക്കി; തുടർന്ന് രണ്ട് ടൂൾചെയിനുകളിലും വീണ്ടും നടത്തിയ പരിശോധന 7-ൽ 7 കേസുകളിലും വിജയിച്ചു |
| വിന്യസിച്ച ഏജന്റിനെതിരായ ChatKit ബാക്ക്‌എൻഡ്: സ്ട്രീം ചെയ്ത മറുപടി, പുനരാരംഭിച്ചതിന് ശേഷവും സംഭാഷണം വീണ്ടും ലഭ്യമാക്കൽ | പഴയ എക്സ്റ്റൻഷൻ ബിൽഡ് മാത്രം ഉപയോഗിച്ച് ലൈവായി പ്രവർത്തിപ്പിച്ചു. ഫ്രണ്ട്‌എൻഡ് ബിൽഡ് ചെയ്തെങ്കിലും ബ്രൗസറിലൂടെ പ്രവർത്തിപ്പിച്ചില്ല |
| `azd ai agent delete --force` | ലൈവായി പ്രവർത്തിപ്പിച്ചു; ഏജന്റും അതിന്റെ പതിപ്പുകളും നീക്കംചെയ്തു |
| ഓഫ്‌ലൈൻ പരിശോധനകൾ (`hosted-agent` 2, `chatkit-server` 4), കണ്ടെയ്‌നർ ബിൽഡ്, കൂടാതെ `/readiness` പ്രോബ് | പരിശോധനകളും കണ്ടെയ്‌നർ ബിൽഡും പ്രാദേശികമായി വിജയിക്കുന്നു; `/readiness` HTTP 200 നൽകുകയും Docker ആരോഗ്യ പരിശോധന വിജയിക്കുകയും ചെയ്യുന്നു. ഇവ പുൾ റിക്വസ്റ്റ് CI പരിശോധനകളായി ക്രമീകരിച്ചിരിക്കുന്നു; തിരുത്തിയ വർക്ക്ഫ്ലോ ഇതുവരെ GitHub-ൽ പ്രവർത്തിപ്പിച്ചിട്ടില്ല |

**നടത്തിയിട്ടില്ല:** ഓപ്ഷൻ B (`deploy.py` നിങ്ങളുടെ സ്വന്തം രജിസ്ട്രിയിലേക്ക് പുഷ് ചെയ്ത് ഇമേജ് രജിസ്റ്റർ ചെയ്യുന്നത്),
മാനുവൽ GitHub Actions സ്മോക്ക് ജോലിയും GitHub-ൽ ഹോസ്റ്റ് ചെയ്ത CI കണ്ടെയ്‌നർ ബിൽഡും.

## പ്രശ്നപരിഹാരം

### ഏജന്റ് പ്രതികരിക്കുന്നില്ല
- ഹോസ്റ്റ് ചെയ്ത ഏജന്റ് Microsoft Foundry-യിൽ വിന്യസിച്ചിട്ടുണ്ടെന്നും പ്രവർത്തിക്കുന്നുണ്ടെന്നും പരിശോധിക്കുക
- പരിശോധിക്കുക: `HOSTED_AGENT_NAME` നിങ്ങളുടെ വിന്യാസവുമായി പൊരുത്തപ്പെടുന്നുണ്ടെന്നും ഒരു റിലീസ് പതിപ്പ് **സജീവമാണെന്നും**

### വെക്റ്റർ സ്റ്റോർ പിശകുകൾ
- ഉറപ്പാക്കുക: `VECTOR_STORE_ID` ശരിയായി സജ്ജീകരിച്ചിട്ടുണ്ടെന്ന്
- വെക്റ്റർ സ്റ്റോറിൽ ജീവനക്കാരുടെ ഡാറ്റ ഉണ്ടെന്ന് പരിശോധിക്കുക

### പ്രാമാണീകരണ പിശകുകൾ
- പ്രവർത്തിപ്പിക്കുക: `az login` ക്രെഡൻഷ്യലുകൾ പുതുക്കാൻ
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
- [പ്രോംപ്റ്റ് ഏജന്റുകൾക്കൊപ്പം Microsoft Copilot harness ഉപയോഗിക്കുക (പ്രിവ്യൂ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness പ്രഖ്യാപനവും ഹോസ്റ്റ് ചെയ്ത ഏജന്റിന്റെ പ്രതിരോധശേഷിയും](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-യിലെ Microsoft Copilot harness ഉപയോഗിച്ച് പ്രവർത്തിക്കുന്ന ഏജന്റുകൾ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-നുള്ള ഡിക്ലറേറ്റീവ്, കസ്റ്റം എഞ്ചിൻ ഏജന്റുകളെ താരതമ്യം ചെയ്യുക](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-നോടുള്ള Microsoft Agent Framework സംയോജനം](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-യിലെ റോൾ അടിസ്ഥാനമാക്കിയുള്ള ആക്‌സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## അടുത്ത ഘട്ടങ്ങൾ

ഒരു **പ്രത്യേക ടെസ്റ്റ് ഏജന്റിനായി**, പ്രവർത്തിപ്പിക്കുക `azd ai agent show --output json` ആരംഭിച്ച പകർപ്പിൽ
പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് പേര് സ്ഥിരീകരിക്കുക `azd ai agent delete --force`. ഇത് **എല്ലാ പതിപ്പുകളും**
ഇല്ലാതാക്കുകയും ഏജന്റിന്റെ സെഷനുകൾ അവസാനിപ്പിക്കുകയും ചെയ്യും. ഏതെങ്കിലും ടെസ്റ്റ് സംഭാഷണങ്ങളും ജീവനക്കാരുടെ ഡയറക്ടറി
വെക്റ്റർ സ്റ്റോറും **അതിന്റെ പ്രത്യേകം അപ്‌ലോഡ് ചെയ്ത ഉറവിട ഫയലും** ഈ അഭ്യാസത്തിനായി നിങ്ങൾ സൃഷ്ടിച്ചവയാണെങ്കിൽ മാത്രം നീക്കം ചെയ്യുക.
നിങ്ങൾ സൃഷ്ടിച്ച ഏതെങ്കിലും ഇമേജുകൾ നീക്കം ചെയ്യുക. ഒരു പ്രത്യേക ലാബ്
വിഭവ ഗ്രൂപ്പിൽ പങ്കിട്ട പ്രോജക്റ്റുകളോ മോഡലുകളോ ഡാറ്റയോ ഇല്ലെന്ന് സ്ഥിരീകരിച്ചശേഷം മാത്രം അത് ഇല്ലാതാക്കുക. നിർത്തുക
പ്രാദേശിക സെർവറുകൾ നിർത്തി ഇല്ലാതാക്കുക `chatkit-server/chatkit_onboarding.db` അതിന്റെ ട്രാൻസ്ക്രിപ്റ്റ് ഇനി ആവശ്യമില്ലെങ്കിൽ.

നിങ്ങളുടെ ഏജന്റ് Microsoft നിയന്ത്രിക്കുന്ന അടിസ്ഥാനസൗകര്യത്തിലാണ് പ്രവർത്തിക്കുന്നത്. എന്റർപ്രൈസ് പ്രൊഡക്ഷനിലേക്ക് കൊണ്ടുപോകാൻ —
അതിന്റെ ഡാറ്റ എവിടെയാണ് സൂക്ഷിക്കപ്പെടുന്നത് എന്ന് നിയന്ത്രിക്കുക (ഡാറ്റാ പരമാധികാരം, സ്വകാര്യ നെറ്റ്‌വർക്കിംഗ്, സ്വന്തം Azure
Cosmos DB / Storage / AI Search) എന്നിവ ഉപയോഗിക്കുകയും അതിന്റെ ടൂളുകൾ നിയന്ത്രിക്കുകയും ചെയ്യുന്നത് — തുടർന്നറിയാൻ
**[പാഠം 5: പ്രൊഡക്ഷൻ ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ](../lesson-5-hosted-agents-production/README.md)**, ഇത്
തമ്മിലുള്ള നിർണായക വ്യത്യാസം വിശദീകരിക്കുന്നു **ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ** ഉം **കപ്പബിലിറ്റി ഹോസ്റ്റുകളും**.

ഏജന്റിനെ വിന്യസിച്ചുകഴിഞ്ഞാൽ, നിങ്ങൾക്ക് ഇതും ചെയ്യാം [റൂട്ടീനുകൾ ഉപയോഗിച്ച് ഒരു ഷെഡ്യൂളിൽ പ്രവർത്തിപ്പിക്കുക](../lesson-10-routines/README.md)
(പ്രിവ്യൂ) കൂടാതെ [പ്രൊഡക്ഷനിൽ നിരീക്ഷിക്കുക](../lesson-12-production-monitoring/README.md).
സ്മോക്ക് ടെസ്റ്റുകളും മൂല്യനിർണ്ണയങ്ങളും ഉപയോഗിച്ച് മാറ്റങ്ങൾ നിയന്ത്രിച്ച്, പരീക്ഷിച്ച പതിപ്പ് പിന്നീട് പ്രമോട്ട് ചെയ്യാൻ, കാണുക
[പാഠം 13: CI/ഏജന്റുകൾക്കായുള്ള CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->