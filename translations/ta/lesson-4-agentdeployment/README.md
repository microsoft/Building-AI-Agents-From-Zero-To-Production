# பாடம் 4: Microsoft Foundry Hosted Agents மூலம் முகவரைப் பயன்படுத்துதல் + ChatKit

இந்தப் பாடத்தில், கருவிகளைப் பயன்படுத்தும் முகவரை Microsoft Foundry-க்கு hosted agent ஆகப் பயன்படுத்துவதும், அதனுடன் தொடர்புகொள்ள ChatKit அடிப்படையிலான frontend ஒன்றை உருவாக்குவதும் விளக்கப்படுகின்றன.

## கட்டமைப்பு

Hosted agent என்பது **ஒற்றை `DevOnboardingAgent`** (இயங்கும் `gpt-5.1`) இரண்டு hosted கருவிகளைப் பயன்படுத்தி டெவலப்பர் onboarding தொடர்பான கேள்விகளுக்குப் பதிலளிக்கிறது: ஒன்று **File Search** பணியாளர் அடைவு vector store-இல் செயல்படும் கருவி; மற்றொன்று **Microsoft Learn MCP** கருவி. ChatKit React frontend, FastAPI backend-உடன் தொடர்புகொள்கிறது; அது Foundry-யின் **Responses API**.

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

