# មេរៀនទី 4៖ ដាក់ឱ្យប្រើប្រាស់ Agent ជាមួយ Microsoft Foundry Hosted Agents + ChatKit

មេរៀននេះបង្ហាញពីរបៀបដាក់ឱ្យប្រើប្រាស់ agent ដែលប្រើឧបករណ៍ទៅកាន់ Microsoft Foundry ជា hosted agent និងបង្កើត frontend ផ្អែកលើ ChatKit ដើម្បីធ្វើអន្តរកម្មជាមួយវា។

## ស្ថាបត្យកម្ម

hosted agent គឺជា **តែមួយ `DevOnboardingAgent`** (ដំណើរការលើ `gpt-5.1`) ដែលឆ្លើយសំណួរអំពីការណែនាំបុគ្គលិកថ្មីដល់អ្នកអភិវឌ្ឍ ដោយប្រើឧបករណ៍ដែលបានបង្ហោះពីរ៖ **File Search** ឧបករណ៍លើ vector store របស់ថតបុគ្គលិក និងឧបករណ៍ **Microsoft Learn MCP** ។ Frontend React របស់ ChatKit ទាក់ទងជាមួយ backend FastAPI ដែលហៅ agent តាមរយៈ **Responses API**.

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

## តម្រូវការជាមុន

