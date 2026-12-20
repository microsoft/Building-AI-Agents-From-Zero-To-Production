# သင်ခန်းစာ ၄ - Microsoft Foundry Hosted Agents နှင့် ChatKit ဖြင့် Agent ဖြန့်ချိခြင်း

ဤသင်ခန်းစာတွင် ကိရိယာများအသုံးပြုသည့် agent တစ်ခုကို Microsoft Foundry တွင် hosted agent အဖြစ် ဖြန့်ချိပြီး ၎င်းနှင့် အပြန်အလှန်ဆက်သွယ်ရန် ChatKit အခြေပြု frontend တစ်ခု ဖန်တီးနည်းကို ပြသထားသည်။

## စနစ်ဖွဲ့စည်းပုံ

hosted agent သည် **တစ်ခုတည်းသော `DevOnboardingAgent`** (အောက်ပါတွင် လုပ်ဆောင်နေသည့် `gpt-5.1`) ဖြစ်ပြီး developer အသစ်များအတွက် onboarding မေးခွန်းများကို hosted tool နှစ်ခု အသုံးပြု၍ ဖြေဆိုသည်။ ၎င်းတို့မှာ **File Search** tool ဖြင့် ဝန်ထမ်းလမ်းညွှန် vector store ကို ရှာဖွေခြင်းနှင့် **Microsoft Learn MCP** tool တို့ဖြစ်သည်။ ChatKit React frontend သည် FastAPI backend နှင့် ဆက်သွယ်ပြီး backend က Foundry ၏ **Responses API မှတစ်ဆင့် agent ကို ခေါ်ယူသည်**.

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

## ကြိုတင်လိုအပ်ချက်များ

