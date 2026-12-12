# သင်ခန်းစာ ၄- Microsoft Foundry Hosted Agents + ChatKit ဖြင့် Agent ဖြန့်ကျက်ခြင်း

ဤသင်ခန်းစာတွင် tool များအသုံးပြုသော agent တစ်ခုကို Microsoft Foundry သို့ hosted agent အဖြစ် မည်သို့ဖြန့်ကျက်ရမည်နှင့် ၎င်းနှင့် အပြန်အလှန်ဆက်သွယ်ရန် ChatKit အခြေပြု frontend တစ်ခု ဖန်တီးပုံကို သရုပ်ပြထားသည်။

## ဗိသုကာပုံစံ

hosted agent သည် **တစ်ခုတည်းသော `DevOnboardingAgent`** (တွင် လုပ်ဆောင်နေပြီး `gpt-5.1`) hosted tool နှစ်ခုကို အသုံးပြုကာ developer များ onboarding ဆိုင်ရာမေးခွန်းများကို ဖြေကြားသည်- **File Search** employee-directory vector store ပေါ်ရှိ tool နှင့် **Microsoft Learn MCP** tool ဖြစ်သည်။ ChatKit React frontend သည် FastAPI backend နှင့် ဆက်သွယ်ပြီး၊ backend က Foundry **Responses API**.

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

## လိုအပ်ချက်များ