1. **Microsoft Foundry திட்டம்** நீங்கள் பயன்படுத்தும் கருவிகளையும் hosted agents-ஐயும் ஆதரிக்கும் பகுதியில்
   (இந்தப் பாடத்தின் எடுத்துக்காட்டில் North Central US பயன்படுத்தப்படுகிறது; சரிபார்க்கவும் [தற்போதைய கிடைக்கும் நிலை](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** அங்கீகரிக்கப்பட்ட (`az login`)
3. **Azure Developer CLI** (`azd`) பரிந்துரைக்கப்படும் deployment-க்காக Microsoft Foundry extension உடன்
4. **Python 3.13** hosted runtime-க்காக (ChatKit Python 3.12-ஐயும் ஆதரிக்கிறது), மேலும் **Node.js 22.12+** Vite-க்காக
5. ஒரு `gpt-5.1` deployment மற்றும் பணியாளர் அடைவு vector store **அதே திட்டத்தில்**. பயன்படுத்தவும் [பாடநெறி vector-store அமைவு script-ஐ](../../../setup_vector_store.py) தேவைப்பட்டால்.
6. இந்த **Foundry Project Manager** பயன்படுத்த, மேலும் முகவரின் அடையாளத்திற்குப் பொருத்தமான மாதிரி மற்றும் கருவி அணுகல் தேவை. பார்க்கவும் [hosted agent அனுமதிகள்](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## விரைவு தொடக்கம்

> **Hosted agent ஏன்??** Prompt agent மூலம், மாதிரி, வழிமுறைகள்
> மற்றும் ஆதரிக்கப்படும் கருவிகளின் அமைப்பை Foundry இயக்கும்; hosted agent உங்கள் சொந்தக் குறியீட்டையும் framework-ஐயும் இயக்கும்.
> Microsoft Agent Framework orchestration, சார்புகள் மற்றும் எதிர்கால handoffs மீதான கட்டுப்பாட்டை இந்தப் பாடம் தக்கவைத்துக்கொள்கிறது;
> அதே நேரத்தில் hosting-ஐ Foundry நிர்வகிக்கிறது.
> கீழே உள்ள deployment, பாடங்கள் 2–3-இன் முழு multi-agent
> workflow-இல் அல்ல; கருவியைப் பயன்படுத்தும் ஒரே onboarding முகவரிலிருந்து தொடங்குகிறது.
> மீண்டும் பார்க்கவும்: [பாடம் 1-இல் முகவர் வகையைத் தேர்ந்தெடுத்தல்](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> உங்கள் சூழலுக்கான runtime-ஐத் தேர்வுசெய்வதற்கு முன்.

### 1. சூழல் மாறிகளை அமைக்கவும்

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent-ஐப் பயன்படுத்தவும்

**விருப்பம் A: மூலக் குறியீட்டை இதைப் பயன்படுத்தி deploy செய்யவும் `azd` (பரிந்துரைக்கப்படுகிறது; Docker அல்லது registry தேவையில்லை).** தொடங்கவும்
`lesson-4-agentdeployment`. Manifest, ஏற்கெனவே உள்ள திட்டத்தையும் மாதிரியையும் பயன்படுத்துகிறது; இந்த மாதிரியை இயக்குவதற்காக
புதிய திட்டத்தை உருவாக்க வேண்டாம். பயன்படுத்தும்போது `azd` 1.40.2 மற்றும் `azure.ai.agents` 1.3.1
extension உடன், தொடர்பாடல் இல்லாத Python scaffold இயல்பாக code deployment-ஐத் தேர்ந்தெடுக்கிறது. இங்கு template
ஏற்கெனவே அதையே தேர்ந்தெடுக்கிறது: `codeConfiguration` Python 3.13-ஐக் குறிப்பிடுகிறது, மேலும் `main.py`. `azd deploy` தொலைநிலை build-க்காக
மூலக் குறியீட்டை பதிவேற்றுகிறது; அருகிலுள்ள Dockerfile-ஐ அது **உருவாக்காது** . சேவையின்
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) virtual environment, `.env` கோப்புகள் மற்றும்
பிற உள்ளூர் கோப்புகளை பதிவேற்றத்திலிருந்து விலக்குகிறது. Deployment-களுக்கும் invocation-களுக்கும் கட்டணம் விதிக்கப்படலாம்.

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

இதற்காகப் புதிதாக ஒரு இலக்கு கோப்பகத்தைப் பயன்படுத்தவும் `init`; பின்னர் வரும் `azd` கட்டளைகளை இயக்கி, முகவரில் மாற்றங்களை அந்த
தொடக்கநிலை நகலில் செய்யவும். திட்டத்தின் **resource ID-ஐ** இதற்காகப் பயன்படுத்தவும் `--project-id`, அதன் HTTPS API endpoint-ஐ அல்ல.
Deployment இதைப் படிக்கிறது `azd` சூழலை, **அல்ல** உங்கள் பாடத்தை `.env`. Manifest மாதிரி மற்றும் vector-store மதிப்புகளை வழங்குகிறது. உங்கள் பதிப்பு `FOUNDRY_PROJECT_ENDPOINT`;
செயலில் உள்ளது எனக் காட்டும் வரை காத்திருந்து,
**செயலில்**, இருந்ததும் பாடத்தில் உள்ள `HOSTED_AGENT_NAME` மதிப்பை `.env` இதற்கு மாற்றவும் **deploy செய்யப்பட்ட முகவரின் பெயரை**
இங்கிருந்து `show`. வேறொருவரின் முகவர் பெயரை மீண்டும் பயன்படுத்தினால், அவர்களின் முகவரின் பதிப்பு உருவாகும்.
Endpoint, session கோப்புகள் மற்றும் பதிவுகளை ஆய்வு செய்ய, பார்க்கவும் [deploy செய்யப்பட்ட hosted agent-ஐ இயக்குதல்
முகவர்](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
பார்க்கவும் [Agent Framework உடன் hosting செய்தல்](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**விருப்பம் B: உங்கள் சொந்த Linux container-ஐப் பதிவு செய்யவும்.** ஏற்கெனவே உள்ள registry-ஐப் பயன்படுத்தவும். அதில் push செய்யும் அணுகல் உங்களுக்குத் தேவை;
மேலும் Foundry திட்டத்தின் managed identity-க்கு **AcrPull** (அல்லது **Container Registry Repository
Reader** ABAC இயக்கப்பட்ட registry-இல்). பார்க்கவும் [container தேவைகள் மற்றும் அனுமதிகள்](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
அமைக்கவும் `IMAGE_URI` பாடத்தில் உள்ள மதிப்பை `.env` registry login server, repository மற்றும் தனித்துவமான tag-ஆக.
இங்கிருந்து `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry தானாகவே பதிவுசெய்யப்பட்ட ஒவ்வொரு பதிப்பையும் உருவாக்குகிறது. விருப்பமான [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ஒரு ACR மற்றும் resource group-ஐ மட்டுமே உருவாக்குகிறது; அது Foundry-ஐ அமைக்கவோ registry role-களை ஒதுக்கவோ செய்யாது.

### 3. ChatKit Backend-ஐத் தொடங்கவும்

ஒரு **repository root-இல் உள்ள புதிய terminal-இல்**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

சேவையகம் இதை ஏற்றுகிறது `../.env`. உள்ளூர் readiness-ஐச் சரிபார்க்க இதைப் பார்வையிடவும் `http://127.0.0.1:8001/health` Foundry-ஐ அழைக்காமல்
செய்தி அனுப்பும்போது, உங்கள் developer அடையாளத்தையும் குறிப்பிடப்பட்ட முகவரின் இயல்புநிலை release-ஐயும் பயன்படுத்துகிறது.
ChatKit தனது உள்ளூர் SQLite உரையாடல் பதிவை வைத்துக்கொண்டு, ஒவ்வொரு turn-உடனும் சமீபத்திய செய்திகளை அனுப்புகிறது.
ஒவ்வொரு turn-உடனும்.

### 4. ChatKit Frontend-ஐத் தொடங்கவும்

மற்றொரு **repository root-இல் உள்ள புதிய terminal-இல்**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

திறக்கவும் `http://localhost:3000`. Vite, `/chatkit` ஐ proxy செய்கிறது `127.0.0.1:8001`க்கு; நீங்கள்
backend port-ஐ மாற்றினால், Vite-ஐத் தொடங்கும்போது இதை அமைக்கவும் `BACKEND_URL` . இரண்டு சேவையகங்களும் **ஒரு பயனருக்கான உள்ளூர் demo-கள்**.
Proxy அல்லது backend-ஐ மற்ற பயனர்களுக்குத் திறந்துவிட வேண்டாம். Production-க்கு அங்கீகாரம், பயனருக்கெனத் தனியான
store context, அதே origin-இல் உள்ள `/chatkit` route, மேலும் frontend உருவாக்கப்படும் நேரத்தில் பதிவு செய்யப்பட்ட பொதுவான `VITE_CHATKIT_API_DOMAIN_KEY`
தேவை. உலாவிக்கும் OpenAI ChatKit CDN-ஐ அணுகும் வசதி தேவை.

### 5. பயன்பாட்டைச் சோதிக்கவும்

திறக்கவும் `http://localhost:3000` உங்கள் உலாவியில், இந்தக் கேள்விகளை முயற்சிக்கவும்:

**பணியாளர் தேடல்:**
- "நான் இங்கே புதிதாகச் சேர்ந்துள்ளேன்! Microsoft-இல் யாராவது பணியாற்றியிருக்கிறார்களா?"
- "Azure Functions அனுபவம் உள்ளவர் யார்?"

**கற்றல் வளங்கள்:**
- "Kubernetes-க்கான கற்றல் பாதையை உருவாக்கவும்"
- "Cloud architecture-க்காக நான் எந்தச் சான்றிதழ்களைப் பெற வேண்டும்?"

**குறியீட்டு உதவி:**
- "CosmosDB-உடன் இணைப்பதற்கான Python குறியீட்டை எழுத உதவுங்கள்"
- "Azure Function-ஐ உருவாக்குவது எப்படி என்று காட்டுங்கள்"

**இரண்டு கருவிகளையும் உள்ளடக்கும் கேள்விகள்:**
- "நான் cloud engineer ஆகப் பணியைத் தொடங்குகிறேன். யாருடன் தொடர்புகொள்ள வேண்டும், என்ன கற்க வேண்டும்?"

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

Hosted agent என்பது **ஒற்றை முகவர்** (`DevOnboardingAgent`, இதில் வரையறுக்கப்பட்டுள்ளது `hosted-agent/main.py`) ; இது மூன்று onboarding துறைகளைக் கையாள்கிறது. தனித்தனி துணை முகவர்களை ஒருங்கிணைப்பதற்குப் பதிலாக, ஒவ்வொரு திறனையும் ஒரு கருவியாக வழங்குகிறது (அல்லது மாதிரியையே நேரடியாகச் சார்ந்திருக்கிறது):

| திறன் | கையாளப்படும் முறை | கருவி |
|-----------|------------------|------|
| **பணியாளர் தேடலும் தொடர்புகளும்** | பணியாளர் அடைவு vector store-இல் Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **கற்றலும் பயிற்சியும்** | Microsoft Learn MCP server (hosted MCP கருவி) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **குறியீட்டு உதவி** | இதன் மூலம் கையாளப்படுகிறது `gpt-5.1` மாதிரியால் நேரடியாக — வெளிப்புறக் கருவி இல்லை | — |

முகவர் இதைப் பயன்படுத்தி உருவாக்கப்படுகிறது `Agent(client=client, ...)` மேலும் இதனுடன் port 8088-இல் சேவை வழங்கப்படுகிறது
`ResponsesHostServer(agent).run()`. Host adapter, Responses வரலாற்றைக் கையாள்கிறது; உள்ளமைந்த மாதிரி
client கூடுதலாக நகல் உரையாடல் பதிவைச் சேமிப்பதில்லை.

> **வடிவமைப்புக் குறிப்பு.** இந்தப் பாடத்தின் முந்தைய வரைவுகளில் `HandoffBuilder` multi-agent workflow (Triage → நிபுணர்கள்)பயன்படுத்தப்பட்டது. வெளியிடப்பட்ட முகவர், கருவிகளைப் பயன்படுத்தும் ஒற்றை முகவர்; onboarding பாணி கேள்வி-பதில்களுக்கு deploy செய்வதும் புரிந்துகொள்வதும் எளிது. Multi-agent orchestration மற்றும் handoffs எடுத்துக்காட்டுக்கு, பாடம் 2 மற்றும் பாடம் 3-ஐப் பார்க்கவும்.

## Hosted Agent-ஐ விரைவாகச் சோதித்தல் (CI வாயில்)

Hosted agent-ஐ “வெற்றிகரமாக” deploy செய்திருப்பது, control plane அதன்
வரையறையை ஏற்றுக்கொண்டது என்பதை மட்டுமே நிரூபிக்கிறது — அது **நிரூபிக்காது** முகவர் உண்மையில் பதிலளிக்கிறாரா என்பதை. விடுபட்ட சார்பு,
தவறான மாதிரி வழிப்படுத்தல் அல்லது காலாவதியான இணைப்பு காரணமாக, பச்சை நிறத்தில் இருந்தும் பதிலளிக்காத முகவராகிவிடலாம்.

இந்தப் பாடத்தில் எளிமையான **smoke test** ஒன்று வழங்கப்படுகிறது; இது deployment-க்குப் பிந்தைய விரைவான, குறைந்த செலவிலான
சரிபார்ப்பு வாயிலாகச் செயல்படுகிறது. இது [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action-ஐப் பயன்படுத்தி, Foundry முகவருக்கு prompt-களை POST செய்து **Responses** endpoint-இலிருந்து திரும்பும் உரையைச் சரிபார்க்கிறது.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
இது சில நொடிகளில் செயலிழந்த deployment-கள், அங்கீகாரப் பின்னடைவுகள்,
system prompt விலகல்கள் மற்றும் threading கோளாறுகளைக் கண்டறிகிறது.

> Smoke test-கள் **அல்ல** இதில் உள்ள முழுமையான மதிப்பீடுகளுக்கு மாற்றாகும்
> [பாடம் 3](../lesson-3-agent-evals/README.md) — அவை துணையாகச் செயல்படுகின்றன. Smoke test-கள் இதற்குப் பதிலளிக்கின்றன:
> முகவரை அணுக முடியுமா, அவர் பதிலளிக்கிறாரா, அடிப்படை prompt எதிர்பார்ப்புகளைப் பின்பற்றுகிறாரா? *"முகவரை அணுக முடியுமா, பதிலளிக்கிறாரா, அடிப்படை prompt எதிர்பார்ப்புகளைப் பின்பற்றுகிறாரா?"*;
> மதிப்பீடுகள் இதற்குப் பதிலளிக்கின்றன: *"பதில் எவ்வளவு சிறப்பாக உள்ளது?"*. ஒவ்வொரு deployment-இலும் குறைந்த செலவிலான சரிபார்ப்பு வாயிலை இயக்கவும்.

### எவை சோதிக்கப்படுகின்றன

சோதனைப் பட்டியல் இங்கு உள்ளது [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
இது முகவரின் மூன்று துறைகளையும், prompt பின்பற்றுதலையும், பல-turn threading-ஐயும் சோதிக்கிறது:

| சோதனை | சரிபார்க்கப்படுவது |
|------|------------------|
| `reachability` | முகவர் வெறுமையல்லாத, பொருத்தமான உரையுடன் பதிலளிக்கிறார் |
| `employee-search` | File-search துறை சரியான `200` (பதிலை வழங்குகிறது; அது தரவைச் சார்ந்தது) |
| `learning-path` | கற்றல் துறை, தலைப்பை எதிரொலித்து, கற்றல் பாதை போன்ற பதிலை உருவாக்குகிறது |
| `coding-assistance` | குறியீட்டுத் துறை, Python குறியீடு வடிவிலான பதிலை வழங்குகிறது |
| `prompt-adherence-offtopic` | பதில் குறிப்பிட்ட கேக் செய்முறைச் சொற்களைத் தவிர்க்கிறது; இது தர மதிப்பீடு அல்ல, ஒரு மாற்றுச் சுட்டி |
| `threading-turn-1/2` | உரையாடல் நிலை, turn-களுக்கிடையே இதன் மூலம் தக்கவைக்கப்படுகிறது `previous_response_id` |

### CI-இல் இயக்குதல்

இந்த [Foundry பாடநெறி சரிபார்ப்பு workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure கணக்கு இல்லாமலேயே Python நடத்தை, frontend build-கள், deployment packaging மற்றும் ஆவணங்களைச் சரிபார்க்கிறது. பார்க்கவும்
உள்ளூர் கட்டளைகளுக்கு [மாதிரிகளைச் சரிபார்த்தல்](../README.md#validate-the-samples) .
Azure-உடன் இணைக்கப்பட்ட smoke test தனியானது: Actions-இல், தேர்ந்தெடுக்கவும் **Foundry course validation → Run
workflow-ஐ** இல் `main`, தேர்ந்தெடுக்கவும் `hosted` ஏற்கெனவே உள்ள முகவரைச் சுட்டிக்காட்டவும். கட்டணம் விதிக்கப்படும் prompt-களை இது அனுப்பும்;
வளங்களை deploy செய்யாது.

இந்த repository **மாறிகள்** மற்றும் **ரகசியங்கள்** ஆகியவற்றை smoke job-க்காக அமைக்கவும்:

| வகை | பெயர் | மதிப்பு |
|------|------|-------|
| மாறி | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| மாறி | `HOSTED_AGENT_NAME` | Deploy செய்யப்பட்ட முகவரின் பெயர் (எ.கா. `dev-onboarding` — உங்கள் deployment-உடன் பொருந்த வேண்டும்) |
| ரகசியம் | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | இதற்கான OIDC கூட்டமை அடையாளம் `azure/login` |

Runner அடையாளத்திற்கு இது தேவை **Foundry User** பங்கு **Foundry project வரம்பில்** இந்த
மாதிரியின் Responses மற்றும் conversation செயல்பாடுகளுக்காக. இந்தப் பங்கு முன்பு **Azure AI User**;
என்று அழைக்கப்பட்டது; இதன் role ID மாறவில்லை. பெயர் மாற்றம் நடைமுறைக்கு வரும் காலத்தில் role ID-ஐப் பயன்படுத்தவும்:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### உள்ளூரில் இயக்குதல்

Push செய்வதற்கு முன்பே இதே பட்டியலை இயக்கலாம். இதற்கான வரம்புடன் data-plane token-ஐப் பெற்று
`https://ai.azure.com/` உங்கள் deployment-ஐப் பயன்படுத்துமாறு runner-ஐ அமைக்கவும்:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

வெளியேறும் குறியீடுகள்: `0` அனைத்தும் தேர்ச்சி, `1` ஒரு assertion தோல்வி, `2` runner பிழை (தவறான பட்டியல் / token).

## சரிபார்க்கப்படுவது

10 டிசம்பர் 2026 அன்று, தற்காலிக Microsoft Foundry திட்டத்தில் `gpt-5.1` deployment-ஐப் பயன்படுத்திச் சோதிக்கப்பட்டது.

| படி | முடிவு |
|------|--------|
| `setup_vector_store.py` indexing-க்காகக் காத்திருந்து, பின்னர் முகவர் பணியாளர் அடைவு தொடர்பான கேள்விகளுக்குப் பதிலளிக்கிறார் | நேரடி இயக்கம் |
| உள்ளூரில் Hosted agent இயக்கம்: ஆதாரத்துடன் கூடிய அடைவு பதிலும் குறியீட்டுப் பதிலும் | நேரடி இயக்கம் |
| விருப்பம் A மூலக் குறியீட்டு deployment, `show`, `doctor`, ஒரே session-இல் இரண்டு invocation-கள்; இரண்டாவது, முதல் turn-ஐ நினைவுகூர்கிறது | இதன் முந்தைய build-ஐக் கொண்டு நேரடி இயக்கம் `azure.ai.agents` extension (beta.22) மற்றும் மீண்டும் `azd` 1.40.2-ஐக் கொண்டு `azure.ai.agents` 1.3.1 |
| Smoke test வழக்குகள் `hosted-agent/tests/smoke-tests.json` deploy செய்யப்பட்ட முகவருக்கு எதிராக | முகவர் தொடர்பற்ற கோரிக்கைக்குப் பதிலளித்ததால், முதல் இயக்கத்தில் 7-இல் 6 தேர்ச்சி பெற்றன. இதில் உள்ள scope வழிமுறைகள் `main.py` மேம்படுத்தப்பட்டன; பின்னர் மீண்டும் இயக்கியதில், இரண்டு toolchain-களிலும் 7-இல் 7 தேர்ச்சி பெற்றன |
| deploy செய்யப்பட்ட முகவருக்கு எதிரான ChatKit backend: streaming பதில், மறுதொடக்கத்திற்குப் பிறகும் உரையாடல் மீள்பதிவு | முந்தைய extension build-ஐ மட்டும் கொண்டு நேரடி இயக்கம். Frontend உருவாக்கப்பட்டது; உலாவி வழியாகச் சோதிக்கப்படவில்லை |
| `azd ai agent delete --force` | நேரடி இயக்கம்; முகவரும் அதன் பதிப்புகளும் அகற்றப்பட்டன |
| ஆஃப்லைன் சோதனைகள் (`hosted-agent` 2, `chatkit-server` 4), கண்டெய்னர் உருவாக்கம் மற்றும் `/readiness` சோதனை ஆய்வு | சோதனைகளும் கண்டெய்னர் உருவாக்கமும் உள்ளூரில் வெற்றிகரமாக இயங்குகின்றன; `/readiness` HTTP 200-ஐத் திருப்பி அளிக்கிறது, மேலும் Docker health check வெற்றிகரமாகிறது. இவை pull request CI சரிபார்ப்புகளாக உள்ளமைக்கப்பட்டுள்ளன; மறுஎழுதப்பட்ட workflow இன்னும் GitHub-இல் இயங்கவில்லை |

**இயக்கப்படவில்லை:** விருப்பம் B (`deploy.py` உங்கள் சொந்த registry-க்கு push செய்து படத்தைப் பதிவு செய்வது),
கைமுறையான GitHub Actions smoke job மற்றும் GitHub-இல் ஹோஸ்ட் செய்யப்பட்ட CI கண்டெய்னர் உருவாக்கம்.

## சிக்கல்களைக் கண்டறிதல்

### ஏஜென்ட் பதிலளிக்கவில்லை
- ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட் Microsoft Foundry-இல் நிறுவப்பட்டு இயங்குகிறதா என்பதைச் சரிபார்க்கவும்
- சரிபார்க்கவும்: `HOSTED_AGENT_NAME` உங்கள் deployment-உடன் பொருந்துகிறதா என்பதையும், ஒரு release பதிப்பு **செயலில் உள்ளதா என்பதையும்**

### வெக்டர் ஸ்டோர் பிழைகள்
- உறுதிசெய்யவும்: `VECTOR_STORE_ID` சரியாக அமைக்கப்பட்டுள்ளது
- வெக்டர் ஸ்டோரில் பணியாளர் தரவு உள்ளதா என்பதைச் சரிபார்க்கவும்

### அங்கீகாரப் பிழைகள்
- இயக்கவும்: `az login` சான்றுகளைப் புதுப்பிக்க
- Microsoft Foundry திட்டத்தை அணுகும் உரிமை உங்களுக்கு உள்ளதா என்பதை உறுதிசெய்யவும்

## வளங்கள்

- [Microsoft Foundry-இல் ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit சுயமாக ஹோஸ்ட் செய்யும் எடுத்துக்காட்டுகள்](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions மூலம் Microsoft Foundry ஏஜென்ட்களை Smoke Test செய்தல் (வலைப்பதிவு)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service பற்றிய கண்ணோட்டம்](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-இல் prompt ஏஜென்ட்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt ஏஜென்ட்களுடன் Microsoft Copilot harness-ஐப் பயன்படுத்துதல் (முன்னோட்டம்)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness அறிவிப்பும் ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்களின் நம்பகத்தன்மையும்](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-இல் Microsoft Copilot harness மூலம் இயக்கப்படும் ஏஜென்ட்கள்](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-க்கான அறிவிப்புசார் மற்றும் தனிப்பயன் இயந்திர ஏஜென்ட்களை ஒப்பிடுதல்](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-ஐ Foundry Agent Service-உடன் ஒருங்கிணைத்தல்](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-இல் பங்கு அடிப்படையிலான அணுகல் கட்டுப்பாடு](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## அடுத்த படிகள்

ஒரு **தனிப்பட்ட சோதனை ஏஜென்டுக்கு**, இயக்கவும் `azd ai agent show --output json` தொடக்க அமைப்பு செய்யப்பட்ட நகலில்
இயக்குவதற்கு முன் பெயரை உறுதிப்படுத்தவும் `azd ai agent delete --force`. இது நீக்குகிறது **அனைத்து பதிப்புகளையும்**
மேலும் ஏஜென்டின் அமர்வுகளை முடிக்கிறது. சோதனை உரையாடல்கள், பணியாளர் அடைவு
வெக்டர் ஸ்டோர் **மற்றும் தனியாகப் பதிவேற்றிய அதன் மூலக் கோப்பு ஆகியவற்றை** இந்தப் பயிற்சிக்காக அவற்றை நீங்கள் உருவாக்கியிருந்தால் மட்டுமே நீக்கவும்.
நீங்கள் உருவாக்கிய படங்களை நீக்கவும். தனிப்பட்ட ஆய்வக
வளக் குழுவில் பகிரப்பட்ட திட்டங்கள், மாதிரிகள் அல்லது தரவு எதுவும் இல்லை என்பதை உறுதிப்படுத்திய பின்னரே அதை நீக்கவும். நிறுத்தவும்
உள்ளூர் சேவையகங்களை, மேலும் நீக்கவும் `chatkit-server/chatkit_onboarding.db` அதன் உரைநகல் இனி தேவையில்லை என்றால்.

உங்கள் ஏஜென்ட் Microsoft நிர்வகிக்கும் உள்கட்டமைப்பில் இயங்குகிறது. நிறுவன அளவிலான உற்பத்திச் சூழலுக்கு அதைக் கொண்டு செல்ல —
அதன் தரவு எங்கு சேமிக்கப்படுகிறது என்பதைக் கட்டுப்படுத்துதல் (தரவு இறையாண்மை, தனியார் நெட்வொர்க்கிங், உங்கள் சொந்த Azure-ஐக் கொண்டுவருதல்
Cosmos DB / Storage / AI Search) மற்றும் அதன் கருவிகளை நிர்வகித்தல் ஆகியவற்றுக்காக — தொடரவும்
**[பாடம் 5: உற்பத்திச் சூழலுக்கான ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்கள்](../lesson-5-hosted-agents-production/README.md)**, இது
இவற்றுக்கிடையிலான முக்கிய வேறுபாட்டை விளக்குகிறது: **ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்கள்** மற்றும் **திறன் ஹோஸ்ட்கள்.**.

ஏஜென்ட் நிறுவப்பட்டதும், நீங்கள் இதையும் செய்யலாம்: [routines மூலம் அட்டவணைப்படி அதை இயக்கவும்](../lesson-10-routines/README.md)
(முன்னோட்டம்) மற்றும் [உற்பத்திச் சூழலில் அதைக் கண்காணிக்கவும்](../lesson-12-production-monitoring/README.md).
smoke tests மற்றும் மதிப்பீடுகள் மூலம் மாற்றங்களைக் கட்டுப்படுத்தி, சோதிக்கப்பட்ட பதிப்பை வெளியிடுவது குறித்து அறிய:
[பாடம் 13: CI/CD ஏஜென்ட்களுக்கானது](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->