1. **Microsoft Foundry project** hosted agent များနှင့် သင်အသုံးပြုမည့် tool များကို ပံ့ပိုးသည့် ဒေသတစ်ခုတွင် ရှိရမည်
   (သင်တန်းတွင် North Central US ကို ဥပမာအဖြစ် သုံးထားသည်။ စစ်ဆေးရန် [လက်ရှိရရှိနိုင်မှု](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** အထောက်အထားစစ်ဆေးပြီးဖြစ်ရမည် (`az login`)
3. **Azure Developer CLI** (`azd`) အကြံပြုထားသော ဖြန့်ချိမှုအတွက် Microsoft Foundry extension ပါဝင်ရမည်
4. **Python 3.13** hosted runtime အတွက် (ChatKit သည် Python 3.12 ကိုလည်း ပံ့ပိုးသည်)၊ ထို့ပြင် **Node.js 22.12+** Vite အတွက် လိုအပ်သည်
5. အောက်ပါတစ်ခုကို `gpt-5.1` ဖြန့်ချိထားခြင်းနှင့် ဝန်ထမ်းလမ်းညွှန် vector store တစ်ခု **project တစ်ခုတည်းတွင် ရှိရမည်**. လိုအပ်ပါက [သင်တန်း၏ vector-store setup script](../../../setup_vector_store.py) ကို အသုံးပြုပါ။
6. ဖြန့်ချိရန် **Foundry Project Manager** role နှင့် agent ၏ identity အတွက် သင့်လျော်သော model နှင့် tool အသုံးပြုခွင့်များ လိုအပ်သည်။ ကြည့်ပါ - [hosted agent ခွင့်ပြုချက်များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## အမြန်စတင်ရန်

> **hosted agent ကို ဘာကြောင့် အသုံးပြုရသလဲ?** prompt agent ဖြင့် Foundry သည် model၊ ညွှန်ကြားချက်များ
> နှင့် ပံ့ပိုးထားသော tool များ၏ configuration ကို လုပ်ဆောင်ပေးသည်။ hosted agent သည် သင့်ကိုယ်ပိုင် code နှင့် framework ကို လုပ်ဆောင်ပေးသည်။
> ဤသင်တန်းတွင် Microsoft Agent Framework orchestration၊ dependencies နှင့် အနာဂတ်
> handoff များကို ကိုယ်တိုင်ထိန်းချုပ်ထားပြီး hosting ကို Foundry က စီမံပေးသည်။
> အောက်ပါ ဖြန့်ချိမှုသည် tool အသုံးပြုသည့် onboarding agent တစ်ခုတည်းဖြင့် စတင်သည်။ သင်ခန်းစာ ၂–၃ မှ multi-agent
> workflow အပြည့်အစုံ မဟုတ်ပါ။
> ပြန်လည်ဖတ်ရှုပါ - [သင်ခန်းစာ ၁ ရှိ agent အမျိုးအစား ရွေးချယ်ခြင်း](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> သင့်ကိုယ်ပိုင် အခြေအနေအတွက် runtime မရွေးချယ်မီ ဖတ်ရှုပါ။

### ၁။ Environment variable များ သတ်မှတ်ခြင်း

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ၂။ Hosted agent ကို ဖြန့်ချိခြင်း

**ရွေးချယ်စရာ A - အောက်ပါဖြင့် source ကို ဖြန့်ချိခြင်း `azd` (အကြံပြုထားသည်။ Docker သို့မဟုတ် registry မလိုအပ်ပါ).** အောက်ပါတွင် စတင်ပါ -
`lesson-4-agentdeployment`။ manifest သည် ရှိပြီးသား project နှင့် model ကို အသုံးပြုသည်။ ဤနမူနာကို လုပ်ဆောင်ရန်အတွက်သာ
project အသစ် မတည်ဆောက်ပါနှင့်။ အောက်ပါဗားရှင်းနှင့် `azd` 1.40.2 နှင့် အောက်ပါ `azure.ai.agents` 1.3.1
extension ကို အသုံးပြုလျှင် non-interactive Python scaffold သည် မူရင်းအားဖြင့် code deployment ကို ရွေးချယ်သည်။ ဤနေရာတွင် template က
၎င်းကို ရွေးချယ်ထားပြီးဖြစ်သည် - `codeConfiguration` က Python 3.13 ကို သတ်မှတ်ပြီး `main.py`. `azd deploy` က remote build အတွက်
source ကို အပ်လုဒ်တင်သည်။ ၎င်းသည် ဘေးချင်းကပ်ရှိ Dockerfile ကို build **မ** လုပ်ပါ။ service ၏
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) သည် virtual environment၊ `.env` ဖိုင်များနှင့်
အခြား local artifact များကို အပ်လုဒ်မှ ချန်လှပ်ထားသည်။ ဖြန့်ချိခြင်းနှင့် ခေါ်ယူအသုံးပြုခြင်းများအတွက် ကုန်ကျစရိတ် ရှိနိုင်သည်။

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

အောက်ပါတို့အတွက် target directory အသစ်တစ်ခုကို အသုံးပြုပါ - `init`။ နောက်ပိုင်း `azd` command များကို ထို
ပြင်ဆင်ထားသော မိတ္တူတွင် လုပ်ဆောင်ပြီး agent ကိုလည်း ထိုနေရာတွင် ပြင်ဆင်ပါ။ အောက်ပါအတွက် project ၏ **resource ID** ကို အသုံးပြုပါ - `--project-id`။ HTTPS API endpoint ကို မသုံးပါနှင့်။
ဖြန့်ချိမှုသည် အောက်ပါ `azd` environment ကို ဖတ်ယူပြီး၊ **မဟုတ်ပါ** သင်ခန်းစာ၏ `.env`ကို ဖတ်ယူခြင်း။ Foundry က အောက်ပါတို့ကို ထည့်သွင်းပေးသည် - `FOUNDRY_PROJECT_ENDPOINT`;
manifest က model နှင့် vector-store တန်ဖိုးများကို ပေးသည်။ သင့်ဗားရှင်းကို
**active**, ဟု ပြသသည်အထိ စောင့်ပြီးနောက် သင်ခန်းစာရှိ `HOSTED_AGENT_NAME` ကို အောက်ပါရှိ `.env` မှ **ဖြန့်ချိထားသော agent အမည်**
အဖြစ် သတ်မှတ်ပါ - `show`။ အခြားသူ၏ agent အမည်ကို ပြန်သုံးပါက ၎င်းတို့၏ agent ဗားရှင်းတစ်ခု ဖန်တီးမိလိမ့်မည်။
endpoint၊ session ဖိုင်များနှင့် log များကို စစ်ဆေးရန် အောက်ပါတို့ကို ကြည့်ပါ - [ဖြန့်ချိထားသော hosted
agent ကို လုပ်ဆောင်စီမံခြင်း](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ထို့အပြင် ကြည့်ပါ - [Agent Framework ဖြင့် hosting လုပ်ခြင်း](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ရွေးချယ်စရာ B - သင့်ကိုယ်ပိုင် Linux container ကို မှတ်ပုံတင်ခြင်း.** ရှိပြီးသား registry တစ်ခုကို အသုံးပြုပါ။ သင့်တွင် push access လိုအပ်ပြီး
Foundry project ၏ managed identity တွင် **AcrPull** (သို့မဟုတ် **Container Registry Repository
Reader** ကို ABAC ဖွင့်ထားသော registry တွင် လိုအပ်သည်)။ ကြည့်ပါ - [container လိုအပ်ချက်များနှင့် ခွင့်ပြုချက်များ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
သင်ခန်းစာရှိ `IMAGE_URI` ကို သတ်မှတ်ပါ - `.env` registry login server၊ repository နှင့် ထူးခြားသော tag တစ်ခုအဖြစ် သတ်မှတ်ပါ။
အောက်ပါနေရာမှ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry သည် မှတ်ပုံတင်ထားသော ဗားရှင်းတစ်ခုစီကို အလိုအလျောက် ပြင်ဆင်ပေးသည်။ ရွေးချယ်အသုံးပြုနိုင်သော [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
သည် ACR နှင့် resource group ကိုသာ ဖန်တီးပေးသည်။ Foundry ကို configure လုပ်ခြင်း သို့မဟုတ် registry role များ သတ်မှတ်ပေးခြင်း မရှိပါ။

### ၃။ ChatKit Backend ကို စတင်ခြင်း

အောက်ပါနေရာရှိ **terminal အသစ်တစ်ခုတွင် repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

server သည် အောက်ပါတို့ကို load လုပ်သည် - `../.env`။ အောက်ပါတို့သို့ သွားပါ - `http://127.0.0.1:8001/health` Foundry ကို မခေါ်ဘဲ local အဆင်သင့်ဖြစ်မှုကို စစ်ဆေးရန်
။ မက်ဆေ့ချ်ပို့သည့်အခါ သင့် developer identity နှင့် အမည်သတ်မှတ်ထားသော agent ၏ default release ကို အသုံးပြုသည်။
ChatKit သည် ၎င်း၏ကိုယ်ပိုင် local SQLite စကားပြောမှတ်တမ်းကို သိမ်းထားပြီး နောက်ဆုံး မက်ဆေ့ချ်များကို
အပြန်အလှန်တစ်ကြိမ်စီတွင် ပို့သည်။

### ၄။ ChatKit Frontend ကို စတင်ခြင်း

အခြား **repository root ရှိ terminal အသစ်တစ်ခုတွင်**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

ဖွင့်ပါ - `http://localhost:3000`။ Vite သည် အောက်ပါတို့ကို proxy လုပ်၍ `/chatkit` အောက်ပါသို့ ပို့သည် - `127.0.0.1:8001`။ backend port ကို ပြောင်းလဲပါက
Vite စတင်သည့်အခါ အောက်ပါတို့ကို `BACKEND_URL` သတ်မှတ်ပါ။ server နှစ်ခုစလုံးသည် **အသုံးပြုသူတစ်ဦးတည်းအတွက် local demo များဖြစ်သည်**.
backend သည် `/chatkit` request များကို တိကျစွာ ကိုက်ညီသော browser origin မှသာ လက်ခံပြီး
`http://localhost:3000` အောက်ပါ `application/json` content type ပါရမည်။ Origin မပါသော၊
`null`ဖြစ်သော သို့မဟုတ် မတူညီသော Origin ပါသည့် request များကို ပယ်ချသည်။ origin မပါသော command-line API call များလည်း ပါဝင်သည်။
ဤ browser request စစ်ဆေးမှုများသည် authentication မဟုတ်ပါ။
proxy သို့မဟုတ် backend ကို အခြားအသုံးပြုသူများထံ ဖွင့်မပေးပါနှင့်။ Production အတွက် authentication၊ အသုံးပြုသူတစ်ဦးချင်းစီနှင့် သက်ဆိုင်သော
store context၊ same-origin `/chatkit` route နှင့် frontend build လုပ်ချိန်တွင် မှတ်ပုံတင်ထားသော public `VITE_CHATKIT_API_DOMAIN_KEY`
လိုအပ်သည်။ browser မှ OpenAI ChatKit CDN ကိုလည်း အသုံးပြုနိုင်ရမည်။

### ၅။ Application ကို စမ်းသပ်ခြင်း

အောက်ပါတို့ကို ဖွင့်ပါ - `http://localhost:3000` သင့် browser တွင်ဖွင့်ပြီး ဤမေးခွန်းများကို စမ်းကြည့်ပါ -

**ဝန်ထမ်းရှာဖွေခြင်း:**
- "ဒီမှာ အသစ်ရောက်တာပါ! Microsoft မှာ အလုပ်လုပ်ဖူးသူ ရှိပါသလား။"
- "Azure Functions နဲ့ အတွေ့အကြုံရှိသူ ဘယ်သူတွေရှိပါသလဲ။"

**လေ့လာရေး အရင်းအမြစ်များ:**
- "Kubernetes အတွက် လေ့လာရေးလမ်းကြောင်းတစ်ခု ဖန်တီးပေးပါ"
- "cloud architecture အတွက် ဘယ် certification တွေကို ရယူသင့်ပါသလဲ။"

**Coding အကူအညီ:**
- "CosmosDB နဲ့ ချိတ်ဆက်ဖို့ Python code ရေးရာမှာ ကူညီပေးပါ"
- "Azure Function ဖန်တီးနည်း ပြပေးပါ"

**tool နှစ်ခုစလုံးနှင့် သက်ဆိုင်သော မေးခွန်းများ:**
- "cloud engineer အဖြစ် စတင်တော့မှာပါ။ ဘယ်သူတွေနဲ့ ဆက်သွယ်သင့်ပြီး ဘာတွေ လေ့လာသင့်ပါသလဲ။"

## Project ဖွဲ့စည်းပုံ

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

## Agent နှင့် ၎င်း၏ Tool များ

hosted agent သည် **agent တစ်ခုတည်း** (`DevOnboardingAgent`ဖြစ်ပြီး အောက်ပါတွင် သတ်မှတ်ထားသည် - `hosted-agent/main.py`) ၎င်းသည် onboarding နယ်ပယ် သုံးခုကို ကိုင်တွယ်သည်။ သီးခြား sub-agent များကို orchestration လုပ်မည့်အစား လုပ်ဆောင်ချက်တစ်ခုစီကို tool အဖြစ် ဖော်ပြသည် (သို့မဟုတ် model ကို တိုက်ရိုက်အသုံးပြုသည်):

| လုပ်ဆောင်ချက် | ကိုင်တွယ်ပုံ | Tool |
|-----------|------------------|------|
| **ဝန်ထမ်းရှာဖွေခြင်းနှင့် ဆက်သွယ်ခြင်း** | ဝန်ထမ်းလမ်းညွှန် vector store ပေါ်ရှိ Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **လေ့လာခြင်းနှင့် လေ့ကျင့်ခြင်း** | Microsoft Learn MCP server (hosted MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Coding အကူအညီ** | အောက်ပါ `gpt-5.1` model က တိုက်ရိုက်ကိုင်တွယ်သည် — ပြင်ပ tool မပါ | — |

agent ကို အောက်ပါဖြင့် ဖန်တီးပြီး `Agent(client=client, ...)` port 8088 တွင် အောက်ပါဖြင့် ဝန်ဆောင်မှုပေးသည် -
`ResponsesHostServer(agent).run()`။ host adapter သည် Responses history ကို ကိုင်တွယ်သည်။ အတွင်းပိုင်း model
client က ထပ်နေသော စကားပြောမှတ်တမ်းကို ထပ်မံမသိမ်းဆည်းပါ။

> **ဒီဇိုင်းမှတ်ချက်.** ဤသင်ခန်းစာ၏ အစောပိုင်းမူကြမ်းများတွင် `HandoffBuilder` multi-agent workflow (Triage → specialists)ကို အသုံးပြုထားသည်။ ယခုပါဝင်သော agent သည် tool အသုံးပြုသည့် agent တစ်ခုတည်းဖြစ်ပြီး onboarding ပုံစံ အမေးအဖြေများအတွက် ဖြန့်ချိရန်နှင့် နားလည်ရန် ပိုမိုလွယ်ကူသည်။ multi-agent orchestration နှင့် handoff ဥပမာအတွက် သင်ခန်းစာ ၂ နှင့် သင်ခန်းစာ ၃ ကို ကြည့်ပါ။

## Hosted Agent ကို Smoke Test လုပ်ခြင်း (CI စစ်ဆေးမှုအဆင့်)

hosted agent တစ်ခုကို "အောင်မြင်စွာ" ဖြန့်ချိနိုင်ခြင်းက control plane သည်
သတ်မှတ်ချက်ကို လက်ခံခဲ့ကြောင်းသာ သက်သေပြပြီး agent က အမှန်တကယ် ဖြေဆိုကြောင်း **မ** သက်သေပြပါ။ dependency ပျောက်နေခြင်း၊
model routing မှားယွင်းခြင်း သို့မဟုတ် connection သက်တမ်းကုန်ခြင်းတို့ကြောင့် အောင်မြင်ဟုပြသသော်လည်း တုံ့ပြန်မှုမရှိသော agent ဖြစ်သွားနိုင်သည်။

ဤသင်ခန်းစာတွင် ဖြန့်ချိပြီးနောက် လျင်မြန်ပြီး ကုန်ကျစရိတ်နည်းသော **smoke test** စစ်ဆေးမှုအဆင့်အဖြစ် အသုံးပြုနိုင်သည့် ပေါ့ပါးသော စမ်းသပ်မှုတစ်ခု ပါဝင်သည်။
၎င်းသည် [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ကို အသုံးပြု၍ prompt များကို agent ၏ Foundry **Responses** endpoint သို့ POST လုပ်သည်။
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ထို့နောက် ပြန်လာသော စာသားကို စစ်ဆေးအတည်ပြုသည်။ ဖြန့်ချိမှု ပျက်ကွက်ခြင်း၊ auth ဆိုင်ရာ ပြန်လည်ချို့ယွင်းမှုများ၊
system prompt မျှော်မှန်းချက်မှ သွေဖည်ခြင်းနှင့် threading ပျက်ကွက်ခြင်းတို့ကို စက္ကန့်ပိုင်းအတွင်း သိရှိနိုင်သည်။

> Smoke test များသည် **အစားထိုးခြင်း မဟုတ်ပါ** အောက်ပါရှိ အကဲဖြတ်မှုအပြည့်အစုံကို -
> [သင်ခန်းစာ ၃](../lesson-3-agent-evals/README.md) — ၎င်းတို့သည် ဖြည့်စွက်ပေးခြင်းသာ ဖြစ်သည်။ Smoke test များက
> အောက်ပါမေးခွန်းကို ဖြေဆိုသည် - *"agent ကို ဆက်သွယ်နိုင်သလား၊ တုံ့ပြန်သလား၊ အခြေခံ prompt မျှော်မှန်းချက်များကို လိုက်နာသလား?"*;
> အကဲဖြတ်မှုများက အောက်ပါကို ဖြေဆိုသည် - *"တုံ့ပြန်ချက်က ဘယ်လောက်ကောင်းသလဲ?"*. ဖြန့်ချိမှုတိုင်းတွင် ကုန်ကျစရိတ်နည်းသော စစ်ဆေးမှုကို လုပ်ဆောင်ပါ။

### စမ်းသပ်စစ်ဆေးသည့်အရာများ

catalog သည် အောက်ပါတွင်ရှိပြီး [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
agent ၏ နယ်ပယ်သုံးခုအပြင် prompt လိုက်နာမှုနှင့် အလှည့်များစွာပါ စကားပြော threading ကိုပါ စမ်းသပ်သည် -

| စမ်းသပ်မှု | စစ်ဆေးအတည်ပြုသည့်အရာ |
|------|------------------|
| `reachability` | Agent သည် ဗလာမဟုတ်ဘဲ သက်ဆိုင်ရာနယ်ပယ်အတွင်းရှိ စာသားဖြင့် တုံ့ပြန်သည် |
| `employee-search` | File-search နယ်ပယ်က ပုံမှန်လုပ်ဆောင်နေသော `200` (ပြန်ကြားချက်သည် ဒေတာပေါ် မူတည်သည်) |
| `learning-path` | Learning နယ်ပယ်က ခေါင်းစဉ်ကို ပြန်ဖော်ပြပြီး လမ်းကြောင်းပုံစံ အဖြေထုတ်ပေးသည် |
| `coding-assistance` | Coding နယ်ပယ်က code ပုံစံရှိသော Python အဖြေထုတ်ပေးသည် |
| `prompt-adherence-offtopic` | ပြန်ကြားချက်တွင် သတ်မှတ်ထားသော ကိတ်မုန့်ချက်နည်းဆိုင်ရာ စကားလုံးများ မပါဝင်ပါ။ ဤစစ်ဆေးမှုသည် ကိုယ်စားပြုညွှန်းကိန်းသာဖြစ်ပြီး အရည်အသွေး အကဲဖြတ်မှု မဟုတ်ပါ |
| `threading-turn-1/2` | စကားပြောအခြေအနေကို အပြန်အလှန်အလှည့်များတစ်လျှောက် အောက်ပါမှတစ်ဆင့် ထိန်းသိမ်းထားသည် - `previous_response_id` |

### CI တွင် လုပ်ဆောင်ခြင်း

အောက်ပါ [Foundry သင်တန်း အတည်ပြုစစ်ဆေးမှု workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
သည် Azure account မလိုဘဲ Python လုပ်ဆောင်ပုံ၊ frontend build များ၊ ဖြန့်ချိမှု package နှင့် စာရွက်စာတမ်းများကို
စစ်ဆေးသည်။ ကြည့်ပါ - [နမူနာများကို အတည်ပြုစစ်ဆေးခြင်း](../README.md#validate-the-samples) local command များအတွက်။
Azure နှင့် ချိတ်ဆက်သည့် smoke test သည် သီးခြားဖြစ်သည်။ Actions တွင် အောက်ပါတို့ကို ရွေးပါ - **Foundry course validation → Run
workflow** အောက်ပါတွင် - `main`၊ ရွေးချယ်ပါ - `hosted` ပြီးနောက် ရှိပြီးသား agent ကို ညွှန်းပါ။ ၎င်းသည် ကုန်ကျစရိတ်ရှိသော prompt များကို ပို့သည်။
resource များကို ဖြန့်ချိခြင်း မရှိပါ။

smoke job အတွက် ဤ repository **variable များ** နှင့် **secret များ** ကို သတ်မှတ်ပါ -

| အမျိုးအစား | အမည် | တန်ဖိုး |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | ဖြန့်ချိထားသော agent အမည် (ဥပမာ `dev-onboarding` — သင့်ဖြန့်ချိမှုနှင့် ကိုက်ညီရမည်) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | အောက်ပါအတွက် OIDC federated identity - `azure/login` |

ဤနမူနာ၏ Responses နှင့် conversation လုပ်ဆောင်ချက်များအတွက် runner identity တွင် **Foundry User** role ကို **Foundry project scope** ၌ လိုအပ်သည်။
ဤ role ကို ယခင်က **Azure AI User**;
ဟု ခေါ်ခဲ့သည်။ role ID သည် မပြောင်းလဲပါ။ အမည်ပြောင်းလဲနေစဉ် role ID ကို အသုံးပြုပါ -

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Local တွင် လုပ်ဆောင်ခြင်း

မပို့မီ တူညီသော catalog ကို သင် လုပ်ဆောင်နိုင်သည်။ အောက်ပါ scope ပါသည့် data-plane token ကို ရယူပြီး
`https://ai.azure.com/` runner ကို သင့်ဖြန့်ချိမှုဆီ ညွှန်းပါ -

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit code များ - `0` အားလုံး အောင်မြင်သည်၊ `1` assertion တစ်ခု မအောင်မြင်ပါ၊ `2` runner အမှား (catalog မှားယွင်းနေခြင်း / token).

## အတည်ပြုစစ်ဆေးထားသည့်အရာများ

2026 ခုနှစ် ဒီဇင်ဘာလ ၁၀ ရက်တွင် ယာယီအသုံးပြုရန် Microsoft Foundry project နှင့် `gpt-5.1` ဖြန့်ချိမှုတစ်ခုကို အသုံးပြု၍ စစ်ဆေးခဲ့သည်။

| အဆင့် | ရလဒ် |
|------|--------|
| `setup_vector_store.py` indexing ပြီးသည်အထိ စောင့်ပြီးနောက် agent က ဝန်ထမ်းလမ်းညွှန် မေးခွန်းများကို ဖြေဆိုသည် | တိုက်ရိုက် လုပ်ဆောင်စမ်းသပ်ပြီး |
| Hosted agent ကို local တွင် လုပ်ဆောင်ခြင်း - လမ်းညွှန်ဒေတာကို အခြေခံသော အဖြေနှင့် coding အဖြေ | တိုက်ရိုက် လုပ်ဆောင်စမ်းသပ်ပြီး |
| ရွေးချယ်စရာ A source deployment၊ `show`, `doctor`၊ session တစ်ခုတည်းတွင် ပထမအလှည့်ကို မှတ်မိသော invocation နှစ်ကြိမ် | အောက်ပါ extension ၏ အစောပိုင်း build ဖြင့် `azure.ai.agents` တိုက်ရိုက် လုပ်ဆောင်စမ်းသပ်ပြီး (beta.22) ထို့နောက် အောက်ပါတို့ဖြင့် ထပ်မံစမ်းသပ်သည် - `azd` 1.40.2 နှင့် `azure.ai.agents` 1.3.1 |
| အောက်ပါရှိ smoke case များကို `hosted-agent/tests/smoke-tests.json` ဖြန့်ချိထားသော agent နှင့် စမ်းသပ်ခြင်း | ပထမအကြိမ်တွင် agent က သက်ဆိုင်ရာနယ်ပယ်ပြင်ပ တောင်းဆိုချက်ကို ဖြေဆိုခဲ့သဖြင့် ၇ ခုအနက် ၆ ခု အောင်မြင်ခဲ့သည်။ အောက်ပါရှိ နယ်ပယ်ကန့်သတ်ချက် ညွှန်ကြားချက်များကို `main.py` ပိုမိုတင်းကျပ်စွာ ပြင်ဆင်ပြီးနောက် ပြန်လည်စမ်းသပ်ရာ toolchain နှစ်ခုစလုံးတွင် ၇ ခုလုံး အောင်မြင်ခဲ့သည် |
| အသုံးပြုထားသော agent ကို ဆန့်ကျင်၍ ChatKit backend စမ်းသပ်ခြင်း — တိုက်ရိုက်ထုတ်လွှင့်ဖြေကြားမှု၊ ပြန်လည်စတင်ပြီးနောက် စကားဝိုင်းမှတ်တမ်းကို ပြန်ဖွင့်ခြင်း | အစောပိုင်း extension build ဖြင့်သာ တိုက်ရိုက်စမ်းသပ်ထားသည်။ Frontend ကို build လုပ်ထားသော်လည်း browser မှတစ်ဆင့် အသုံးမပြုထားပါ |
| `azd ai agent delete --force` | တိုက်ရိုက်စမ်းသပ်ချိန်တွင် agent နှင့် ၎င်း၏ဗားရှင်းများကို ဖယ်ရှားထားသည် |
| အော့ဖ်လိုင်းစမ်းသပ်မှုများ (`hosted-agent` 2, `chatkit-server` 4), container build နှင့် `/readiness` စစ်ဆေးမှု | စမ်းသပ်မှုများနှင့် container build ကို စက်တွင်းတွင် အောင်မြင်စွာ လုပ်ဆောင်နိုင်သည်။ `/readiness` HTTP 200 ကို ပြန်ပေးပြီး Docker health check လည်း အောင်မြင်သည်။ ၎င်းတို့ကို pull request CI စစ်ဆေးမှုများအဖြစ် သတ်မှတ်ထားသော်လည်း ပြန်လည်ရေးသားထားသော workflow ကို GitHub တွင် မလုပ်ဆောင်ရသေးပါ |

**မလုပ်ဆောင်ရသေးပါ:** ရွေးချယ်မှု B (`deploy.py` သင့်ကိုယ်ပိုင် registry သို့ push လုပ်ခြင်းနှင့် image ကို မှတ်ပုံတင်ခြင်း), ကို
ကိုယ်တိုင်လုပ်ဆောင်ရသော GitHub Actions smoke job နှင့် GitHub-hosted CI container build။

## ပြဿနာဖြေရှင်းခြင်း

### Agent က တုံ့ပြန်မှုမရှိပါ
- hosted agent ကို Microsoft Foundry တွင် အသုံးပြုရန် ဖြန့်ချိထားပြီး လုပ်ဆောင်နေကြောင်း စစ်ဆေးပါ
- သင့် deployment နှင့် `HOSTED_AGENT_NAME` ကိုက်ညီကြောင်း၊ release ဗားရှင်းတစ်ခု **အသက်ဝင်နေကြောင်း**

### Vector store အမှားများ
- ကို `VECTOR_STORE_ID` မှန်ကန်စွာ သတ်မှတ်ထားကြောင်း သေချာပါစေ
- vector store တွင် ဝန်ထမ်းဒေတာ ပါဝင်ကြောင်း စစ်ဆေးပါ

### အထောက်အထားစိစစ်မှု အမှားများ
- အထောက်အထားများကို ပြန်လည်ရယူရန် `az login` ကို လုပ်ဆောင်ပါ
- Microsoft Foundry ပရောဂျက်ကို အသုံးပြုခွင့်ရှိကြောင်း သေချာပါစေ

## အရင်းအမြစ်များ

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ကို ကိုယ်တိုင် host လုပ်ထားသော နမူနာများ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ဖြင့် Microsoft Foundry Agents ကို Smoke Test လုပ်ခြင်း (ဘလော့ဂ်)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service အကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ Prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agents နှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းကြည့်ရှုမှု)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted agent များ၏ ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ကို အသုံးပြုထားသော agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative agents နှင့် custom engine agents ကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service နှင့် Microsoft Agent Framework ပေါင်းစည်းအသုံးပြုမှု](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry တွင် အခန်းကဏ္ဍအခြေပြု ဝင်ရောက်ခွင့်ထိန်းချုပ်မှု](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## နောက်တစ်ဆင့်များ

သီးသန့်စမ်းသပ်ရန် agent တစ်ခု **အတွက်**, ကို လုပ်ဆောင်ပြီး `azd ai agent show --output json` စတင်ပြင်ဆင်ထားသော မိတ္တူတွင်
လုပ်ဆောင်မီ အမည်ကို အတည်ပြုပြီး `azd ai agent delete --force`ဤလုပ်ဆောင်ချက်သည် ဖျက်ပစ်မည်မှာ **ဗားရှင်းအားလုံး**
နှင့် agent ၏ session များကို အဆုံးသတ်ပေးသည်။ စမ်းသပ်စကားဝိုင်းများ၊ ဝန်ထမ်းလမ်းညွှန်
vector store **နှင့် သီးခြားစီတင်ထားသော ၎င်း၏ရင်းမြစ်ဖိုင်ကို** ဤလေ့ကျင့်ခန်းအတွက် သင်ဖန်တီးထားမှသာ ဖယ်ရှားပါ။
သင်ဖန်တီးထားသော image များကို ဖယ်ရှားပါ။ သီးသန့် lab
resource group ကို ၎င်းတွင် မျှဝေသုံးစွဲသော ပရောဂျက်များ၊ မော်ဒယ်များ သို့မဟုတ် ဒေတာများ မရှိကြောင်း အတည်ပြုပြီးမှသာ ဖျက်ပါ။
စက်တွင်းဆာဗာများကို ရပ်တန့်ပြီး `chatkit-server/chatkit_onboarding.db` ၎င်း၏ မှတ်တမ်းကို မလိုအပ်တော့ပါက ဖျက်ပါ။

သင့် agent သည် Microsoft က စီမံခန့်ခွဲသော အခြေခံအဆောက်အအုံပေါ်တွင် လုပ်ဆောင်နေသည်။ ၎င်းကို လုပ်ငန်းသုံး production သို့ ယူဆောင်ရန် —
၎င်း၏ဒေတာကို မည်သည့်နေရာတွင် သိမ်းဆည်းမည်ကို ထိန်းချုပ်ခြင်း (ဒေတာအချုပ်အခြာအာဏာ၊ သီးသန့်ကွန်ရက်ချိတ်ဆက်မှု၊ ကိုယ်ပိုင် Azure ကို အသုံးပြုခြင်း
Cosmos DB / Storage / AI Search) နှင့် ၎င်း၏ကိရိယာများကို စီမံအုပ်ချုပ်ခြင်းတို့အကြောင်း — ဆက်လက်လေ့လာရန်
**[သင်ခန်းစာ ၅ - Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, တွင်
အရေးကြီးသော ကွာခြားချက်ကို **Hosted Agents** နှင့် **Capability Hosts**.

agent ကို ဖြန့်ချိပြီးသည်နှင့် သင်သည် [routines ဖြင့် အချိန်ဇယားသတ်မှတ်ကာ လုပ်ဆောင်နိုင်သလို](../lesson-10-routines/README.md)
(အစမ်းကြည့်ရှုမှု) ကိုလည်း [production တွင် စောင့်ကြည့်နိုင်သည်](../lesson-12-production-monitoring/README.md).
smoke test များနှင့် evaluation များဖြင့် အပြောင်းအလဲများကို စစ်ဆေးကာ စမ်းသပ်ထားသော ဗားရှင်းကို ဖြန့်ချိရန်၊ ကြည့်ပါ
[သင်ခန်းစာ ၁၃ - CI/Agent များအတွက် CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->