1. **គម្រោង Microsoft Foundry** នៅក្នុងតំបន់ដែលគាំទ្រ hosted agents និងឧបករណ៍ដែលអ្នកប្រើ
   (North Central US ជាឧទាហរណ៍ក្នុងវគ្គសិក្សានេះ; សូមពិនិត្យ [ភាពអាចប្រើបានបច្ចុប្បន្ន](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ដែលបានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ (`az login`)
3. **Azure Developer CLI** (`azd`) ដែលមានផ្នែកបន្ថែម Microsoft Foundry សម្រាប់ការដាក់ឱ្យប្រើប្រាស់តាមវិធីដែលបានណែនាំ
4. **Python 3.13** សម្រាប់ runtime ដែលបានបង្ហោះ (ChatKit ក៏គាំទ្រ Python 3.12 ផងដែរ)និង **Node.js 22.12+** សម្រាប់ Vite
5. ការដាក់ឱ្យប្រើប្រាស់ `gpt-5.1` និង vector store របស់ថតបុគ្គលិក **នៅក្នុងគម្រោងតែមួយ**. ប្រើ [ស្គ្រីបរៀបចំ vector store របស់វគ្គសិក្សា](../../../setup_vector_store.py) ប្រសិនបើចាំបាច់។
6. តួនាទី **Foundry Project Manager** ដើម្បីដាក់ឱ្យប្រើប្រាស់ និងសិទ្ធិចូលប្រើម៉ូដែលនិងឧបករណ៍សមស្របសម្រាប់អត្តសញ្ញាណរបស់ agent។ សូមមើល [សិទ្ធិរបស់ hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ចាប់ផ្ដើមរហ័ស

> **ហេតុអ្វីត្រូវប្រើ hosted agent?** prompt agent អនុញ្ញាតឱ្យ Foundry ដំណើរការការកំណត់រចនាសម្ព័ន្ធនៃម៉ូដែល ការណែនាំ
> និងឧបករណ៍ដែលគាំទ្រ; hosted agent ដំណើរការកូដនិង framework ផ្ទាល់ខ្លួនរបស់អ្នក។
> វគ្គសិក្សានេះរក្សាការគ្រប់គ្រងលើការរៀបចំលំដាប់ការងាររបស់ Microsoft Agent Framework ភាពអាស្រ័យ និងការបញ្ជូនបន្តនាពេលអនាគត
> ខណៈដែល Foundry គ្រប់គ្រងការបង្ហោះ។
> ការដាក់ឱ្យប្រើប្រាស់ខាងក្រោមចាប់ផ្ដើមដោយ agent ណែនាំបុគ្គលិកថ្មីតែមួយដែលប្រើឧបករណ៍ មិនមែនលំហូរការងារ multi-agent ពេញលេញ
> ពីមេរៀនទី 2–3 ទេ។
> សូមពិនិត្យឡើងវិញអំពី [ការជ្រើសរើសប្រភេទ agent នៅក្នុងមេរៀនទី 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> មុនពេលជ្រើសរើស runtime សម្រាប់សេណារីយ៉ូផ្ទាល់ខ្លួនរបស់អ្នក។

### 1. រៀបចំអថេរបរិស្ថាន

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ដាក់ឱ្យប្រើប្រាស់ Hosted Agent

**ជម្រើស A៖ ដាក់ប្រភពកូដឱ្យប្រើប្រាស់ជាមួយ `azd` (ដែលបានណែនាំ; មិនត្រូវការ Docker ឬ registry ទេ).** ចាប់ផ្ដើមនៅក្នុង
`lesson-4-agentdeployment`. manifest ប្រើគម្រោងនិងម៉ូដែលដែលមានស្រាប់; កុំបង្កើត
គម្រោងថ្មីដោយគ្រាន់តែចង់ដំណើរការឧទាហរណ៍នេះ។ ជាមួយ `azd` 1.40.2 និងផ្នែកបន្ថែម `azure.ai.agents` 1.3.1
គំរូ Python ដែលមិនត្រូវការអន្តរកម្ម កំណត់លំនាំដើមជាការដាក់ពង្រាយកូដ។ នៅទីនេះ គំរូ
បានជ្រើសរើសវារួចហើយ៖ `codeConfiguration` កំណត់ Python 3.13 និង `main.py`. `azd deploy` ផ្ទុកឡើង
ប្រភពកូដសម្រាប់ការបង្កើតពីចម្ងាយ; វាមិន **បាន** បង្កើត Dockerfile ដែលនៅក្បែរនោះទេ។ សេវា
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) មិនរាប់បញ្ចូលបរិស្ថាននិម្មិត `.env` ឯកសារ
និងវត្ថុផ្សេងទៀតក្នុងតំបន់ពីការផ្ទុកឡើង។ ការដាក់ឱ្យប្រើប្រាស់និងការហៅប្រើអាចមានការគិតថ្លៃ។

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

ប្រើថតគោលដៅថ្មីសម្រាប់ `init`; ដំណើរការ `azd` ពាក្យបញ្ជាបន្ទាប់ និងធ្វើការផ្លាស់ប្ដូរ agent នៅក្នុងច្បាប់ចម្លងដែលបាន
ចាប់ផ្ដើមរួចនោះ។ ប្រើ **resource ID** របស់គម្រោងសម្រាប់ `--project-id`, មិនមែន HTTPS API endpoint របស់វាទេ។
ការដាក់ឱ្យប្រើប្រាស់អាន `azd` បរិស្ថាន **មិនមែន** មេរៀនរបស់អ្នកទេ `.env`. Foundry បញ្ចូល `FOUNDRY_PROJECT_ENDPOINT`;
ខណៈដែល manifest ផ្ដល់តម្លៃម៉ូដែលនិង vector store។ រង់ចាំរហូតដល់កំណែរបស់អ្នកបង្ហាញស្ថានភាពថា
**សកម្ម**, បន្ទាប់មកកំណត់ `HOSTED_AGENT_NAME` នៅក្នុងមេរៀន `.env` ទៅជា **ឈ្មោះ agent ដែលបានដាក់ឱ្យប្រើប្រាស់**
ពី `show`. ការប្រើឈ្មោះ agent របស់អ្នកដទៃឡើងវិញនឹងបង្កើតកំណែថ្មីនៃ agent របស់ពួកគេ។
ដើម្បីពិនិត្យ endpoint ឯកសារ session និងកំណត់ហេតុ សូមមើល [ប្រតិបត្តិការ hosted agent ដែលបានដាក់ឱ្យប្រើប្រាស់
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
សូមមើល [ការបង្ហោះជាមួយ Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ជម្រើស B៖ ចុះបញ្ជី Linux container ផ្ទាល់ខ្លួន.** ប្រើ registry ដែលមានស្រាប់។ អ្នកត្រូវមានសិទ្ធិ push
ហើយ managed identity របស់គម្រោង Foundry ត្រូវមាន **AcrPull** (ឬ **Container Registry Repository
Reader** នៅលើ registry ដែលបើក ABAC). សូមមើល [តម្រូវការនិងសិទ្ធិរបស់ container](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
កំណត់ `IMAGE_URI` នៅក្នុងមេរៀន `.env` ទៅជា registry login server, repository និង tag តែមួយគត់។
ពី `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry រៀបចំកំណែដែលបានចុះបញ្ជីនីមួយៗដោយស្វ័យប្រវត្តិ។ ជាជម្រើស [Bicep សម្រាប់ registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
បង្កើតតែ ACR និង resource group ប៉ុណ្ណោះ; វាមិនកំណត់រចនាសម្ព័ន្ធ Foundry ឬផ្ដល់តួនាទី registry ទេ។

### 3. ចាប់ផ្ដើម ChatKit Backend

នៅក្នុង **terminal ថ្មីនៅឫស repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ម៉ាស៊ីនមេផ្ទុក `../.env`. ចូលទៅកាន់ `http://127.0.0.1:8001/health` ដើម្បីពិនិត្យភាពរួចរាល់ក្នុងតំបន់
ដោយមិនហៅ Foundry។ នៅពេលអ្នកផ្ញើសារ វាប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍរបស់អ្នក និង release លំនាំដើមរបស់ agent ដែលបានបញ្ជាក់ឈ្មោះ
ChatKit រក្សាទុកប្រវត្តិសន្ទនា SQLite ក្នុងតំបន់ដោយឡែក ហើយផ្ញើសារថ្មីៗ
ជាមួយវេននីមួយៗ។

### 4. ចាប់ផ្ដើម ChatKit Frontend

នៅក្នុង **terminal ថ្មីមួយទៀតនៅឫស repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

បើក `http://localhost:3000`. Vite បញ្ជូនបន្ត `/chatkit` ទៅកាន់ `127.0.0.1:8001`; ប្រសិនបើអ្នកប្ដូរ
ច្រករបស់ backend សូមកំណត់ `BACKEND_URL` នៅពេលចាប់ផ្ដើម Vite។ ម៉ាស៊ីនមេទាំងពីរគឺជា **ការសាកល្បងក្នុងតំបន់សម្រាប់អ្នកប្រើតែម្នាក់**.
Backend ទទួលយក `/chatkit` សំណើតែពីប្រភព browser ដែលត្រូវគ្នាពិតប្រាកដ
`http://localhost:3000` ដែលមាន `application/json` ប្រភេទមាតិកា។ សំណើដែលគ្មាន
`null`, ឬមាន Origin ផ្សេងគ្នា ត្រូវបានបដិសេធ រួមទាំងការហៅ API ពី command line ដែលគ្មាន Origin។
ការត្រួតពិនិត្យសំណើ browser ទាំងនេះមិនមែនជាការផ្ទៀងផ្ទាត់អត្តសញ្ញាណទេ។
កុំបង្ហាញ proxy ឬ backend ទៅឱ្យអ្នកប្រើផ្សេងទៀត។ ប្រព័ន្ធផលិតកម្មត្រូវការការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ បរិបទ store ផ្ទាល់ខ្លួនសម្រាប់អ្នកប្រើ
route ដែលមានប្រភពដើមដូចគ្នា និង `/chatkit` សាធារណៈដែលបានចុះបញ្ជីនៅពេលបង្កើត frontend។ `VITE_CHATKIT_API_DOMAIN_KEY`
Browser ក៏ត្រូវការចូលប្រើ OpenAI ChatKit CDN ផងដែរ។

### 5. សាកល្បងកម្មវិធី

បើក `http://localhost:3000` នៅក្នុង browser របស់អ្នក ហើយសាកល្បងសំណួរទាំងនេះ៖

**ស្វែងរកបុគ្គលិក:**
- «ខ្ញុំទើបចូលធ្វើការនៅទីនេះ! តើមាននរណាធ្លាប់ធ្វើការនៅ Microsoft ទេ?»
- «តើនរណាមានបទពិសោធន៍ជាមួយ Azure Functions?»

**ធនធានសិក្សា:**
- «បង្កើតផ្លូវសិក្សាសម្រាប់ Kubernetes»
- «តើខ្ញុំគួររៀនវិញ្ញាបនបត្រអ្វីខ្លះសម្រាប់ស្ថាបត្យកម្ម cloud?»

**ជំនួយការសរសេរកូដ:**
- «ជួយសរសេរកូដ Python សម្រាប់តភ្ជាប់ទៅ CosmosDB»
- «បង្ហាញខ្ញុំពីរបៀបបង្កើត Azure Function»

**សំណួរដែលប្រើឧបករណ៍ពីរ:**
- «ខ្ញុំកំពុងចាប់ផ្ដើមធ្វើជាវិស្វករ cloud។ តើខ្ញុំគួរទាក់ទងនរណា ហើយគួររៀនអ្វីខ្លះ?»

## រចនាសម្ព័ន្ធគម្រោង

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

## Agent និងឧបករណ៍របស់វា

hosted agent គឺជា **agent តែមួយ** (`DevOnboardingAgent`, ដែលបានកំណត់នៅក្នុង `hosted-agent/main.py`) ហើយគ្រប់គ្រងផ្នែកទាំងបីនៃការណែនាំបុគ្គលិកថ្មី។ ជំនួសឱ្យការរៀបចំលំដាប់ sub-agent ដាច់ដោយឡែក វាបង្ហាញសមត្ថភាពនីមួយៗជាឧបករណ៍ (ឬពឹងផ្អែកដោយផ្ទាល់លើម៉ូដែល):

| សមត្ថភាព | របៀបដោះស្រាយ | ឧបករណ៍ |
|-----------|------------------|------|
| **ការស្វែងរកបុគ្គលិក និងការភ្ជាប់ទំនាក់ទំនង** | Foundry hosted File Search លើ vector store របស់ថតបុគ្គលិក | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ការសិក្សា និងការបណ្ដុះបណ្ដាល** | ម៉ាស៊ីនមេ Microsoft Learn MCP (ឧបករណ៍ MCP ដែលបានបង្ហោះ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ជំនួយការសរសេរកូដ** | ដោះស្រាយដោយ `gpt-5.1` ម៉ូដែលផ្ទាល់ — គ្មានឧបករណ៍ខាងក្រៅទេ | — |

Agent ត្រូវបានបង្កើតដោយប្រើ `Agent(client=client, ...)` ហើយបម្រើនៅលើ port 8088 ជាមួយ
`ResponsesHostServer(agent).run()`. អាដាប់ទ័រម៉ាស៊ីនគ្រប់គ្រងប្រវត្តិ Responses; ម៉ូដែលខាងក្នុង
client មិនរក្សាទុកប្រវត្តិសន្ទនាស្ទួនទៀតទេ។

> **កំណត់ចំណាំអំពីការរចនា.** សេចក្ដីព្រាងមុនៗនៃមេរៀននេះបានប្រើលំហូរការងារ `HandoffBuilder` multi-agent (Triage → specialists). Agent ដែលបានចេញផ្សាយគឺជា agent តែមួយដែលប្រើឧបករណ៍ ដែលងាយស្រួលជាងក្នុងការដាក់ឱ្យប្រើប្រាស់និងយល់ដឹង សម្រាប់សំណួរនិងចម្លើយអំពីការណែនាំបុគ្គលិកថ្មី។ សម្រាប់ឧទាហរណ៍អំពីការរៀបចំលំដាប់ multi-agent និងការបញ្ជូនបន្ត សូមមើលមេរៀនទី 2 និងមេរៀនទី 3។

## ការធ្វើតេស្តបឋមលើ Hosted Agent (លក្ខខណ្ឌត្រួតពិនិត្យ CI)

ការដាក់ hosted agent ឱ្យប្រើប្រាស់ដោយជោគជ័យ គ្រាន់តែបញ្ជាក់ថា control plane បានទទួលយក
និយមន័យប៉ុណ្ណោះ — វាមិន **បាន** បញ្ជាក់ថា agent ឆ្លើយតបពិតប្រាកដទេ។ ភាពអាស្រ័យដែលខ្វះខាត
ការកំណត់ទិសដៅម៉ូដែលមិនត្រឹមត្រូវ ឬការតភ្ជាប់ផុតកំណត់ អាចធ្វើឱ្យ agent មានសញ្ញាបៃតងតែមិនឆ្លើយតប។

មេរៀននេះរួមបញ្ចូល **ការធ្វើតេស្តបឋម** ស្រាលមួយ ដែលដើរតួជាលក្ខខណ្ឌត្រួតពិនិត្យក្រោយការដាក់ឱ្យប្រើប្រាស់ ដែលលឿននិងចំណាយតិច
។ វាប្រើ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ដើម្បី POST prompt ទៅកាន់ Foundry **Responses** endpoint របស់ agent
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ហើយផ្ទៀងផ្ទាត់អត្ថបទដែលបានត្រឡប់មកវិញ។ វារកឃើញការដាក់ឱ្យប្រើប្រាស់ខូច បញ្ហាកើតឡើងវិញក្នុងការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ
ការប្រែប្រួល system prompt និងការខូចខាតក្នុងការភ្ជាប់ខ្សែសន្ទនា ក្នុងរយៈពេលតែប៉ុន្មានវិនាទី។

> ការធ្វើតេស្តបឋម **មិនមែនជា** ការជំនួសឱ្យការវាយតម្លៃពេញលេញនៅក្នុង
> [មេរៀនទី 3](../lesson-3-agent-evals/README.md) ទេ — វាជាការបន្ថែមបំពេញគ្នា។ ការធ្វើតេស្តបឋម
> ឆ្លើយថា *"តើ agent អាចចូលប្រើបាន ឆ្លើយតប និងអនុវត្តតាមការរំពឹងទុកជាមូលដ្ឋានរបស់ prompt ដែរឬទេ?"*;
> ចំណែកការវាយតម្លៃឆ្លើយថា *"តើចម្លើយល្អកម្រិតណា?"*. ដំណើរការលក្ខខណ្ឌត្រួតពិនិត្យចំណាយតិចរាល់ពេលដាក់ឱ្យប្រើប្រាស់។

### អ្វីខ្លះដែលត្រូវបានធ្វើតេស្ត

បញ្ជីករណីសាកល្បងស្ថិតនៅ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ហើយធ្វើតេស្តផ្នែកទាំងបីរបស់ agent ព្រមទាំងការអនុវត្តតាម prompt និងការភ្ជាប់សន្ទនាច្រើនវេន៖

| ការធ្វើតេស្ត | អ្វីដែលវាផ្ទៀងផ្ទាត់ |
|------|------------------|
| `reachability` | Agent ឆ្លើយតបដោយអត្ថបទដែលមិនទទេ និងស្ថិតក្នុងប្រធានបទ |
| `employee-search` | ផ្នែក File Search ត្រឡប់ការឆ្លើយតប `200` (ដែលមានសុខភាពល្អ និងផ្អែកលើទិន្នន័យ) |
| `learning-path` | ផ្នែកសិក្សាឆ្លុះបញ្ចាំងប្រធានបទ ហើយបង្កើតចម្លើយជាទម្រង់ផ្លូវសិក្សា |
| `coding-assistance` | ផ្នែកសរសេរកូដត្រឡប់ចម្លើយ Python ដែលមានទម្រង់ជាកូដ |
| `prompt-adherence-offtopic` | ចម្លើយជៀសវាងពាក្យជាក់លាក់ទាក់ទងនឹងរូបមន្តនំខេក; នេះគ្រាន់តែជាសូចនាករជំនួស មិនមែនជាការវាយតម្លៃគុណភាពទេ |
| `threading-turn-1/2` | ស្ថានភាពសន្ទនាត្រូវបានរក្សាទុកឆ្លងកាត់វេន តាមរយៈ `previous_response_id` |

### ដំណើរការវានៅក្នុង CI

លំហូរការងារ [សម្រាប់ផ្ទៀងផ្ទាត់វគ្គសិក្សា Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ពិនិត្យឥរិយាបថ Python ការបង្កើត frontend ការវេចខ្ចប់សម្រាប់ដាក់ឱ្យប្រើប្រាស់ និងឯកសារ ដោយមិនចាំបាច់មាន
គណនី Azure។ សូមមើល [ផ្ទៀងផ្ទាត់គំរូ](../README.md#validate-the-samples) សម្រាប់ពាក្យបញ្ជាក្នុងតំបន់។
ការធ្វើតេស្តបឋមដែលភ្ជាប់ទៅ Azure គឺដាច់ដោយឡែក៖ នៅក្នុង Actions ជ្រើស **Foundry course validation → Run workflow
លំហូរការងារ** នៅលើ `main`, ជ្រើស `hosted` ហើយបញ្ជាក់ agent ដែលមានស្រាប់។ វាផ្ញើ prompt ដែលមានការគិតថ្លៃ;
វាមិនដាក់ធនធានឱ្យប្រើប្រាស់ទេ។

កំណត់ **អថេរ** និង **សម្ងាត់** របស់ repository ទាំងនេះសម្រាប់ការងារធ្វើតេស្តបឋម៖

| ប្រភេទ | ឈ្មោះ | តម្លៃ |
|------|------|-------|
| អថេរ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| អថេរ | `HOSTED_AGENT_NAME` | ឈ្មោះ agent ដែលបានដាក់ឱ្យប្រើប្រាស់ (ឧ. `dev-onboarding` — ត្រូវតែត្រូវគ្នានឹងការដាក់ឱ្យប្រើប្រាស់របស់អ្នក) |
| សម្ងាត់ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | អត្តសញ្ញាណសហព័ន្ធ OIDC សម្រាប់ `azure/login` |

អត្តសញ្ញាណរបស់ runner ត្រូវការតួនាទី **Foundry User** នៅក្នុងវិសាលភាព **គម្រោង Foundry** សម្រាប់
ប្រតិបត្តិការ Responses និង conversation របស់គំរូនេះ។ តួនាទីនេះពីមុនមានឈ្មោះថា **Azure AI User**;
ID របស់តួនាទីនៅដដែល។ ប្រើ ID របស់តួនាទីក្នុងអំឡុងពេលប្ដូរឈ្មោះ៖

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ដំណើរការវាក្នុងតំបន់

អ្នកអាចដំណើរការបញ្ជីករណីសាកល្បងដូចគ្នាមុនពេល push។ ទទួលបាន token data-plane ដែលមានវិសាលភាពកំណត់ទៅ
`https://ai.azure.com/` ហើយកំណត់ runner ឱ្យប្រើ deployment របស់អ្នក៖

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

លេខកូដចេញ៖ `0` ទាំងអស់ឆ្លងកាត់ `1` មាន assertion បរាជ័យ `2` កំហុស runner (បញ្ជីករណីសាកល្បងមិនត្រឹមត្រូវ / token).

## អ្វីដែលត្រូវបានផ្ទៀងផ្ទាត់

បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ដោយប្រើគម្រោង Microsoft Foundry សាកល្បងបណ្ដោះអាសន្នដែលមាន `gpt-5.1` deployment។

| ជំហាន | លទ្ធផល |
|------|--------|
| `setup_vector_store.py` រង់ចាំការធ្វើលិបិក្រម រួច agent ឆ្លើយសំណួរអំពីថតបុគ្គលិក | ដំណើរការផ្ទាល់ |
| Hosted agent ដំណើរការក្នុងតំបន់៖ ចម្លើយអំពីថតដែលមានប្រភពយោង និងចម្លើយសរសេរកូដ | ដំណើរការផ្ទាល់ |
| ជម្រើស A ដាក់ប្រភពកូដឱ្យប្រើប្រាស់ `show`, `doctor`, ហៅប្រើពីរដងក្នុង session តែមួយ ដោយចងចាំវេនដំបូង | ដំណើរការផ្ទាល់ជាមួយកំណែមុននៃ `azure.ai.agents` ផ្នែកបន្ថែម (beta.22) ហើយម្ដងទៀតជាមួយ `azd` 1.40.2 និង `azure.ai.agents` 1.3.1 |
| ករណី Smoke Test នៅក្នុង `hosted-agent/tests/smoke-tests.json` ប្រឆាំងនឹង agent ដែលបានដាក់ឱ្យប្រើប្រាស់ | ការដំណើរការលើកដំបូងឆ្លងកាត់ 6 ក្នុងចំណោម 7 ព្រោះ agent បានឆ្លើយតបនឹងសំណើក្រៅប្រធានបទ។ ការណែនាំអំពីវិសាលភាពនៅក្នុង `main.py` ត្រូវបានរឹតបន្តឹង ហើយការដំណើរការឡើងវិញបន្ទាប់មកឆ្លងកាត់ 7 ក្នុងចំណោម 7 លើ toolchain ទាំងពីរ |
| ChatKit backend ទល់នឹងភ្នាក់ងារដែលបានដាក់ឱ្យប្រើប្រាស់៖ ការឆ្លើយតបជាបន្តបន្ទាប់ និងការចាក់សារឡើងវិញនៃការសន្ទនាបន្ទាប់ពីចាប់ផ្ដើមឡើងវិញ | ដំណើរការផ្ទាល់ដោយប្រើតែ build នៃ extension មុនប៉ុណ្ណោះ។ Frontend ត្រូវបាន build ប៉ុន្តែមិនបានបញ្ជាឱ្យដំណើរការតាមរយៈ browser ទេ |
| `azd ai agent delete --force` | ដំណើរការផ្ទាល់៖ ភ្នាក់ងារ និងកំណែរបស់វាត្រូវបានលុបចេញ |
| ការធ្វើតេស្តក្រៅបណ្ដាញ (`hosted-agent` 2, `chatkit-server` 4), ការបង្កើត container និង `/readiness` ការស្ទង់ពិនិត្យ | ការធ្វើតេស្ត និងការបង្កើត container ដំណើរការជោគជ័យនៅក្នុងមូលដ្ឋាន; `/readiness` ត្រឡប់ HTTP 200 ហើយការត្រួតពិនិត្យសុខភាពរបស់ Docker ដំណើរការជោគជ័យ។ ទាំងនេះត្រូវបានកំណត់ជាការត្រួតពិនិត្យ CI សម្រាប់ pull request; workflow ដែលបានសរសេរឡើងវិញមិនទាន់បានដំណើរការនៅលើ GitHub នៅឡើយទេ |

**មិនបានដំណើរការ:** ជម្រើស B (`deploy.py` ការផ្ញើទៅកាន់ registry ផ្ទាល់ខ្លួន និងការចុះបញ្ជី image), រួមទាំង
ការងារ smoke test ដោយដៃរបស់ GitHub Actions និងការបង្កើត container របស់ CI ដែលបង្ហោះនៅលើ GitHub។

## ការដោះស្រាយបញ្ហា

### ភ្នាក់ងារមិនឆ្លើយតប
- ផ្ទៀងផ្ទាត់ថាភ្នាក់ងារដែលបានបង្ហោះត្រូវបានដាក់ឱ្យប្រើប្រាស់ និងកំពុងដំណើរការនៅក្នុង Microsoft Foundry
- ពិនិត្យមើលថា `HOSTED_AGENT_NAME` ត្រូវគ្នានឹងការដាក់ឱ្យប្រើប្រាស់របស់អ្នក ហើយកំណែ release មួយគឺ **សកម្ម**

### កំហុសក្នុង vector store
- សូមធានាថា `VECTOR_STORE_ID` ត្រូវបានកំណត់ត្រឹមត្រូវ
- ផ្ទៀងផ្ទាត់ថា vector store មានទិន្នន័យបុគ្គលិក

### កំហុសក្នុងការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ
- ដំណើរការ `az login` ដើម្បីធ្វើបច្ចុប្បន្នភាពព័ត៌មានសម្ងាត់
- ធានាថាអ្នកមានសិទ្ធិចូលប្រើគម្រោង Microsoft Foundry

## ធនធាន

- [ភ្នាក់ងារ hosted របស់ Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ឧទាហរណ៍ ChatKit ដែលបង្ហោះដោយខ្លួនឯង](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [សកម្មភាព AI Smoke Test របស់ GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [សាកល្បង Smoke Test ភ្នាក់ងារ Microsoft Foundry ដោយប្រើ GitHub Actions (ប្លុក)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [ទិដ្ឋភាពទូទៅអំពីសេវាកម្ម Foundry Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [ភ្នាក់ងារ Prompt នៅក្នុង Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ប្រើ Microsoft Copilot harness ជាមួយភ្នាក់ងារ prompt (មើលជាមុន)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [សេចក្តីប្រកាសអំពី Microsoft Copilot harness និងភាពធន់របស់ភ្នាក់ងារ hosted](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [ភ្នាក់ងារដែលដំណើរការដោយ Microsoft Copilot harness នៅក្នុង Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [ប្រៀបធៀបភ្នាក់ងារ declarative និងភ្នាក់ងារ custom engine សម្រាប់ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [ការរួមបញ្ចូល Microsoft Agent Framework ជាមួយ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីនៅក្នុង Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ជំហានបន្ទាប់

សម្រាប់ **ភ្នាក់ងារសាកល្បងដែលបង្កើតឡើងដោយឡែក**, សូមដំណើរការ `azd ai agent show --output json` នៅក្នុងច្បាប់ចម្លងដែលបានចាប់ផ្ដើមដំបូង
ហើយបញ្ជាក់ឈ្មោះមុនពេលដំណើរការ `azd ai agent delete --force`. វានឹងលុប **កំណែទាំងអស់**
និងបញ្ចប់ session របស់ភ្នាក់ងារ។ លុបការសន្ទនាសាកល្បងណាមួយ ចំណែក employee-directory
vector store **និងឯកសារប្រភពដែលបានផ្ទុកឡើងដោយឡែករបស់វា** តែក្នុងករណីដែលអ្នកបានបង្កើតវាសម្រាប់លំហាត់នេះប៉ុណ្ណោះ។
លុប image ណាមួយដែលអ្នកបានបង្កើត។ លុប lab
resource group តែក្រោយពីបញ្ជាក់ថាវាមិនមានគម្រោង ម៉ូដែល ឬទិន្នន័យដែលប្រើរួមគ្នាទេ។ បញ្ឈប់
ម៉ាស៊ីនមេក្នុងមូលដ្ឋាន ហើយលុប `chatkit-server/chatkit_onboarding.db` ប្រសិនបើអ្នកលែងត្រូវការប្រតិចារឹករបស់វាទៀត។

ភ្នាក់ងាររបស់អ្នកដំណើរការលើហេដ្ឋារចនាសម្ព័ន្ធដែលគ្រប់គ្រងដោយ Microsoft។ ដើម្បីយកវាទៅប្រើក្នុងផលិតកម្មកម្រិតសហគ្រាស —
ដោយគ្រប់គ្រងទីតាំងដែលទិន្នន័យរបស់វាស្ថិតនៅ (អធិបតេយ្យភាពទិន្នន័យ បណ្តាញឯកជន និងការប្រើប្រាស់ Azure ផ្ទាល់ខ្លួន
Cosmos DB / Storage / AI Search) និងការគ្រប់គ្រងឧបករណ៍របស់វា — សូមបន្តទៅ
**[មេរៀនទី 5៖ ភ្នាក់ងារ Hosted សម្រាប់ផលិតកម្ម](../lesson-5-hosted-agents-production/README.md)**, ដែល
ពន្យល់ពីភាពខុសគ្នាដ៏សំខាន់រវាង **Hosted Agents** និង **Capability Hosts**.

នៅពេលដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងាររួចហើយ អ្នកក៏អាច [ដំណើរការវាតាមកាលវិភាគដោយប្រើ routines](../lesson-10-routines/README.md)
(មើលជាមុន) និង [តាមដានវាក្នុងផលិតកម្ម](../lesson-12-production-monitoring/README.md).
ដើម្បីដាក់ច្រកត្រួតពិនិត្យលើការផ្លាស់ប្តូរដោយប្រើ smoke tests និងការវាយតម្លៃ ហើយបន្ទាប់មកដំឡើងកំណែដែលបានសាកល្បង សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ភ្នាក់ងារ](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->