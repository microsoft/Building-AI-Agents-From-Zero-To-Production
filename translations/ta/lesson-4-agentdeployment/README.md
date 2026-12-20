# பாடம் 4: Microsoft Foundry Hosted Agents + ChatKit மூலம் முகவரைப் பயன்படுத்தல்

இந்தப் பாடம், கருவிகளைப் பயன்படுத்தும் முகவரை Microsoft Foundry-க்கு hosted agent ஆகப் பயன்படுத்துவதையும், அதனுடன் தொடர்புகொள்ள ChatKit அடிப்படையிலான frontend-ஐ உருவாக்குவதையும் விளக்குகிறது.

## கட்டமைப்பு

Hosted agent என்பது **ஒற்றை `DevOnboardingAgent`** (இயங்கும் `gpt-5.1`) ஆகும்; இது இரண்டு hosted கருவிகளைப் பயன்படுத்தி டெவலப்பர் அறிமுகக் கேள்விகளுக்குப் பதிலளிக்கிறது: ஒரு **File Search** employee-directory vector store-இல் செயல்படும் கருவி, மற்றும் **Microsoft Learn MCP** கருவி. ChatKit React frontend ஆனது FastAPI backend-உடன் தொடர்புகொள்கிறது; அந்த backend Foundry-இன் வழியாக முகவரை அழைக்கிறது **Responses API**.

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

## முன்தேவைகள்

