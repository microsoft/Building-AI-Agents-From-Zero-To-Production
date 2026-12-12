# មេរៀនទី 4៖ ការដាក់ឱ្យដំណើរការភ្នាក់ងារដោយប្រើ Microsoft Foundry Hosted Agents + ChatKit

មេរៀននេះបង្ហាញពីរបៀបដាក់ឱ្យដំណើរការភ្នាក់ងារដែលប្រើឧបករណ៍នៅ Microsoft Foundry ជាភ្នាក់ងារដែលបង្ហោះ និងបង្កើតផ្នែកខាងមុខដោយផ្អែកលើ ChatKit ដើម្បីធ្វើអន្តរកម្មជាមួយវា។

## ស្ថាបត្យកម្ម

ភ្នាក់ងារដែលបង្ហោះគឺជា **តែមួយ `DevOnboardingAgent`** (ដែលដំណើរការលើ `gpt-5.1`) ដែលឆ្លើយសំណួរអំពីការចាប់ផ្តើមការងារសម្រាប់អ្នកអភិវឌ្ឍ ដោយប្រើឧបករណ៍ដែលបង្ហោះពីរ៖ ឧបករណ៍ **File Search** សម្រាប់ឃ្លាំងវ៉ិចទ័របញ្ជីឈ្មោះបុគ្គលិក និងឧបករណ៍ **Microsoft Learn MCP** ។ ផ្នែកខាងមុខ React របស់ ChatKit ទាក់ទងទៅផ្នែកខាងក្រោយ FastAPI ដែលហៅភ្នាក់ងារតាមរយៈ **Responses API**.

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