1. **Microsoft Foundry project** hosted agent များနှင့် သင်အသုံးပြုမည့် tool များကို ပံ့ပိုးသော region တစ်ခုတွင် ရှိရမည်
   (သင်တန်းတွင် ဥပမာအဖြစ် North Central US ကို အသုံးပြုထားသည်။ စစ်ဆေးရန် [လက်ရှိရရှိနိုင်မှု](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** အကောင့်ဝင်ပြီးဖြစ်ရမည် (`az login`)
3. **Azure Developer CLI** (`azd`) အကြံပြုထားသော deployment အတွက် Microsoft Foundry extension ပါဝင်ရမည်
4. **Python 3.13** hosted runtime အတွက် (ChatKit သည် Python 3.12 ကိုလည်း ပံ့ပိုးသည်)နှင့် **Node.js 22.12+** Vite အတွက်
5. တစ်ခု `gpt-5.1` deployment နှင့် employee-directory vector store **project တစ်ခုတည်းတွင်**. လိုအပ်ပါက [သင်ခန်းစာ၏ vector-store setup script](../../../setup_vector_store.py) ကို အသုံးပြုပါ။
6. ဤ **Foundry Project Manager** deployment လုပ်ရန် role နှင့် agent ၏ identity အတွက် သင့်လျော်သော model နှင့် tool အသုံးပြုခွင့်များ လိုအပ်သည်။ ကြည့်ရန် [hosted agent ခွင့်ပြုချက်များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## အမြန်စတင်ရန်

> **Hosted agent ကို ဘာကြောင့်အသုံးပြုသလဲ?** prompt agent သည် model၊ ညွှန်ကြားချက်များ
> နှင့် ပံ့ပိုးထားသော tool များ၏ configuration ကို Foundry မှ လုပ်ဆောင်စေသည်။ hosted agent က သင့်ကိုယ်ပိုင် code နှင့် framework ကို လုပ်ဆောင်သည်။
> ဤသင်တန်းတွင် Microsoft Agent Framework orchestration၊ dependencies နှင့် နောင်တွင်
> လွှဲပြောင်းဆက်လုပ်ခြင်းများကို မိမိတို့က ထိန်းချုပ်ထားပြီး hosting ကို Foundry က စီမံသည်။
> အောက်ပါ deployment သည် သင်ခန်းစာ ၂–၃ မှ multi-agent
> workflow အပြည့်အစုံမဟုတ်ဘဲ tool အသုံးပြုသော onboarding agent တစ်ခုတည်းဖြင့် စတင်သည်။
> runtime ကို ကိုယ့်အခြေအနေအတွက် ရွေးချယ်မီ [သင်ခန်းစာ ၁ ရှိ agent အမျိုးအစားရွေးချယ်ခြင်း](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ကို ပြန်လည်လေ့လာပါ။

### ၁။ ပတ်ဝန်းကျင် Variables များ သတ်မှတ်ခြင်း

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ၂။ Hosted Agent ကို ဖြန့်ကျက်ခြင်း

**ရွေးချယ်စရာ A- source ကို ဖြန့်ကျက်ခြင်း `azd` (အကြံပြုထားသည်။ Docker သို့မဟုတ် registry မလိုအပ်ပါ).** စတင်ရန်
`lesson-4-agentdeployment`။ manifest သည် ရှိပြီးသား project နှင့် model ကို အသုံးပြုသည်။ ဤနမူနာကို လုပ်ဆောင်ရန်
project အသစ်တစ်ခု မဖန်တီးပါနှင့်။ `azd` 1.40.2 နှင့် `azure.ai.agents` 1.3.1
extension ကို အသုံးပြုသည့်အခါ non-interactive Python scaffold သည် ပုံမှန်အားဖြင့် code deployment ကို ရွေးချယ်သည်။ ဤနေရာတွင် template က
၎င်းကို ကြိုတင်ရွေးချယ်ထားပြီးဖြစ်သည်- `codeConfiguration` Python 3.13 ကို သတ်မှတ်ကာ `main.py`. `azd deploy` remote build အတွက်
source ကို upload လုပ်သည်။ ၎င်းသည် **မ** ဘေးရှိ Dockerfile ကို build လုပ်ပါ။ ဝန်ဆောင်မှု၏
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) သည် virtual environment၊ `.env` ဖိုင်များနှင့်
အခြား local artifacts များကို upload မှ ဖယ်ထုတ်သည်။ Deployment နှင့် invocation များအတွက် အခကြေးငွေ ကောက်ခံနိုင်သည်။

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

အတွက် အသစ်ဖြစ်သော target directory ကို `init`အသုံးပြုပါ။ နောက်ပိုင်း `azd` command များကို လုပ်ဆောင်ပြီး agent အပြောင်းအလဲများကို ထို
initialize လုပ်ထားသော မိတ္တူတွင် ပြုလုပ်ပါ။ project ၏ **resource ID** ကို `--project-id`အတွက် အသုံးပြုပါ၊ ၎င်း၏ HTTPS API endpoint ကို မသုံးပါနှင့်။
Deployment သည် `azd` environment ကို ဖတ်ယူသည်၊ **မ** သင်ခန်းစာ၏ `.env`ဖြစ်ပါ။ Foundry က ထည့်သွင်းပေးပြီး `FOUNDRY_PROJECT_ENDPOINT`;
manifest က model နှင့် vector-store တန်ဖိုးများကို သတ်မှတ်ပေးသည်။ သင့် version က
**active**, ဟု ပြသသည်အထိ စောင့်ပြီးနောက် `HOSTED_AGENT_NAME` သင်ခန်းစာတွင် `.env` အဖြစ် **ဖြန့်ကျက်ထားသော agent အမည်**
ကို `show`မှ သတ်မှတ်ပါ။ အခြားသူ၏ agent အမည်ကို ပြန်သုံးပါက သူတို့၏ agent version တစ်ခုကို ဖန်တီးမိလိမ့်မည်။
endpoint၊ session ဖိုင်များနှင့် log များကို စစ်ဆေးရန် ကြည့်ပါ [ဖြန့်ကျက်ထားသော hosted
agent ကို စီမံခန့်ခွဲခြင်း](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ကြည့်ရန် [Agent Framework ဖြင့် hosting လုပ်ခြင်း](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ရွေးချယ်စရာ B- ကိုယ်ပိုင် Linux container ကို မှတ်ပုံတင်ခြင်း.** ရှိပြီးသား registry ကို အသုံးပြုပါ။ push လုပ်ခွင့်လိုအပ်ပြီး
Foundry project ၏ managed identity တွင် **AcrPull** (သို့မဟုတ် **Container Registry Repository
Reader** ABAC ဖွင့်ထားသော registry တွင် role ရှိရမည်)။ ကြည့်ရန် [container လိုအပ်ချက်များနှင့် ခွင့်ပြုချက်များ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
သင်ခန်းစာတွင် `IMAGE_URI` ကို registry login server၊ repository နှင့် ထူးခြားသော tag အဖြစ် သတ်မှတ်ပါ။ `.env` မှ
Foundry သည် မှတ်ပုံတင်ထားသော version တစ်ခုစီကို အလိုအလျောက် ဖန်တီးပေးသည်။ ရွေးချယ်နိုင်သော `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

registry Bicep သည် [ACR နှင့် resource group ကိုသာ ဖန်တီးပေးသည်။ ၎င်းသည် Foundry ကို configure လုပ်ခြင်း သို့မဟုတ် registry role များ သတ်မှတ်ပေးခြင်း မပြုပါ။](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
၃။ ChatKit Backend ကို စတင်ခြင်း

### repository root ရှိ

terminal အသစ်တစ်ခုတွင် **ဆာဗာသည်**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ကို load လုပ်သည်။ စစ်ဆေးရန် `../.env`Foundry ကို မခေါ်ဘဲ local readiness ကို `http://127.0.0.1:8001/health` သွားရောက်စစ်ဆေးပါ။ မက်ဆေ့ချ်ပို့သည့်အခါ သင့် developer identity နှင့် သတ်မှတ်ထားသော agent ၏ default release ကို အသုံးပြုသည်။
ChatKit သည် ကိုယ်ပိုင် local SQLite မှတ်တမ်းကို ထိန်းသိမ်းပြီး turn တစ်ကြိမ်စီတွင် မကြာသေးမီက မက်ဆေ့ချ်များကို
အတူ ပို့ပေးသည်။
၄။ ChatKit Frontend ကို စတင်ခြင်း

### repository root ရှိ အခြား

terminal အသစ်တစ်ခုတွင် **ဖွင့်ပါ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

။ Vite သည် `http://localhost:3000`ကို proxy လုပ်ပြီး `/chatkit` သို့ ညွှန်ပေးသည်။ `127.0.0.1:8001`backend port ကို ပြောင်းပါက Vite ကို စတင်ချိန်တွင်
ကို သတ်မှတ်ပါ။ ဆာဗာနှစ်ခုစလုံးသည် `BACKEND_URL` အသုံးပြုသူတစ်ဦးအတွက်သာဖြစ်သော local demo များဖြစ်သည် **proxy သို့မဟုတ် backend ကို အခြားအသုံးပြုသူများထံ မဖွင့်ပေးပါနှင့်။ Production အတွက် authentication၊ အသုံးပြုသူတစ်ဦးချင်းစီအတွက်**.
store context၊ same-origin
route နှင့် frontend build ပြုလုပ်ချိန်တွင် မှတ်ပုံတင်ထားသော အများမြင် `/chatkit` တစ်ခု လိုအပ်သည်။ Browser သည် OpenAI ChatKit CDN ကိုလည်း အသုံးပြုနိုင်ရမည်။ `VITE_CHATKIT_API_DOMAIN_KEY`
၅။ Application ကို စမ်းသပ်ခြင်း

### သင့် browser တွင်

ကို ဖွင့်ပြီး အောက်ပါမေးခွန်းများကို စမ်းကြည့်ပါ- `http://localhost:3000` ဝန်ထမ်းရှာဖွေခြင်း

**"ဒီမှာ အလုပ်စလုပ်တာ မကြာသေးပါဘူး:**
- Microsoft မှာ အလုပ်လုပ်ဖူးသူ ရှိပါသလား?"! "Azure Functions အတွေ့အကြုံရှိသူ ဘယ်သူရှိသလဲ?"
- သင်ယူရေး အရင်းအမြစ်များ

**"Kubernetes အတွက် သင်ယူရေးလမ်းကြောင်းတစ်ခု ဖန်တီးပေးပါ":**
- "Cloud architecture အတွက် ဘယ်လို certificate တွေ ရယူသင့်သလဲ?"
- ကုဒ်ရေးရာ အကူအညီ

**"CosmosDB ကို ချိတ်ဆက်ရန် Python code ရေးပေးပါ":**
- "Azure Function ဖန်တီးပုံကို ပြပေးပါ"
- Tool နှစ်ခုစလုံး လိုအပ်သော မေးခွန်းများ

**"Cloud engineer အဖြစ် စတင်တော့မှာပါ။ ဘယ်သူနဲ့ ဆက်သွယ်သင့်ပြီး ဘာတွေ လေ့လာသင့်သလဲ?":**
- Project ဖွဲ့စည်းပုံ

## Agent နှင့် ၎င်း၏ Tool များ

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

## hosted agent သည်

agent တစ်ခုတည်းဖြစ်ပြီး **ကို သတ်မှတ်ထားကာ** (`DevOnboardingAgent`တွင် ရေးဖွဲ့ထားပြီး onboarding နယ်ပယ်သုံးခုကို ကိုင်တွယ်သည်။ သီးခြား sub-agent များကို orchestration လုပ်မည့်အစား ၎င်းသည် စွမ်းရည်တစ်ခုစီကို tool အဖြစ် ဖော်ထုတ်ပေးသည် `hosted-agent/main.py`) သို့မဟုတ် model ကို တိုက်ရိုက်အသုံးပြုသည် (စွမ်းရည်):

| ကိုင်တွယ်ပုံ | Tool | ဝန်ထမ်းရှာဖွေခြင်းနှင့် ဆက်သွယ်မှုများ |
|-----------|------------------|------|
| **ဝန်ထမ်းလမ်းညွှန် vector store ပေါ်ရှိ Foundry hosted File Search** | သင်ယူရေးနှင့် လေ့ကျင့်ရေး | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Microsoft Learn MCP server** | hosted MCP tool (ကုဒ်ရေးရာ အကူအညီ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ကိုင်တွယ်ပုံ-** | model က တိုက်ရိုက်လုပ်ဆောင်သည်၊ ပြင်ပ tool မလိုပါ `gpt-5.1` Agent ကို | — |

ဖြင့် ဖန်တီးပြီး port 8088 တွင် `Agent(client=client, ...)` ဖြင့် ဝန်ဆောင်မှုပေးသည်။ Host adapter က Responses history ကို ကိုင်တွယ်သည်။ အတွင်းပိုင်း model
`ResponsesHostServer(agent).run()`client သည် ထပ်နေသော transcript ကို သိမ်းဆည်းခြင်း မပြုပါ။
ဒီဇိုင်းမှတ်ချက်

> **ဤသင်ခန်းစာ၏ အစောပိုင်းမူကြမ်းများတွင်.** multi-agent workflow `HandoffBuilder` (Triage → specialists) ကို အသုံးပြုခဲ့သည် (။ ပေးပို့ထားသော agent သည် tool အသုံးပြုသည့် agent တစ်ခုတည်းဖြစ်ပြီး onboarding ပုံစံ Q&A အတွက် ဖြန့်ကျက်ရလွယ်ကူကာ နားလည်ရန်လည်း ပိုရိုးရှင်းသည်။ Multi-agent orchestration နှင့် handoff များ ဥပမာအတွက် သင်ခန်းစာ ၂ နှင့် သင်ခန်းစာ ၃ ကို ကြည့်ပါ။)Hosted Agent ကို Smoke Test လုပ်ခြင်း

## CI Gate (hosted agent တစ်ခုကို “အောင်မြင်စွာ” ဖြန့်ကျက်နိုင်ခြင်းသည် control plane က)

definition ကို လက်ခံလိုက်ကြောင်းသာ သက်သေပြပြီး
agent က အမှန်တကယ် ဖြေကြားကြောင်းကို **မ** သက်သေပြနိုင်ပါ။ dependency ပျောက်နေခြင်း၊
model routing မမှန်ခြင်း သို့မဟုတ် connection သက်တမ်းကုန်ခြင်းတို့ကြောင့် အောင်မြင်ဟု ပြသသော်လည်း တိတ်ဆိတ်နေသော agent ဖြစ်သွားနိုင်သည်။

ဤသင်ခန်းစာတွင် ပေါ့ပါးသော **smoke test** တစ်ခု ပါဝင်ပြီး ၎င်းသည် deployment ပြီးနောက် လျင်မြန်ပြီး ကုန်ကျစရိတ်နည်းသော
စစ်ဆေးရေး gate အဖြစ် လုပ်ဆောင်သည်။ ၎င်းသည် [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ကို အသုံးပြု၍ Foundry **Responses** endpoint рှိ agent သို့ prompt များကို POST လုပ်
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ကာ ပြန်လာသောစာသားကို စစ်ဆေးသည်။ ပျက်နေသော deployment၊ authentication ပြဿနာများ ပြန်ဖြစ်ခြင်း၊
system prompt ပြောင်းလဲလွဲချော်ခြင်းနှင့် threading ပျက်ခြင်းတို့ကို စက္ကန့်ပိုင်းအတွင်း ဖမ်းမိနိုင်သည်။

> Smoke test များသည် **မ** သင်ခန်းစာ ၃ ရှိ ပြည့်စုံသော evaluation များကို အစားထိုးခြင်း
> [မဟုတ်ပါ](../lesson-3-agent-evals/README.md) — ၎င်းတို့ကို ဖြည့်စွက်ပေးခြင်းသာဖြစ်သည်။ Smoke test များက
> agent ကို ရောက်ရှိနိုင်သလား၊ တုံ့ပြန်နေသလား၊ အခြေခံ prompt မျှော်မှန်းချက်များကို လိုက်နာသလားဟု *"ဖြေကြားပေးပြီး?"*;
> evaluation များက *"တုံ့ပြန်မှု ဘယ်လောက်ကောင်းသလဲဟု ဖြေကြားပေးသည်။?"*. ဖြန့်ကျက်မှုတိုင်းတွင် ကုန်ကျစရိတ်နည်းသော gate ကို လုပ်ဆောင်ပါ။

### စမ်းသပ်သည့်အရာများ

စမ်းသပ်မှုစာရင်းသည် [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
တွင် ရှိပြီး agent ၏ နယ်ပယ်သုံးခုအပြင် prompt လိုက်နာမှုနှင့် multi-turn threading ကို စမ်းသပ်သည်-

| စမ်းသပ်မှု | စစ်ဆေးသည့်အရာ |
|------|------------------|
| `reachability` | Agent က အကြောင်းအရာနှင့် သက်ဆိုင်သော စာသားကို အလွတ်မဟုတ်ဘဲ ပြန်ဖြေသည် |
| `employee-search` | File-search နယ်ပယ်က ကောင်းမွန်သော `200` (တုံ့ပြန်မှုကို ပြန်ပေးပြီး ၎င်းသည် ဒေတာပေါ် မူတည်သည်) |
| `learning-path` | သင်ယူရေးနယ်ပယ်က ခေါင်းစဉ်ကို ထင်ဟပ်ပြပြီး လမ်းကြောင်းပုံစံအဖြေကို ထုတ်ပေးသည် |
| `coding-assistance` | Coding နယ်ပယ်က code ပုံစံရှိသော Python အဖြေကို ပြန်ပေးသည် |
| `prompt-adherence-offtopic` | တုံ့ပြန်မှုတွင် ကိတ်မုန့်ချက်နည်းဆိုင်ရာ သီးခြားစကားလုံးများ မပါဝင်ပါ။ ၎င်းသည် အရည်အသွေးစစ်ဆေးမှုမဟုတ်ဘဲ အစားထိုးညွှန်ကိန်းသာဖြစ်သည် |
| `threading-turn-1/2` | Conversation state ကို turn များအကြား ထိန်းသိမ်းထားသည်၊ အသုံးပြုမှုမှာ `previous_response_id` |

### CI တွင် လုပ်ဆောင်ခြင်း

ဤ [Foundry သင်တန်း validation workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
သည် Azure account မလိုဘဲ Python အပြုအမူ၊ frontend build များ၊ deployment packaging နှင့် documentation ကို စစ်ဆေးသည်။ ကြည့်ရန်
နမူနာများကို စစ်ဆေးခြင်း [ကို local command များအတွက်။](../README.md#validate-the-samples) Azure နှင့်ချိတ်ဆက်သော smoke test သည် သီးခြားဖြစ်သည်။ Actions တွင်
Foundry course validation → Run **workflow ကို ရွေးပြီး
ပေါ်တွင်** ကို ရွေးကာ `main`ရှိပြီးသား agent တစ်ခုကို သတ်မှတ်ပေးပါ။ ၎င်းသည် အခကြေးငွေရှိသော prompt များကို ပို့သည်။ `hosted` resource များကို deployment မလုပ်ပါ။
ဤ repository

variables **နှင့်** secrets **များကို smoke job အတွက် configure လုပ်ပါ-** အမျိုးအစား

| အမည် | တန်ဖိုး | Variable |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ဖြန့်ကျက်ထားသော agent အမည် | `HOSTED_AGENT_NAME` | ဥပမာ (— deployment အမည်နှင့် တူညီရမည် `dev-onboarding` Secret) |
| OIDC federated identity အတွက် | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Runner identity တွင် `azure/login` |

Foundry User **role ကို** Foundry project scope **တွင် ရှိရမည်။ ၎င်းသည် ဤ** နမူနာ၏ Responses နှင့် conversation လုပ်ဆောင်ချက်များအတွက် လိုအပ်သည်။ ယခင်က ဤ role ကို
Azure AI User **ဟု ခေါ်ခဲ့သော်လည်း role ID မှာ မပြောင်းလဲပါ။ အမည်ပြောင်းလဲမှုကာလအတွင်း role ID ကို အသုံးပြုပါ-**;
Local တွင် လုပ်ဆောင်ခြင်း

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### မပို့မီ တူညီသော catalog ကို လုပ်ဆောင်နိုင်သည်။

အတွက် scope သတ်မှတ်ထားသော data-plane token တစ်ခု ရယူပြီး runner ကို သင့် deployment သို့ ညွှန်ပေးပါ-
`https://ai.azure.com/` Exit code များ-

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

အားလုံးအောင်မြင်သည်၊ `0` assertion မအောင်မြင်၊ `1` runner error `2` catalog မမှန်၊ (token / အတည်ပြုထားသည့်အရာများ).

## 2026 ဒီဇင်ဘာ 10 ရက်တွင် စမ်းသပ်ရန်အတွက် ယာယီ Microsoft Foundry project နှင့်

deployment ကို အသုံးပြု၍ စစ်ဆေးထားသည်။ `gpt-5.1` အဆင့်

| ရလဒ် | indexing ပြီးသည်အထိ စောင့်ပြီးနောက် agent က employee-directory မေးခွန်းများကို ဖြေကြားသည် |
|------|--------|
| `setup_vector_store.py` တိုက်ရိုက် လုပ်ဆောင်သည် | Hosted agent ကို local တွင် လုပ်ဆောင်ခြင်း- grounded directory အဖြေနှင့် coding အဖြေ |
| တိုက်ရိုက် လုပ်ဆောင်သည် | ရွေးချယ်စရာ A source deployment၊ |
| session တစ်ခုတည်းတွင် invocation နှစ်ကြိမ်ပြုလုပ်ပြီး ပထမ turn ကို ပြန်လည်မှတ်မိသည် `show`, `doctor`အစောပိုင်း build တစ်ခုဖြင့် တိုက်ရိုက် လုပ်ဆောင်သည် | extension `azure.ai.agents` beta.22 (နှင့် နောက်တစ်ကြိမ်) 1.40.2 နှင့် `azd` မှ Smoke case များ `azure.ai.agents` 1.3.1 |
| ဖြန့်ကျက်ထားသော agent ကို စမ်းသပ်သည် `hosted-agent/tests/smoke-tests.json` ပထမအကြိမ်တွင် 7 ခုအနက် 6 ခုသာ အောင်မြင်ခဲ့သည်၊ အကြောင်းမှာ agent က သက်ဆိုင်မှုမရှိသော တောင်းဆိုချက်ကို ဖြေခဲ့သောကြောင့် ဖြစ်သည်။ | ရှိ နယ်ပယ်ဆိုင်ရာ ညွှန်ကြားချက်များကို ပိုမိုတင်းကျပ်ပြီးနောက် ပြန်လည်စမ်းသပ်မှုသည် toolchain နှစ်မျိုးစလုံးတွင် 7 ခုလုံး အောင်မြင်ခဲ့သည် `main.py` ဖြန့်ကျက်ထားသော agent နှင့် ChatKit backend- streamed reply၊ restart ပြီးနောက် conversation ကို ပြန်ဖွင့်နိုင်သည် |
| အစောပိုင်း extension build ဖြင့်သာ တိုက်ရိုက် လုပ်ဆောင်သည်။ Frontend ကို build လုပ်ခဲ့သော်လည်း browser ဖြင့် မစမ်းသပ်ခဲ့ပါ | တိုက်ရိုက် လုပ်ဆောင်ခဲ့သည်။ Agent နှင့် ၎င်း၏ version များကို ဖယ်ရှားပြီးဖြစ်သည် |
| `azd ai agent delete --force` | တိုက်ရိုက် လုပ်ဆောင်ခဲ့သည်။ Agent နှင့် ၎င်း၏ version များကို ဖယ်ရှားပြီးဖြစ်သည် |
| အော့ဖ်လိုင်းစမ်းသပ်မှုများ (`hosted-agent` 2, `chatkit-server` 4), ကွန်တိန်နာတည်ဆောက်မှုနှင့် `/readiness` probe | စမ်းသပ်မှုများနှင့် ကွန်တိန်နာတည်ဆောက်မှုသည် စက်တွင်းတွင် အောင်မြင်သည်; `/readiness` HTTP 200 ကို ပြန်ပေးပြီး Docker health check လည်း အောင်မြင်သည်။ ၎င်းတို့ကို pull request CI စစ်ဆေးမှုများအဖြစ် သတ်မှတ်ထားသည်; ပြန်လည်ရေးသားထားသော workflow ကို GitHub တွင် မလုပ်ဆောင်ရသေးပါ |

**မလုပ်ဆောင်ရသေးပါ:** ရွေးချယ်စရာ B (`deploy.py` သင့်ကိုယ်ပိုင် registry သို့ push လုပ်ပြီး image ကို မှတ်ပုံတင်ခြင်း), ထို့နောက်
လက်ဖြင့်စတင်လုပ်ဆောင်ရသော GitHub Actions smoke job နှင့် GitHub-hosted CI ကွန်တိန်နာတည်ဆောက်မှု။

## ပြဿနာဖြေရှင်းခြင်း

### Agent က တုံ့ပြန်ခြင်းမရှိပါ
- Microsoft Foundry တွင် hosted agent ကို ဖြန့်ချထားပြီး လုပ်ဆောင်နေကြောင်း စစ်ဆေးပါ
- စစ်ဆေးပါ `HOSTED_AGENT_NAME` သင့် deployment နှင့် ကိုက်ညီပြီး release ဗားရှင်းတစ်ခု **အသက်ဝင်နေကြောင်း**

### Vector store အမှားများ
- သေချာစစ်ဆေးပါ `VECTOR_STORE_ID` မှန်ကန်စွာ သတ်မှတ်ထားကြောင်း
- vector store တွင် ဝန်ထမ်းဒေတာ ပါဝင်ကြောင်း စစ်ဆေးပါ

### အထောက်အထားစိစစ်မှု အမှားများ
- လုပ်ဆောင်ပါ `az login` အထောက်အထားများကို အသစ်ပြန်လည်ရယူရန်
- Microsoft Foundry ပရောဂျက်ကို အသုံးပြုခွင့်ရှိကြောင်း သေချာစစ်ဆေးပါ

## အရင်းအမြစ်များ

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ကို ကိုယ်တိုင် host လုပ်သည့် ဥပမာများ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ဖြင့် Microsoft Foundry Agents ကို Smoke Test လုပ်ခြင်း (ဘလော့ဂ်)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service အကြောင်းအကျဉ်း](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ Prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agents နှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းကြည့်ရှုမှု)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ကို အသုံးပြုထားသော agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative agents နှင့် custom engine agents ကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ကို Foundry Agent Service နှင့် ပေါင်းစည်းခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ရှိ အခန်းကဏ္ဍအခြေပြု ဝင်ရောက်ခွင့်ထိန်းချုပ်မှု](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## နောက်တစ်ဆင့်များ

သီးသန့် **စမ်းသပ်ရန် agent တစ်ခုအတွက်**, လုပ်ဆောင်ပါ `azd ai agent show --output json` စတင်ပြင်ဆင်ထားသော မိတ္တူတွင်
လုပ်ဆောင်မီ အမည်ကို အတည်ပြုပါ `azd ai agent delete --force`. ၎င်းက ဖျက်ပစ်သည် **ဗားရှင်းအားလုံးကို**
နှင့် agent ၏ session များကို အဆုံးသတ်သည်။ စမ်းသပ်မှုအတွက် အသုံးပြုခဲ့သော စကားဝိုင်းများ၊ ဝန်ထမ်းလမ်းညွှန်
vector store **နှင့် သီးခြားတင်ထားသော ၎င်း၏ မူရင်းဖိုင်ကို** ဤလေ့ကျင့်ခန်းအတွက် သင်ဖန်တီးထားမှသာ ဖယ်ရှားပါ။
သင်ဖန်တီးထားသော image များကို ဖယ်ရှားပါ။ သီးသန့် lab
resource group တွင် မျှဝေသုံးစွဲသော ပရောဂျက်များ၊ မော်ဒယ်များ သို့မဟုတ် ဒေတာများ မပါရှိကြောင်း အတည်ပြုပြီးမှသာ ဖျက်ပါ။
စက်တွင်းဆာဗာများကို ရပ်တန့်ပြီး ဖျက်ပစ်ပါ `chatkit-server/chatkit_onboarding.db` ၎င်း၏ မှတ်တမ်းကို မလိုအပ်တော့ပါက။

သင့် agent သည် Microsoft က စီမံခန့်ခွဲသော အခြေခံအဆောက်အအုံပေါ်တွင် လုပ်ဆောင်သည်။ ၎င်းကို လုပ်ငန်းသုံး production အဆင့်သို့ ရွှေ့ရန် —
၎င်း၏ဒေတာကို မည်သည့်နေရာတွင် ထားရှိမည်ကို ထိန်းချုပ်ခြင်း (ဒေတာအချုပ်အခြာအာဏာ၊ သီးသန့်ကွန်ရက်ချိတ်ဆက်မှု၊ သင့်ကိုယ်ပိုင် Azure ကို ယူဆောင်လာခြင်း
Cosmos DB / Storage / AI Search) နှင့် ၎င်း၏ ကိရိယာများကို စီမံကြီးကြပ်ခြင်း — ဆက်လက်လေ့လာရန်
**[သင်ခန်းစာ ၅: Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, ထိုသင်ခန်းစာတွင်
အရေးကြီးသော ကွာခြားချက်ကို ရှင်းပြထားသည် **Hosted Agents** နှင့် **Capability Hosts**.

agent ကို ဖြန့်ချထားပြီးသည်နှင့်၊ သင်လည်း ၎င်းကို [routines များဖြင့် အချိန်ဇယားအတိုင်း လုပ်ဆောင်နိုင်သည်](../lesson-10-routines/README.md)
(အစမ်းကြည့်ရှုမှု) နှင့် [production တွင် စောင့်ကြည့်နိုင်သည်](../lesson-12-production-monitoring/README.md).
ပြောင်းလဲမှုများကို smoke tests နှင့် evaluations များဖြင့် စစ်ဆေးပြီးနောက် စမ်းသပ်ထားသော ဗားရှင်းကို မြှင့်တင်ရန် ကြည့်ပါ
[သင်ခန်းစာ ၁၃: CI/Agents အတွက် CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->