1. **Microsoft Foundry திட்டம்** hosted agents மற்றும் நீங்கள் பயன்படுத்தும் கருவிகளை ஆதரிக்கும் பிராந்தியத்தில்
   (பாடத்தில் North Central US எடுத்துக்காட்டாகப் பயன்படுத்தப்படுகிறது; சரிபார்க்கவும் [தற்போதைய கிடைப்புநிலை](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** அங்கீகரிக்கப்பட்டிருக்க வேண்டும் (`az login`)
3. **Azure Developer CLI** (`azd`) பரிந்துரைக்கப்படும் deployment-க்காக Microsoft Foundry நீட்டிப்புடன்
4. **Python 3.13** hosted runtime-க்காக (ChatKit, Python 3.12-ஐயும் ஆதரிக்கிறது)மற்றும் **Node.js 22.12+** Vite-க்காக
5. ஒரு `gpt-5.1` deployment மற்றும் employee-directory vector store **அதே திட்டத்தில்**. தேவைப்பட்டால் பயன்படுத்தவும் [பாடத்திற்கான vector-store அமைவு script](../../../setup_vector_store.py) .
6. அந்த **Foundry Project Manager** பயன்படுத்துவதற்கான பங்கு, மேலும் முகவரின் அடையாளத்துக்குப் பொருத்தமான மாதிரி மற்றும் கருவி அணுகல். பார்க்கவும் [hosted agent அனுமதிகள்](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## விரைவு தொடக்கம்

> **ஏன் hosted agent??** Prompt agent என்பது மாதிரி, வழிமுறைகள் ஆகியவற்றின் அமைப்பை Foundry இயக்க அனுமதிக்கிறது
> மேலும் ஆதரிக்கப்படும் கருவிகளைப் பயன்படுத்துகிறது; hosted agent உங்கள் சொந்தக் குறியீட்டையும் framework-ஐயும் இயக்குகிறது.
> இந்தப் பாடம், Microsoft Agent Framework orchestration, சார்புகள் மற்றும் எதிர்கால
> ஒப்படைப்புகளின் கட்டுப்பாட்டைத் தக்கவைத்துக்கொள்கிறது; அதேவேளை Foundry hosting-ஐ நிர்வகிக்கிறது.
> கீழே உள்ள deployment, பாடங்கள் 2–3-இல் உள்ள முழுமையான பல-முகவர்
> workflow-இல் தொடங்காமல், கருவியைப் பயன்படுத்தும் ஒற்றை அறிமுக முகவரில் தொடங்குகிறது.
> மீண்டும் பார்க்கவும் [பாடம் 1-இல் முகவர் வகையைத் தேர்ந்தெடுத்தல்](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> உங்கள் சூழலுக்கான runtime-ஐத் தேர்ந்தெடுப்பதற்கு முன்.

### 1. சூழல் மாறிகளை அமைத்தல்

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent-ஐப் பயன்படுத்துதல்

**விருப்பம் A: மூலக் குறியீட்டை இதன் மூலம் பயன்படுத்தவும் `azd` (பரிந்துரைக்கப்படுகிறது; Docker அல்லது registry தேவையில்லை).** தொடங்கவும்
`lesson-4-agentdeployment`. Manifest, ஏற்கெனவே உள்ள திட்டத்தையும் மாதிரியையும் பயன்படுத்துகிறது; இந்த மாதிரியை இயக்குவதற்காக
புதிய திட்டத்தை உருவாக்க வேண்டாம். இதனுடன் `azd` 1.40.2 மற்றும் `azure.ai.agents` 1.3.1
நீட்டிப்பைப் பயன்படுத்தினால், ஊடாடாத Python scaffold இயல்பாக code deployment-ஐத் தேர்ந்தெடுக்கும். இங்கே template
ஏற்கெனவே அதைத் தேர்ந்தெடுக்கிறது: `codeConfiguration` Python 3.13-ஐக் குறிப்பிடுகிறது; மேலும் `main.py`. `azd deploy` தொலைநிலை build-க்காக
மூலக் குறியீட்டை பதிவேற்றுகிறது; அருகிலுள்ள Dockerfile-ஐ **உருவாக்காது.** சேவையின்
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) மெய்நிகர் சூழலை விலக்குகிறது, `.env` கோப்புகளையும்
பிற உள்ளூர் கலைப்பொருட்களையும் பதிவேற்றத்திலிருந்து விலக்குகிறது. Deployment-களுக்கும் invocation-களுக்கும் கட்டணம் விதிக்கப்படலாம்.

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

இதற்காகப் புதிய இலக்கு அடைவைக் `init`கொண்டு பயன்படுத்தவும்; பின்னர் இயக்கவும் `azd` கட்டளைகளையும் முகவர் மாற்றங்களையும் அந்த
தொடக்கநிலைப்படுத்திய நகலில் செய்யவும். திட்டத்தின் **வள ID-ஐ** பயன்படுத்தவும் `--project-id`அதன் HTTPS API endpoint-ஐ அல்ல.
Deployment, `azd` சூழலைப் படிக்கிறது; **அல்ல** உங்கள் பாடத்தின் `.env`. Foundry இதைச் செலுத்துகிறது; `FOUNDRY_PROJECT_ENDPOINT`;
manifest மாதிரி மற்றும் vector-store மதிப்புகளை வழங்குகிறது. உங்கள் பதிப்பு
**செயலில் உள்ளது**, என்று காட்டும் வரை காத்திருந்து, பின்னர் பாடத்தில் `HOSTED_AGENT_NAME` என்பதை `.env` பயன்படுத்திய **முகவர் பெயராக**
அமைக்கவும் `show`. வேறொருவரின் முகவர் பெயரை மீண்டும் பயன்படுத்தினால், அவருடைய முகவரின் புதிய பதிப்பு உருவாகும்.
Endpoint, session கோப்புகள் மற்றும் பதிவுகளை ஆய்வு செய்ய, பார்க்கவும் [பயன்படுத்தப்பட்ட hosted
முகவரை இயக்குதல்](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
பார்க்கவும் [Agent Framework மூலம் hosting செய்தல்](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**விருப்பம் B: உங்கள் சொந்த Linux container-ஐப் பதிவு செய்தல்.** ஏற்கெனவே உள்ள registry-ஐப் பயன்படுத்தவும். அதில் push செய்யும் அணுகல் உங்களுக்குத் தேவை
மேலும் Foundry திட்டத்தின் managed identity-க்கு **AcrPull** (அல்லது **Container Registry Repository
Reader** ABAC இயக்கப்பட்ட registry-இல்). பார்க்கவும் [container தேவைகள் மற்றும் அனுமதிகள்](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
அமைக்கவும் `IMAGE_URI` பாடத்தில் `.env` registry login server, repository மற்றும் தனித்துவமான tag-ஐக் குறிப்பிடவும்.
இதிலிருந்து `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry தானாகவே பதிவு செய்யப்பட்ட ஒவ்வொரு பதிப்பையும் வழங்குகிறது. விருப்பத்தேர்வான [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ஒரு ACR மற்றும் resource group-ஐ மட்டுமே உருவாக்குகிறது; அது Foundry-ஐ அமைக்கவோ registry பங்குகளை ஒதுக்கவோ செய்யாது.

### 3. ChatKit Backend-ஐத் தொடங்குதல்

ஒரு **repository root-இல் உள்ள புதிய terminal-இல்**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

சேவையகம் இதை ஏற்றுகிறது `../.env`. உள்ளூர் தயார் நிலையைக் காண `http://127.0.0.1:8001/health` செல்லவும்
Foundry-ஐ அழைக்காமல். செய்தி அனுப்பும்போது, உங்கள் டெவலப்பர் அடையாளத்தையும் பெயரிடப்பட்ட முகவரின் இயல்புநிலை வெளியீட்டையும் இது பயன்படுத்துகிறது.
ChatKit தனது சொந்த உள்ளூர் SQLite உரையாடல் பதிவை வைத்திருந்து, ஒவ்வொரு சுற்றிலும் அண்மைய செய்திகளை
அனுப்புகிறது.

### 4. ChatKit Frontend-ஐத் தொடங்குதல்

மற்றொரு **repository root-இல் உள்ள புதிய terminal-இல்**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

திறக்கவும் `http://localhost:3000`. Vite இதை proxy செய்கிறது `/chatkit` என்பதற்கு `127.0.0.1:8001`; நீங்கள்
backend port-ஐ மாற்றினால், Vite-ஐத் தொடங்கும்போது இதை அமைக்கவும் `BACKEND_URL` . இரண்டு சேவையகங்களும் **ஒரு பயனருக்கான உள்ளூர் demo-கள்**.
Backend, `/chatkit` சரியான browser origin-இலிருந்து வரும் கோரிக்கைகளை மட்டுமே ஏற்கிறது
`http://localhost:3000` மேலும் `application/json` உள்ளடக்க வகை தேவை. விடுபட்ட,
`null`அல்லது வேறுபட்ட Origin கொண்ட கோரிக்கைகள் நிராகரிக்கப்படுகின்றன; origin இல்லாத command-line API அழைப்புகளும் இதில் அடங்கும்.
இந்த browser கோரிக்கைச் சரிபார்ப்புகள் அங்கீகாரம் அல்ல.
Proxy அல்லது backend-ஐ மற்ற பயனர்களுக்கு வெளிப்படுத்த வேண்டாம். Production சூழலுக்கு அங்கீகாரம், பயனருக்கே உரிய
store context, அதே-origin `/chatkit` route மற்றும் frontend உருவாக்கும் நேரத்தில் பதிவு செய்யப்பட்ட பொதுவான `VITE_CHATKIT_API_DOMAIN_KEY`
தேவை. Browser-க்கும் OpenAI ChatKit CDN-ஐ அணுக முடிந்திருக்க வேண்டும்.

### 5. பயன்பாட்டைச் சோதித்தல்

திறக்கவும் `http://localhost:3000` உங்கள் browser-இல், பின்வரும் வினவல்களை முயற்சிக்கவும்:

**பணியாளர் தேடல்:**
- "நான் இங்கு புதிதாகச் சேர்ந்துள்ளேன்! Microsoft-இல் பணிபுரிந்தவர்கள் யாராவது உள்ளனரா?"
- "Azure Functions-இல் அனுபவம் உள்ளவர் யார்?"

**கற்றல் வளங்கள்:**
- "Kubernetes-க்கான கற்றல் பாதையை உருவாக்கவும்"
- "Cloud architecture-க்காக நான் எந்தச் சான்றிதழ்களைப் பெற வேண்டும்?"

**குறியீட்டு உதவி:**
- "CosmosDB-உடன் இணைக்கும் Python குறியீட்டை எழுத உதவுங்கள்"
- "Azure Function-ஐ உருவாக்குவது எப்படி என்று காட்டுங்கள்"

**இரண்டு கருவிகளையும் உள்ளடக்கும் கேள்விகள்:**
- "நான் cloud engineer ஆகத் தொடங்குகிறேன். யாருடன் தொடர்புகொள்ள வேண்டும், என்ன கற்றுக்கொள்ள வேண்டும்?"

## திட்ட அமைப்பு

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

## முகவரும் அதன் கருவிகளும்

Hosted agent என்பது **ஒற்றை முகவர்** (`DevOnboardingAgent`; இது இங்கு வரையறுக்கப்பட்டுள்ளது `hosted-agent/main.py`) மூன்று அறிமுகக் களங்களைக் கையாளுகிறது. தனித்தனி துணை முகவர்களை ஒருங்கிணைப்பதற்குப் பதிலாக, ஒவ்வொரு திறனையும் ஒரு கருவியாக வழங்குகிறது (அல்லது மாதிரியை நேரடியாக நம்புகிறது):

| திறன் | எவ்வாறு கையாளப்படுகிறது | கருவி |
|-----------|------------------|------|
| **பணியாளர் தேடலும் தொடர்புகளும்** | employee-directory vector store-இல் Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **கற்றலும் பயிற்சியும்** | Microsoft Learn MCP சேவையகம் (hosted MCP கருவி) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **குறியீட்டு உதவி** | இதனால் கையாளப்படுகிறது `gpt-5.1` மாதிரி நேரடியாக — வெளிப்புறக் கருவி இல்லை | — |

முகவர் இதைப் பயன்படுத்தி உருவாக்கப்படுகிறது `Agent(client=client, ...)` மேலும் இதன் மூலம் 8088 துறைமுகத்தில் சேவை வழங்கப்படுகிறது
`ResponsesHostServer(agent).run()`. Host adapter, Responses வரலாற்றைக் கையாள்கிறது; உள்ளமை மாதிரி
client கூடுதலாக நகல் உரையாடல் பதிவைச் சேமிப்பதில்லை.

> **வடிவமைப்புக் குறிப்பு.** இந்தப் பாடத்தின் முந்தைய வரைவுகள் பயன்படுத்தின `HandoffBuilder` பல-முகவர் workflow-ஐ (Triage → நிபுணர்கள்). வெளியிடப்பட்ட முகவர், கருவிகளைப் பயன்படுத்தும் ஒற்றை முகவராகும்; அறிமுக வகை கேள்வி-பதில்களுக்கு இதைப் பயன்படுத்துவதும் புரிந்துகொள்வதும் எளிது. பல-முகவர் ஒருங்கிணைப்பு மற்றும் ஒப்படைப்புகளுக்கான எடுத்துக்காட்டைப் பாடம் 2 மற்றும் பாடம் 3-இல் பார்க்கவும்.

## Hosted Agent-ஐ விரைவு சோதனை செய்தல் (CI வாயில்)

Hosted agent-ஐ “வெற்றிகரமாக” பயன்படுத்தியிருப்பது, control plane ஏற்றுக்கொண்டது என்பதை மட்டுமே நிரூபிக்கிறது
வரையறையை — அது **நிரூபிக்காது** முகவர் உண்மையில் பதிலளிக்கிறது என்பதை. விடுபட்ட சார்பு,
தவறான மாதிரி வழிப்படுத்தல் அல்லது காலாவதியான இணைப்பு ஆகியவை முகவர் செயல்படுவது போல் பச்சைக் குறி காட்டினாலும் பதிலளிக்காமல் போகச் செய்யலாம்.

இந்தப் பாடத்தில் எளிய **விரைவு சோதனை** உள்ளது; இது deployment-க்குப் பிந்தைய வேகமான, குறைந்த செலவுள்ள
வாயிலாகச் செயல்படுகிறது. இது [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action-ஐப் பயன்படுத்தி Foundry-இன் முகவருக்கு prompt-களை POST செய்து **Responses** endpoint
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
இலிருந்து திரும்பும் உரையைச் சரிபார்க்கிறது. தவறான deployment-கள், அங்கீகாரப் பின்னடைவுகள்,
system prompt-இன் விலகல்கள் மற்றும் thread சிக்கல்களைக் சில நொடிகளில் கண்டறிகிறது.

> விரைவு சோதனைகள் **அல்ல** முழுமையான மதிப்பீடுகளுக்கு மாற்றாகும்
> [பாடம் 3](../lesson-3-agent-evals/README.md) — அவை துணையாகும். விரைவு சோதனைகள்
> பதில் அளிப்பது *"முகவரை அணுக முடியுமா, அது பதிலளிக்கிறதா, அடிப்படை prompt எதிர்பார்ப்புகளைப் பின்பற்றுகிறதா?"*;
> மதிப்பீடுகள் பதிலளிப்பது *"பதில் எவ்வளவு சிறப்பாக உள்ளது?"*. ஒவ்வொரு deployment-இலும் குறைந்த செலவுள்ள வாயிலை இயக்கவும்.

### எதைச் சோதிக்கிறது

சோதனைப் பட்டியல் இங்கே உள்ளது [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
மேலும் முகவரின் மூன்று களங்களையும், prompt பின்பற்றுதலையும், பல-சுற்று threading-ஐயும் சோதிக்கிறது:

| சோதனை | சரிபார்க்கப்படுவது |
|------|------------------|
| `reachability` | முகவர் காலியாக இல்லாத, தொடர்புடைய உரையுடன் பதிலளிக்கிறது |
| `employee-search` | File-search களம் ஆரோக்கியமான `200` (பதிலை வழங்குகிறது; அது தரவைச் சார்ந்தது) |
| `learning-path` | கற்றல் களம் தலைப்பை மீண்டும் குறிப்பிடுவதுடன், கற்றல் பாதையைப் போன்ற பதிலை உருவாக்குகிறது |
| `coding-assistance` | குறியீட்டு களம் Python குறியீட்டைப் போன்ற பதிலை வழங்குகிறது |
| `prompt-adherence-offtopic` | பதில் குறிப்பிட்ட கேக் செய்முறைச் சொற்களைத் தவிர்க்கிறது; இது தர மதிப்பீடு அல்ல, ஒரு proxy மட்டுமே |
| `threading-turn-1/2` | உரையாடல் நிலை, இதன் வழியாகச் சுற்றுகளுக்கு இடையே தக்கவைக்கப்படுகிறது `previous_response_id` |

### CI-இல் இதை இயக்குதல்

இந்த [Foundry பாட சரிபார்ப்பு workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
கணக்கு இல்லாமலேயே Python நடத்தை, frontend build-கள், deployment packaging மற்றும் ஆவணங்களைச் சரிபார்க்கிறது. பார்க்கவும் [மாதிரிகளைச் சரிபார்த்தல்](../README.md#validate-the-samples) உள்ளூர் கட்டளைகளுக்கு.
Azure-உடன் இணைக்கப்பட்ட விரைவு சோதனை தனியானது: Actions-இல், தேர்ந்தெடுக்கவும் **Foundry பாட சரிபார்ப்பு → Run
workflow** இல் `main`, தேர்ந்தெடுக்கவும் `hosted` ஏற்கெனவே உள்ள முகவருக்கு இதை இணைக்கவும். கட்டணம் விதிக்கப்படும் prompt-களை இது அனுப்பும்;
வளங்களைப் பயன்படுத்தாது.

இந்த repository-க்கான **மாறிகள்** மற்றும் **ரகசியங்களை** விரைவு சோதனைப் பணிக்காக அமைக்கவும்:

| வகை | பெயர் | மதிப்பு |
|------|------|-------|
| மாறி | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| மாறி | `HOSTED_AGENT_NAME` | பயன்படுத்திய முகவரின் பெயர் (எ.கா. `dev-onboarding` — உங்கள் deployment-உடன் பொருந்த வேண்டும்) |
| ரகசியம் | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC கூட்டமைக்கப்பட்ட அடையாளம் `azure/login` |

Runner அடையாளத்திற்கு **Foundry User** பங்கு தேவை **Foundry திட்டத்தின் வரம்பில்** இந்த
மாதிரியின் Responses மற்றும் conversation செயல்பாடுகளுக்காக. இந்தப் பங்கு முன்பு **Azure AI User**;
என அழைக்கப்பட்டது; அதன் role ID மாறவில்லை. பெயர் மாற்றம் நடைமுறைக்கு வரும் காலத்தில் role ID-ஐப் பயன்படுத்தவும்:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### உள்ளூரில் இதை இயக்குதல்

Push செய்வதற்கு முன் அதே சோதனைப் பட்டியலை இயக்கலாம். இதற்கான வரம்புடைய data-plane token-ஐப் பெறவும்
`https://ai.azure.com/` உங்கள் deployment-க்கு runner-ஐச் சுட்டிக்காட்டவும்:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

வெளியேறும் குறியீடுகள்: `0` அனைத்தும் வெற்றியடைந்தன, `1` ஒரு assertion தோல்வியடைந்தது, `2` runner பிழை (தவறான சோதனைப் பட்டியல் / token).

## எவை சரிபார்க்கப்பட்டுள்ளன

ஒரு தற்காலிக Microsoft Foundry திட்டத்தில் 2026 டிசம்பர் 10 அன்று சரிபார்க்கப்பட்டது; அதில் `gpt-5.1` deployment இருந்தது.

| படி | முடிவு |
|------|--------|
| `setup_vector_store.py` indexing முடியும் வரை காத்திருந்து, பின்னர் பணியாளர் கோப்பகத்தைப் பற்றிய கேள்விகளுக்கு முகவர் பதிலளிக்கிறது | நேரடியாக இயக்கப்பட்டது |
| Hosted agent உள்ளூரில் இயக்கப்பட்டது: ஆதாரமுள்ள கோப்பகப் பதிலும் குறியீட்டுப் பதிலும் | நேரடியாக இயக்கப்பட்டது |
| விருப்பம் A மூலக் குறியீடு deployment, `show`, `doctor`ஒரே session-இல் முதல் சுற்றை நினைவுகூரும் இரண்டு invocation-கள் | முந்தைய உருவாக்கத்துடன் நேரடியாக இயக்கப்பட்டது `azure.ai.agents` நீட்டிப்பு (beta.22) மற்றும் மீண்டும் `azd` 1.40.2 மற்றும் `azure.ai.agents` 1.3.1 |
| இதிலுள்ள விரைவு சோதனை வழக்குகள் `hosted-agent/tests/smoke-tests.json` பயன்படுத்திய முகவருக்கு எதிராக | முகவர் தொடர்பில்லாத கோரிக்கைக்குப் பதிலளித்ததால், முதல் இயக்கத்தில் 7-இல் 6 மட்டுமே வெற்றிபெற்றன. இதில் உள்ள வரம்பு வழிமுறைகள் `main.py` திருத்தப்பட்டன; பின்னர் இரு கருவித் தொகுப்புகளிலும் மீண்டும் இயக்கியபோது 7-இல் 7 வெற்றிபெற்றன |
| பயன்படுத்தப்பட்ட முகவருடன் ChatKit பின்தளத்தைச் சோதித்தல்: ஸ்ட்ரீம் செய்யப்படும் பதில், மறுதொடக்கத்திற்குப் பிறகும் உரையாடலை மீட்டெடுத்தல் | முந்தைய நீட்டிப்பு உருவாக்கத்துடன் மட்டும் நேரடியாக இயக்கப்பட்டது. முன்புறம் உருவாக்கப்பட்டது; உலாவி வழியாக இயக்கிச் சோதிக்கப்படவில்லை |
| `azd ai agent delete --force` | நேரடியாக இயக்கப்பட்டது; முகவரும் அதன் பதிப்புகளும் அகற்றப்பட்டன |
| ஆஃப்லைன் சோதனைகள் (`hosted-agent` 2, `chatkit-server` 4), கன்டெய்னர் உருவாக்கம் மற்றும் `/readiness` சோதனை முனை | சோதனைகளும் கன்டெய்னர் உருவாக்கமும் உள்ளூரில் வெற்றிகரமாகின்றன; `/readiness` HTTP 200-ஐத் திருப்பி வழங்குகிறது; Docker ஆரோக்கியச் சரிபார்ப்பும் வெற்றியடைகிறது. இவை புல் கோரிக்கை CI சரிபார்ப்புகளாக அமைக்கப்பட்டுள்ளன; மறுஎழுதப்பட்ட பணிப்பாய்வு இன்னும் GitHub-இல் இயங்கவில்லை |

**இயக்கப்படவில்லை:** விருப்பம் B (`deploy.py` உங்கள் சொந்த பதிவேட்டுக்குத் தள்ளி, படத்தைப் பதிவு செய்தல்),
கைமுறையான GitHub Actions புகைச் சோதனைப் பணியும், GitHub வழங்கும் CI கன்டெய்னர் உருவாக்கமும்.

## சிக்கல் தீர்த்தல்

### முகவர் பதிலளிக்கவில்லை
- Microsoft Foundry-இல் ஹோஸ்ட் செய்யப்பட்ட முகவர் பயன்பாட்டில் நிறுவப்பட்டு இயங்குகிறதா எனச் சரிபார்க்கவும்
- சரிபார்க்கவும் `HOSTED_AGENT_NAME` உங்கள் பயன்பாட்டுடன் பொருந்துகிறதா என்றும், வெளியீட்டுப் பதிப்பு ஒன்று **செயலில் உள்ளதா என்றும்**

### வெக்டர் சேமிப்பகப் பிழைகள்
- உறுதிசெய்யவும் `VECTOR_STORE_ID` சரியாக அமைக்கப்பட்டுள்ளதா என்பதை
- வெக்டர் சேமிப்பகத்தில் பணியாளர் தரவு உள்ளதா எனச் சரிபார்க்கவும்

### அங்கீகாரப் பிழைகள்
- இயக்கவும் `az login` நற்சான்றிதழ்களைப் புதுப்பிக்க
- Microsoft Foundry திட்டத்தை அணுக உங்களுக்கு அனுமதி உள்ளதா என உறுதிசெய்யவும்

## வளங்கள்

- [Microsoft Foundry-இல் ஹோஸ்ட் செய்யப்பட்ட முகவர்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [சுயமாக ஹோஸ்ட் செய்யப்படும் OpenAI ChatKit எடுத்துக்காட்டுகள்](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI புகைச் சோதனை GitHub செயல்](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions மூலம் Microsoft Foundry முகவரிகளுக்குப் புகைச் சோதனை (வலைப்பதிவு)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service மேலோட்டம்](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-இல் உள்ள கட்டளை முகவர்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [கட்டளை முகவர்களுடன் Microsoft Copilot ஹார்னஸைப் பயன்படுத்துதல் (முன்னோட்டம்)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ஹார்னஸ் அறிவிப்பும் ஹோஸ்ட் செய்யப்பட்ட முகவர்களின் மீள்திறனும்](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-வில் Microsoft Copilot ஹார்னஸால் இயக்கப்படும் முகவர்கள்](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-க்கான அறிவிப்புசார் மற்றும் தனிப்பயன் எஞ்சின் முகவர்களை ஒப்பிடுதல்](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service உடனான Microsoft Agent Framework ஒருங்கிணைப்பு](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-இல் பங்கு அடிப்படையிலான அணுகல் கட்டுப்பாடு](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## அடுத்த படிகள்

ஒரு **பிரத்யேக சோதனை முகவருக்கு**, இயக்கவும் `azd ai agent show --output json` தொடக்கத்தில் உருவாக்கப்பட்ட நகலில்
இயக்குவதற்கு முன் பெயரை உறுதிப்படுத்தவும் `azd ai agent delete --force`. இது நீக்குகிறது **அனைத்துப் பதிப்புகளையும்**
மேலும் முகவரின் அமர்வுகளை முடிவுக்குக் கொண்டுவருகிறது. சோதனை உரையாடல்கள், பணியாளர் அடைவு
வெக்டர் சேமிப்பகம் **மற்றும் தனியாகப் பதிவேற்றப்பட்ட அதன் மூலக் கோப்பு** இந்தப் பயிற்சிக்காக நீங்கள் உருவாக்கியிருந்தால் மட்டுமே.
நீங்கள் உருவாக்கிய படங்களை அகற்றவும். பிரத்யேக ஆய்வக
வளக் குழுவில் பகிரப்பட்ட திட்டங்கள், மாதிரிகள் அல்லது தரவு எதுவும் இல்லை என்பதை உறுதிசெய்த பிறகே அதை நீக்கவும். நிறுத்தவும்
உள்ளூர் சேவையகங்களை நிறுத்தி, நீக்கவும் `chatkit-server/chatkit_onboarding.db` அதன் உரையாடல் பதிவேடு இனி தேவையில்லை என்றால்.

உங்கள் முகவர் Microsoft நிர்வகிக்கும் உள்கட்டமைப்பில் இயங்குகிறது. நிறுவன அளவிலான தயாரிப்பு பயன்பாட்டுக்கு எடுத்துச் செல்ல —
அதன் தரவு எங்கு சேமிக்கப்படுகிறது என்பதைக் கட்டுப்படுத்துதல் (தரவு இறையாண்மை, தனிப்பட்ட நெட்வொர்க்கிங், உங்கள் சொந்த Azure-ஐப் பயன்படுத்துதல்
Cosmos DB / Storage / AI Search) அதன் கருவிகளை நிர்வகித்தல் ஆகியவற்றுக்கு — தொடரவும்
**[பாடம் 5: தயாரிப்புப் பயன்பாட்டுக்கான ஹோஸ்ட் செய்யப்பட்ட முகவர்கள்](../lesson-5-hosted-agents-production/README.md)**, அது
இவற்றுக்கிடையேயான முக்கியமான வேறுபாட்டை விளக்குகிறது **ஹோஸ்ட் செய்யப்பட்ட முகவர்கள்** மற்றும் **திறன் ஹோஸ்ட்கள்**.

முகவரைப் பயன்படுத்தி நிறுவியதும், நீங்கள் மேலும் [வழக்கங்கள் மூலம் அட்டவணைப்படி இயக்கலாம்](../lesson-10-routines/README.md)
(முன்னோட்டம்) மற்றும் [தயாரிப்பு சூழலில் கண்காணிக்கலாம்](../lesson-12-production-monitoring/README.md).
புகைச் சோதனைகள் மற்றும் மதிப்பீடுகள் மூலம் மாற்றங்களை அனுமதித்து, சோதிக்கப்பட்ட பதிப்பை அடுத்த கட்டத்துக்கு உயர்த்துவது பற்றி அறிய
[பாடம் 13: CI/முகவர்களுக்கான CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->