1. **គម្រោង Microsoft Foundry** នៅតំបន់ដែលគាំទ្រភ្នាក់ងារដែលបង្ហោះ និងឧបករណ៍ដែលអ្នកប្រើ
   (North Central US ជាឧទាហរណ៍ក្នុងវគ្គសិក្សា សូមពិនិត្យមើល [ភាពអាចប្រើបានបច្ចុប្បន្ន](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ដែលបានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ (`az login`)
3. **Azure Developer CLI** (`azd`) ជាមួយផ្នែកបន្ថែម Microsoft Foundry សម្រាប់ការដាក់ឱ្យដំណើរការដែលណែនាំ
4. **Python 3.13** សម្រាប់បរិស្ថានដំណើរការដែលបង្ហោះ (ChatKit ក៏គាំទ្រ Python 3.12 ផងដែរ)ហើយ **Node.js 22.12+** សម្រាប់ Vite
5. ការដាក់ឱ្យដំណើរការ `gpt-5.1` និងឃ្លាំងវ៉ិចទ័របញ្ជីឈ្មោះបុគ្គលិក **នៅក្នុងគម្រោងដូចគ្នា**. ប្រើ [ស្គ្រីបរៀបចំឃ្លាំងវ៉ិចទ័ររបស់វគ្គសិក្សា](../../../setup_vector_store.py) ប្រសិនបើចាំបាច់។
6. តួនាទី **Foundry Project Manager** ដើម្បីដាក់ឱ្យដំណើរការ និងការចូលប្រើម៉ូដែលនិងឧបករណ៍សមស្របសម្រាប់អត្តសញ្ញាណរបស់ភ្នាក់ងារ។ សូមមើល [សិទ្ធិរបស់ភ្នាក់ងារដែលបង្ហោះ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ចាប់ផ្តើមរហ័ស

> **ហេតុអ្វីត្រូវប្រើភ្នាក់ងារដែលបង្ហោះ?** ភ្នាក់ងារប្រអប់បញ្ចូលអនុញ្ញាតឱ្យ Foundry ដំណើរការការកំណត់រចនាសម្ព័ន្ធរបស់ម៉ូដែល ការណែនាំ
> និងឧបករណ៍ដែលគាំទ្រ។ ភ្នាក់ងារដែលបង្ហោះដំណើរការកូដ និងក្របខណ្ឌផ្ទាល់ខ្លួនរបស់អ្នក។
> វគ្គសិក្សានេះរក្សាការគ្រប់គ្រងលើការរៀបចំលំដាប់របស់ Microsoft Agent Framework ភាពអាស្រ័យ និងការបញ្ជូនបន្តនាពេលអនាគត
> ខណៈពេលដែល Foundry គ្រប់គ្រងការបង្ហោះ។
> ការដាក់ឱ្យដំណើរការខាងក្រោមចាប់ផ្តើមដោយភ្នាក់ងារចាប់ផ្តើមការងារតែមួយដែលប្រើឧបករណ៍ មិនមែនលំហូរការងារភ្នាក់ងារច្រើនពេញលេញ
> ពីមេរៀនទី 2–3 ទេ។
> សូមមើលឡើងវិញនូវ [ការជ្រើសរើសប្រភេទភ្នាក់ងារនៅមេរៀនទី 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> មុនពេលជ្រើសរើសបរិស្ថានដំណើរការសម្រាប់សេណារីយ៉ូផ្ទាល់ខ្លួនរបស់អ្នក។

### 1. រៀបចំអថេរបរិស្ថាន

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ដាក់ឱ្យដំណើរការភ្នាក់ងារដែលបង្ហោះ

**ជម្រើស A៖ ដាក់ឱ្យដំណើរការកូដប្រភពដោយប្រើ `azd` (បានណែនាំ មិនចាំបាច់ប្រើ Docker ឬ registry ទេ).** ចាប់ផ្តើមនៅក្នុង
`lesson-4-agentdeployment`. manifest ប្រើគម្រោង និងម៉ូដែលដែលមានស្រាប់។ កុំបង្កើត
គម្រោងថ្មីដើម្បីដំណើរការគំរូនេះ។ ជាមួយ `azd` 1.40.2 និងផ្នែកបន្ថែម `azure.ai.agents` 1.3.1
គំរូ Python ដែលមិនតម្រូវឱ្យមានអន្តរកម្ម កំណត់លំនាំដើមការដាក់ឱ្យដំណើរការកូដ។ នៅទីនេះ គំរូ
បានជ្រើសរើសជម្រើសនេះរួចជាស្រេច៖ `codeConfiguration` កំណត់ Python 3.13 និង `main.py`. `azd deploy` ផ្ទុកឡើង
កូដប្រភពសម្រាប់ការបង្កើតពីចម្ងាយ។ វា **មិន** បង្កើត Dockerfile ដែលនៅជាប់គ្នានោះទេ។ ឯកសារ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) របស់សេវាកម្ម មិនរាប់បញ្ចូលបរិស្ថាននិម្មិត `.env` ឯកសារ
និងវត្ថុមូលដ្ឋានផ្សេងទៀតពីការផ្ទុកឡើងទេ។ ការដាក់ឱ្យដំណើរការ និងការហៅប្រើប្រាស់អាចត្រូវគិតថ្លៃ។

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

ប្រើថតគោលដៅថ្មីសម្រាប់ `init`។ បន្ទាប់មកដំណើរការ `azd` ពាក្យបញ្ជា និងធ្វើការផ្លាស់ប្តូរភ្នាក់ងារនៅក្នុងច្បាប់ចម្លងដែលបាន
ចាប់ផ្តើមរួចនេះ។ ប្រើ **resource ID** របស់គម្រោងសម្រាប់ `--project-id`មិនមែន HTTPS API endpoint របស់វាទេ។
ការដាក់ឱ្យដំណើរការអាន `azd` បរិស្ថាន **មិនមែន** មេរៀនរបស់អ្នក `.env`ទេ។ Foundry បញ្ចូល `FOUNDRY_PROJECT_ENDPOINT`;
។ manifest ផ្ដល់តម្លៃម៉ូដែល និងឃ្លាំងវ៉ិចទ័រ។ រង់ចាំរហូតដល់កំណែរបស់អ្នករាយការណ៍ថា
**សកម្ម**, បន្ទាប់មកកំណត់ `HOSTED_AGENT_NAME` នៅក្នុងមេរៀន `.env` ទៅជា **ឈ្មោះភ្នាក់ងារដែលបានដាក់ឱ្យដំណើរការ**
ពី `show`។ ការប្រើឈ្មោះភ្នាក់ងាររបស់អ្នកផ្សេងនឹងបង្កើតកំណែថ្មីនៃភ្នាក់ងាររបស់ពួកគេ។
ដើម្បីពិនិត្យមើល endpoint ឯកសារសម័យ និងកំណត់ហេតុ សូមមើល [ប្រតិបត្តិការភ្នាក់ងារដែលបង្ហោះដែលបានដាក់ឱ្យដំណើរការ
ភ្នាក់ងារ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
សូមមើល [ការបង្ហោះជាមួយ Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ជម្រើស B៖ ចុះបញ្ជី container Linux ផ្ទាល់ខ្លួន.** ប្រើ registry ដែលមានស្រាប់។ អ្នកត្រូវការសិទ្ធិផ្ទុកឡើង
ហើយ managed identity របស់គម្រោង Foundry ត្រូវមាន **AcrPull** (ឬតួនាទី **Container Registry Repository
Reader** នៅលើ registry ដែលបើក ABAC)។ សូមមើល [តម្រូវការ និងសិទ្ធិរបស់ container](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
កំណត់ `IMAGE_URI` នៅក្នុងមេរៀន `.env` ទៅជា registry login server ឃ្លាំង និងស្លាកតែមួយគត់។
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

Foundry បង្កើតធនធានសម្រាប់កំណែដែលបានចុះបញ្ជីនីមួយៗដោយស្វ័យប្រវត្តិ។ ជម្រើស [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
បង្កើតតែ ACR និងក្រុមធនធានប៉ុណ្ណោះ។ វាមិនកំណត់រចនាសម្ព័ន្ធ Foundry ឬផ្ដល់តួនាទី registry ទេ។

### 3. ចាប់ផ្តើមផ្នែកខាងក្រោយ ChatKit

នៅក្នុង **terminal ថ្មីនៅថត root របស់ឃ្លាំងកូដ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ម៉ាស៊ីនមេផ្ទុក `../.env`។ ចូលទៅកាន់ `http://127.0.0.1:8001/health` ដើម្បីពិនិត្យថាម៉ាស៊ីនមេមូលដ្ឋានរួចរាល់
ដោយមិនហៅ Foundry។ នៅពេលអ្នកផ្ញើសារ វាប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍរបស់អ្នក និងការចេញផ្សាយលំនាំដើមរបស់ភ្នាក់ងារដែលបានកំណត់ឈ្មោះ
។ ChatKit រក្សាកំណត់ត្រាសន្ទនាមូលដ្ឋាន SQLite ផ្ទាល់ខ្លួន ហើយផ្ញើសារថ្មីៗ
ជាមួយរាល់វេន។

### 4. ចាប់ផ្តើមផ្នែកខាងមុខ ChatKit

នៅក្នុង **terminal ថ្មីមួយទៀតនៅថត root របស់ឃ្លាំងកូដ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

បើក `http://localhost:3000`។ Vite បញ្ជូនបន្ត `/chatkit` ទៅកាន់ `127.0.0.1:8001`។ ប្រសិនបើអ្នកប្តូរ
ច្រកផ្នែកខាងក្រោយ សូមកំណត់ `BACKEND_URL` នៅពេលចាប់ផ្តើម Vite។ ម៉ាស៊ីនមេទាំងពីរគឺជាការបង្ហាញសាកល្បងមូលដ្ឋានសម្រាប់ **អ្នកប្រើម្នាក់ប៉ុណ្ណោះ**.
កុំបើកឱ្យអ្នកប្រើផ្សេងទៀតចូលប្រើ proxy ឬផ្នែកខាងក្រោយ។ សម្រាប់ប្រើប្រាស់ជាក់ស្តែង ត្រូវមានការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ បរិបទឃ្លាំង
ជាក់លាក់សម្រាប់អ្នកប្រើ ផ្លូវ `/chatkit` same-origin និង `VITE_CHATKIT_API_DOMAIN_KEY`
សាធារណៈដែលបានចុះបញ្ជីនៅពេលបង្កើតផ្នែកខាងមុខ។ កម្មវិធីរុករកក៏ត្រូវការសិទ្ធិចូលប្រើ OpenAI ChatKit CDN ផងដែរ។

### 5. សាកល្បងកម្មវិធី

បើក `http://localhost:3000` ក្នុងកម្មវិធីរុករករបស់អ្នក ហើយសាកល្បងសំណួរទាំងនេះ៖

**ស្វែងរកបុគ្គលិក:**
- «ខ្ញុំទើបមកទីនេះ! តើមាននរណាធ្លាប់ធ្វើការនៅ Microsoft ទេ?»
- «តើអ្នកណាមានបទពិសោធន៍ជាមួយ Azure Functions?»

**ធនធានសិក្សា:**
- «បង្កើតផែនការសិក្សាសម្រាប់ Kubernetes»
- «តើខ្ញុំគួរប្រឡងវិញ្ញាបនបត្រអ្វីខ្លះសម្រាប់ស្ថាបត្យកម្ម cloud?»

**ជំនួយសរសេរកូដ:**
- «ជួយសរសេរកូដ Python សម្រាប់ភ្ជាប់ទៅ CosmosDB»
- «បង្ហាញខ្ញុំពីរបៀបបង្កើត Azure Function»

**សំណួរដែលពាក់ព័ន្ធនឹងឧបករណ៍ពីរ:**
- «ខ្ញុំចាប់ផ្តើមធ្វើការជាវិស្វករ cloud។ តើខ្ញុំគួរទាក់ទងអ្នកណា ហើយគួររៀនអ្វីខ្លះ?»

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

## ភ្នាក់ងារ និងឧបករណ៍របស់វា

ភ្នាក់ងារដែលបង្ហោះគឺជា **ភ្នាក់ងារតែមួយ** (`DevOnboardingAgent`ដែលកំណត់នៅក្នុង `hosted-agent/main.py`) ហើយគ្រប់គ្រងផ្នែកចាប់ផ្តើមការងារចំនួនបី។ ជំនួសឱ្យការរៀបចំលំដាប់ភ្នាក់ងាររងដាច់ដោយឡែក វាផ្ដល់សមត្ថភាពនីមួយៗជាឧបករណ៍ (ឬពឹងផ្អែកលើម៉ូដែលដោយផ្ទាល់):

| សមត្ថភាព | របៀបដោះស្រាយ | ឧបករណ៍ |
|-----------|------------------|------|
| **ការស្វែងរក និងទំនាក់ទំនងបុគ្គលិក** | File Search ដែលបង្ហោះនៅ Foundry លើឃ្លាំងវ៉ិចទ័របញ្ជីឈ្មោះបុគ្គលិក | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ការរៀន និងការបណ្តុះបណ្តាល** | ម៉ាស៊ីនមេ Microsoft Learn MCP (ឧបករណ៍ MCP ដែលបង្ហោះ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ជំនួយសរសេរកូដ** | ដោះស្រាយដោយ `gpt-5.1` ម៉ូដែលផ្ទាល់ — គ្មានឧបករណ៍ខាងក្រៅ | — |

ភ្នាក់ងារត្រូវបានបង្កើតដោយប្រើ `Agent(client=client, ...)` និងបម្រើនៅច្រក 8088 ជាមួយ
`ResponsesHostServer(agent).run()`។ អាដាប់ទ័រម៉ាស៊ីនមេគ្រប់គ្រងប្រវត្តិ Responses។ ម៉ាស៊ីនភ្ញៀវម៉ូដែលខាងក្នុង
មិនរក្សាទុកកំណត់ត្រាសន្ទនាស្ទួនម្ដងទៀតទេ។

> **កំណត់ចំណាំរចនា.** សេចក្តីព្រាងដំបូងៗនៃមេរៀននេះប្រើ `HandoffBuilder` លំហូរការងារភ្នាក់ងារច្រើន (Triage → អ្នកឯកទេស)។ ភ្នាក់ងារដែលបានចេញផ្សាយគឺជាភ្នាក់ងារតែមួយដែលប្រើឧបករណ៍ ដែលងាយស្រួលដាក់ឱ្យដំណើរការ និងយល់ដឹងជាងសម្រាប់សំណួរ-ចម្លើយបែបចាប់ផ្តើមការងារ។ ឧទាហរណ៍នៃការរៀបចំលំដាប់ និងការបញ្ជូនបន្តរវាងភ្នាក់ងារច្រើន សូមមើលមេរៀនទី 2 និងមេរៀនទី 3។

## ការសាកល្បងដំបូងលើភ្នាក់ងារដែលបង្ហោះ (ច្រកត្រួតពិនិត្យ CI)

ការដាក់ឱ្យដំណើរការភ្នាក់ងារដែលបង្ហោះដោយ «ជោគជ័យ» គ្រាន់តែបញ្ជាក់ថា control plane បានទទួលយក
និយមន័យប៉ុណ្ណោះ។ វា **មិន** បញ្ជាក់ថាភ្នាក់ងារឆ្លើយតបពិតប្រាកដទេ។ ភាពអាស្រ័យដែលបាត់
ការបញ្ជូនម៉ូដែលខុស ឬការតភ្ជាប់ផុតកំណត់អាចធ្វើឱ្យភ្នាក់ងារបង្ហាញសញ្ញាជោគជ័យ ប៉ុន្តែមិនឆ្លើយតប។

មេរៀននេះមាន **ការសាកល្បងដំបូង** ស្រាលមួយ ដែលដើរតួជាច្រកត្រួតពិនិត្យក្រោយការដាក់ឱ្យដំណើរការដែលរហ័ស និងចំណាយតិច។
វាប្រើ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ដើម្បី POST សំណួរប្រអប់បញ្ចូលទៅកាន់ endpoint **Responses** របស់ភ្នាក់ងារ
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ហើយផ្ទៀងផ្ទាត់អត្ថបទដែលបានត្រឡប់មកវិញ។ វារកឃើញការដាក់ឱ្យដំណើរការខូច បញ្ហាការផ្ទៀងផ្ទាត់អត្តសញ្ញាណឡើងវិញ
ការប្រែប្រួល system prompt និងបញ្ហាខ្សែស្រឡាយសន្ទនាក្នុងរយៈពេលប៉ុន្មានវិនាទី។

> ការសាកល្បងដំបូង **មិនមែន** ជំនួសការវាយតម្លៃពេញលេញនៅក្នុង
> [មេរៀនទី 3](../lesson-3-agent-evals/README.md) ទេ — វាជាការបំពេញបន្ថែម។ ការសាកល្បងដំបូង
> ឆ្លើយថា *"តើអាចចូលប្រើភ្នាក់ងារបានទេ វាឆ្លើយតប និងអនុវត្តតាមការរំពឹងទុកជាមូលដ្ឋាននៃប្រអប់បញ្ចូលឬទេ?"*;
> ចំណែកឯការវាយតម្លៃឆ្លើយថា *"តើចម្លើយមានគុណភាពល្អប៉ុណ្ណា?"*. ដំណើរការច្រកត្រួតពិនិត្យចំណាយតិចនេះរាល់ពេលដាក់ឱ្យដំណើរការ។

### អ្វីខ្លះដែលត្រូវបានសាកល្បង

បញ្ជីករណីសាកល្បងស្ថិតនៅក្នុង [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ហើយសាកល្បងដែនទាំងបីរបស់ភ្នាក់ងារ រួមទាំងការអនុវត្តតាមប្រអប់បញ្ចូល និងការភ្ជាប់ខ្សែស្រឡាយច្រើនវេន៖

| ការសាកល្បង | អ្វីដែលវាផ្ទៀងផ្ទាត់ |
|------|------------------|
| `reachability` | ភ្នាក់ងារឆ្លើយតបដោយអត្ថបទមិនទទេ និងស្ថិតក្នុងប្រធានបទ |
| `employee-search` | ដែន File Search ត្រឡប់ការឆ្លើយតបដែលដំណើរការល្អ `200` (ការឆ្លើយតបអាស្រ័យលើទិន្នន័យ) |
| `learning-path` | ដែនការរៀនរំលឹកប្រធានបទ និងបង្កើតចម្លើយបែបផែនការរៀន |
| `coding-assistance` | ដែនសរសេរកូដត្រឡប់ចម្លើយ Python ដែលមានទម្រង់ជាកូដ |
| `prompt-adherence-offtopic` | ចម្លើយជៀសវាងពាក្យជាក់លាក់ដែលទាក់ទងនឹងរូបមន្តនំខេក។ នេះជាសូចនាករជំនួស មិនមែនជាការវាយតម្លៃគុណភាពទេ |
| `threading-turn-1/2` | ស្ថានភាពសន្ទនាត្រូវបានរក្សាទុកឆ្លងកាត់វេន តាមរយៈ `previous_response_id` |

### ដំណើរការវានៅក្នុង CI

លំហូរការងារ [ផ្ទៀងផ្ទាត់វគ្គសិក្សា Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ពិនិត្យឥរិយាបថ Python ការបង្កើតផ្នែកខាងមុខ ការវេចខ្ចប់ការដាក់ឱ្យដំណើរការ និងឯកសារ ដោយមិនចាំបាច់មាន
គណនី Azure។ សូមមើល [ផ្ទៀងផ្ទាត់គំរូ](../README.md#validate-the-samples) សម្រាប់ពាក្យបញ្ជាមូលដ្ឋាន។
ការសាកល្បងដំបូងដែលភ្ជាប់ទៅ Azure ដាច់ដោយឡែក៖ នៅក្នុង Actions សូមជ្រើសរើស **Foundry course validation → ដំណើរការ
លំហូរការងារ** លើ `main`ជ្រើសរើស `hosted` ហើយចង្អុលទៅភ្នាក់ងារដែលមានស្រាប់។ វាផ្ញើសំណួរប្រអប់បញ្ចូលដែលគិតថ្លៃ
វាមិនដាក់ឱ្យដំណើរការធនធានទេ។

កំណត់រចនាសម្ព័ន្ធ **អថេរ** និង **អាថ៌កំបាំង** ក្នុងឃ្លាំងកូដទាំងនេះសម្រាប់ការងារសាកល្បងដំបូង៖

| ប្រភេទ | ឈ្មោះ | តម្លៃ |
|------|------|-------|
| អថេរ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| អថេរ | `HOSTED_AGENT_NAME` | ឈ្មោះភ្នាក់ងារដែលបានដាក់ឱ្យដំណើរការ (ឧ. `dev-onboarding` — ត្រូវតែត្រូវគ្នានឹងការដាក់ឱ្យដំណើរការរបស់អ្នក) |
| សម្ងាត់ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | អត្តសញ្ញាណសហព័ន្ធ OIDC សម្រាប់ `azure/login` |

អត្តសញ្ញាណរបស់ runner ត្រូវការតួនាទី **Foundry User** នៅកម្រិត **វិសាលភាពគម្រោង Foundry** សម្រាប់
ប្រតិបត្តិការ Responses និង conversation របស់គំរូនេះ។ តួនាទីនេះពីមុនមានឈ្មោះថា **Azure AI User**;
លេខសម្គាល់តួនាទីរបស់វាមិនបានផ្លាស់ប្តូរទេ។ ប្រើលេខសម្គាល់តួនាទីក្នុងអំឡុងពេលប្តូរឈ្មោះ៖

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ដំណើរការវានៅមូលដ្ឋាន

អ្នកអាចដំណើរការបញ្ជីករណីដូចគ្នានេះមុនពេលផ្ញើការផ្លាស់ប្តូរ។ ទទួលបាន token data-plane ដែលកំណត់វិសាលភាពទៅ
`https://ai.azure.com/` ហើយកំណត់ runner ឱ្យប្រើការដាក់ឱ្យដំណើរការរបស់អ្នក៖

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

លេខកូដចេញ៖ `0` ទាំងអស់ជោគជ័យ `1` ការអះអាងមួយបរាជ័យ `2` កំហុស runner (បញ្ជីករណីមិនត្រឹមត្រូវ / token).

## អ្វីដែលត្រូវបានផ្ទៀងផ្ទាត់

បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ទល់នឹងគម្រោង Microsoft Foundry សាកល្បងដែលមានការដាក់ឱ្យដំណើរការ `gpt-5.1` ។

| ជំហាន | លទ្ធផល |
|------|--------|
| `setup_vector_store.py` រង់ចាំការបង្កើតលិបិក្រម បន្ទាប់មកភ្នាក់ងារឆ្លើយសំណួរអំពីបញ្ជីឈ្មោះបុគ្គលិក | ដំណើរការផ្ទាល់ |
| ដំណើរការភ្នាក់ងារដែលបង្ហោះនៅមូលដ្ឋាន៖ ចម្លើយអំពីបញ្ជីឈ្មោះដែលមានមូលដ្ឋានគាំទ្រ និងចម្លើយសរសេរកូដ | ដំណើរការផ្ទាល់ |
| ការដាក់ឱ្យដំណើរការកូដប្រភពជម្រើស A `show`, `doctor`ការហៅពីរដងក្នុងសម័យតែមួយ ដោយរំលឹកវេនទីមួយ | ដំណើរការផ្ទាល់ជាមួយការបង្កើតមុននៃផ្នែកបន្ថែម `azure.ai.agents` ផ្នែកបន្ថែម (beta.22) ហើយម្ដងទៀតជាមួយ `azd` 1.40.2 និង `azure.ai.agents` 1.3.1 |
| ករណីសាកល្បងដំបូងនៅក្នុង `hosted-agent/tests/smoke-tests.json` លើភ្នាក់ងារដែលបានដាក់ឱ្យដំណើរការ | ការដំណើរការដំបូងជោគជ័យ 6 ក្នុងចំណោម 7 ព្រោះភ្នាក់ងារឆ្លើយតបនឹងសំណើក្រៅប្រធានបទ។ សេចក្តីណែនាំអំពីវិសាលភាពនៅក្នុង `main.py` ត្រូវបានរឹតបន្តឹង ហើយការដំណើរការឡើងវិញបន្ទាប់មកជោគជ័យ 7 ក្នុងចំណោម 7 លើខ្សែឧបករណ៍ទាំងពីរ |
| ផ្នែកខាងក្រោយ ChatKit ទល់នឹងភ្នាក់ងារដែលបានដាក់ឱ្យដំណើរការ៖ ចម្លើយស្ទ្រីម ការចាក់សារសន្ទនាឡើងវិញក្រោយការចាប់ផ្តើមឡើងវិញ | ដំណើរការផ្ទាល់ដោយប្រើតែការបង្កើតផ្នែកបន្ថែមមុនប៉ុណ្ណោះ។ ផ្នែកខាងមុខត្រូវបានបង្កើត ប៉ុន្តែមិនបានសាកល្បងតាមរយៈកម្មវិធីរុករកទេ |
| `azd ai agent delete --force` | ដំណើរការផ្ទាល់។ ភ្នាក់ងារ និងកំណែរបស់វាត្រូវបានលុបចេញแล้ว |
| ការធ្វើតេស្តក្រៅបណ្ដាញ (`hosted-agent` 2, `chatkit-server` 4)ការបង្កើត container និង `/readiness` ការសាកល្បង | ការធ្វើតេស្ត និងការបង្កើត container ដំណើរការបានក្នុងមូលដ្ឋាន; `/readiness` ត្រឡប់ HTTP 200 ហើយការត្រួតពិនិត្យសុខភាព Docker ក៏ជោគជ័យដែរ។ ចំណុចទាំងនេះត្រូវបានកំណត់ជាការត្រួតពិនិត្យ CI សម្រាប់ pull request; លំហូរការងារដែលបានសរសេរឡើងវិញមិនទាន់ដំណើរការនៅលើ GitHub នៅឡើយទេ |

**មិនបានដំណើរការ:** ជម្រើស B (`deploy.py` ការផ្ញើទៅកាន់ registry ផ្ទាល់ខ្លួនរបស់អ្នក និងការចុះបញ្ជីរូបភាព),
កិច្ចការសាកល្បង smoke ដោយដៃរបស់ GitHub Actions និងការបង្កើត container CI ដែលបង្ហោះលើ GitHub។

## ការដោះស្រាយបញ្ហា

### Agent មិនឆ្លើយតប
- ផ្ទៀងផ្ទាត់ថា agent ដែលបានបង្ហោះត្រូវបានដាក់ពង្រាយ និងកំពុងដំណើរការនៅក្នុង Microsoft Foundry
- ពិនិត្យថា `HOSTED_AGENT_NAME` ត្រូវគ្នានឹងការដាក់ពង្រាយរបស់អ្នក ហើយកំណែ release មួយគឺ **សកម្ម**

### កំហុសឃ្លាំងវ៉ិចទ័រ
- ធានាថា `VECTOR_STORE_ID` ត្រូវបានកំណត់ត្រឹមត្រូវ
- ផ្ទៀងផ្ទាត់ថាឃ្លាំងវ៉ិចទ័រមានទិន្នន័យបុគ្គលិក

### កំហុសការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ
- ដំណើរការ `az login` ដើម្បីធ្វើឱ្យព័ត៌មានសម្ងាត់ថ្មី
- ធានាថាអ្នកមានសិទ្ធិចូលប្រើគម្រោង Microsoft Foundry

## ធនធាន

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ឧទាហរណ៍ OpenAI ChatKit ដែលបង្ហោះដោយខ្លួនឯង](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [សាកល្បង Smoke លើ Microsoft Foundry Agents ដោយប្រើ GitHub Actions (ប្លុក)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [ទិដ្ឋភាពទូទៅនៃ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents នៅក្នុង Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ប្រើ Microsoft Copilot harness ជាមួយ prompt agents (កំណែសាកល្បង)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [សេចក្តីប្រកាស Microsoft Copilot harness និងភាពធន់របស់ hosted-agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents ដែលដំណើរការដោយ Microsoft Copilot harness នៅក្នុង Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [ប្រៀបធៀប declarative agents និង custom engine agents សម្រាប់ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [ការរួមបញ្ចូល Microsoft Agent Framework ជាមួយ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីនៅក្នុង Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ជំហានបន្ទាប់

សម្រាប់ **agent សាកល្បងផ្ទាល់**, ដំណើរការ `azd ai agent show --output json` នៅក្នុងច្បាប់ចម្លងដែលបានចាប់ផ្ដើមរួច
ហើយបញ្ជាក់ឈ្មោះមុនពេលដំណើរការ `azd ai agent delete --force`. វាលុប **គ្រប់កំណែ**
និងបញ្ចប់សម័យប្រើប្រាស់របស់ agent។ លុបការសន្ទនាសាកល្បងណាមួយ ឃ្លាំង
វ៉ិចទ័រ **និងឯកសារប្រភពដែលបានផ្ទុកឡើងដោយឡែករបស់វា** តែប៉ុណ្ណោះ ប្រសិនបើអ្នកបានបង្កើតវាសម្រាប់លំហាត់នេះ។
លុបរូបភាពណាមួយដែលអ្នកបានបង្កើត។ លុប resource group សម្រាប់មន្ទីរពិសោធន៍ដោយឡែក
តែក្រោយពីបញ្ជាក់ថាវាមិនមានគម្រោង ម៉ូដែល ឬទិន្នន័យដែលប្រើរួមគ្នាទេ។ បញ្ឈប់ម៉ាស៊ីនមេ
ក្នុងមូលដ្ឋាន ហើយលុប `chatkit-server/chatkit_onboarding.db` ប្រសិនបើអ្នកលែងត្រូវការប្រតិចារឹករបស់វា។

Agent របស់អ្នកដំណើរការលើហេដ្ឋារចនាសម្ព័ន្ធដែលគ្រប់គ្រងដោយ Microsoft។ ដើម្បីយកវាទៅប្រើក្នុងបរិស្ថានផលិតកម្មសហគ្រាស —
ការគ្រប់គ្រងទីតាំងផ្ទុកទិន្នន័យរបស់វា (អធិបតេយ្យភាពទិន្នន័យ បណ្ដាញឯកជន ការប្រើ Azure ផ្ទាល់ខ្លួន
Cosmos DB / Storage / AI Search) និងការគ្រប់គ្រងឧបករណ៍របស់វា — សូមបន្តទៅ
**[មេរៀនទី 5៖ Hosted Agents សម្រាប់ផលិតកម្ម](../lesson-5-hosted-agents-production/README.md)**, ដែល
ពន្យល់ពីភាពខុសគ្នាដ៏សំខាន់រវាង **Hosted Agents** និង **Capability Hosts**.

បន្ទាប់ពីដាក់ពង្រាយ agent រួច អ្នកក៏អាច [ដំណើរការវាតាមកាលវិភាគដោយប្រើ routines](../lesson-10-routines/README.md)
(កំណែសាកល្បង) និង [តាមដានវានៅក្នុងបរិស្ថានផលិតកម្ម](../lesson-12-production-monitoring/README.md).
ដើម្បីដាក់ការត្រួតពិនិត្យលើការផ្លាស់ប្ដូរដោយប្រើ smoke tests និងការវាយតម្លៃ រួចដាក់ឱ្យប្រើកំណែដែលបានសាកល្បង សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->