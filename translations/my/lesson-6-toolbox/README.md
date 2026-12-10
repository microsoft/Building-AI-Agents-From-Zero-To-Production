# သင်ခန်းစာ ၆: Microsoft Toolbox — Agent များအတွက် စီမံအုပ်ချုပ်ထားသော Tools များ

ရေးသားသူ [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md) သင့် hosted agent သည်
သင့်အဖွဲ့အစည်းလိုအပ်သော storage နှင့် governance အနေအထားဖြင့် production တွင် အလုပ်လုပ်နေပြီဖြစ်သည်။ သို့သော်
သင်ခန်းစာ ၄ ရှိ agent ကို ပြန်ကြည့်ပါ—tool တိုင်းကို **ကုဒ်ထဲတွင် တိုက်ရိုက်သတ်မှတ်ထားပြီး** ထဲသို့ ထည့်ထားသည် `main.py` — Microsoft Learn MCP URL၊
file-search vector store စသည်တို့ဖြစ်သည်။ Agent တစ်ခုအတွက်တော့ အလုပ်ဖြစ်သည်။ သို့သော် **မ** agent နှင့် team ဒါဇင်များစွာရှိသော
အဖွဲ့အစည်းတစ်ခုအတွက်တော့ အတိုင်းအတာတိုးချဲ့၍ မရပါ။

ဤသင်ခန်းစာတွင် **Microsoft Toolbox**: ကို မိတ်ဆက်ပေးမည်။ ၎င်းသည် Foundry တွင် စုစည်းရွေးချယ်ထားသော
tools **အစုတစ်ခုကို တစ်ကြိမ်တည်း သတ်မှတ်ပြီး**, ၎င်းတို့ကို **ဗဟိုမှ**, စီမံခန့်ခွဲကာ **တစ်ခုတည်းဖြစ်သော၊
စီမံအုပ်ချုပ်ထားသည့် endpoint မှတစ်ဆင့် မည်သည့် agent ကိုမဆို ပေးသုံးနိုင်စေသည့် နည်းလမ်းဖြစ်သည်**.

## သင်ယူမှုရည်မှန်းချက်များ

ဤသင်ခန်းစာအဆုံးတွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်-

- Toolbox က ဖြေရှင်းပေးသည့် tool များ ပြန့်ကျဲနေမှုပြဿနာကို ရှင်းပြနိုင်မည်။
- Toolbox ၏ **တည်ဆောက်ခြင်း** နှင့် **အသုံးပြုခြင်း** မဏ္ဍိုင်များ၊ ထို့ပြင် toolbox တွင် ပါဝင်နိုင်သည့် tool အမျိုးအစားများကို ဖော်ပြနိုင်မည်။
- **တည်ဆောက်ခြင်း** Foundry SDK ဖြင့် toolbox ဗားရှင်းတစ်ခု တည်ဆောက်နိုင်မည်။
- **အသုံးပြုခြင်း** Microsoft Agent Framework hosted agent မှ MCP endpoint တစ်ခုတည်းကို အသုံးပြု၍ toolbox ကို အသုံးချနိုင်မည်။
- အသုံးပြုခြင်း **ဗားရှင်းထိန်းချုပ်မှု** ကို အသုံးပြုကာ agent ကုဒ်ပြောင်းလဲမှု သို့မဟုတ် ပြန်လည်ဖြန့်ချိမှုမလိုဘဲ tool ပြောင်းလဲမှုများကို ထုတ်လွှတ်နိုင်မည်။
- ကျင့်သုံးခြင်း **စီမံအုပ်ချုပ်မှု**: RBAC၊ အထောက်အထားစိစစ်မှုအချက်အလက် ထည့်သွင်းပေးခြင်းနှင့် guardrail (RAI) မူဝါဒများကို ကျင့်သုံးနိုင်မည်။

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးမြောက်ထားရန် [သင်ခန်းစာ ၄](../lesson-4-agentdeployment/README.md) ဖြစ်နိုင်ပါက
   [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md).
2. တစ်ခု **Microsoft Foundry** ပရောဂျက်နှင့် toolbox ရင်းမြစ်များ ဖန်တီးစီမံရန် ခွင့်ပြုချက်။
3. **Azure CLI** တွင် အထောက်အထားစိစစ်ပြီးဖြစ်ရန်။ `az login`။ Foundry toolbox API များတွင်
   `https://ai.azure.com/.default` အောက်ဖော်ပြပါကုဒ်တွင် ပြထားသည့် (token scope).
4. **Python 3.12+** နှင့် သင်ခန်းစာ၏ dependencies များ ထည့်သွင်းထားရန်။ (`pip install -r ../requirements.txt`).
5. လက်ရှိအသုံးပြုနိုင်ပြီး အနားပေးရုပ်သိမ်းထားခြင်းမရှိသော model deployment တစ်ခု (ဥပမာ `gpt-5.1`)။ အနားပေးရုပ်သိမ်းထားသော GPT-4o / နှင့် GPT-4.1 ကို မသုံးပါနှင့်။

---

## ၁။ ပြဿနာ- tool များ ပြန့်ကျဲနေခြင်း

Agent တစ်ခုသည် REST API များ၊ MCP server များ၊ connector များနှင့် flow များကဲ့သို့ tool အများအပြားကို မှီခိုနိုင်ပြီး တစ်ခုချင်းစီတွင်
ကိုယ်ပိုင် authentication နည်းလမ်းနှင့် တာဝန်ယူသည့် team ရှိသည်။ အဖွဲ့အစည်းတစ်ခုလုံးတွင် အတိုင်းအတာချဲ့ထွင်လာသည်နှင့်အမျှ-

- Team များသည် **တူညီသော tool များကို ပြန်လည်တည်ဆောက်ကြသည်** — သီးခြားစီဖြစ်သည်။
- **အထောက်အထားစိစစ်မှုအချက်အလက်များကို မိတ္တူပွားထားရပြီး** agent များနှင့် repo များအကြား ထပ်နေသည်။
- **စီမံအုပ်ချုပ်မှုသည် တစ်သမတ်တည်းမဖြစ်တော့ပါ** — agent တစ်ခုချင်းစီက (မေ့လျော့ခြင်း သို့မဟုတ်) မူဝါဒကို ကိုယ်တိုင်လိုက်နာစေသည်။
- ထို့ပြင် **မြင်သာမှု** နည်းပါးသဖြင့် ဘယ် tool တွေရှိသလဲ၊ ဘယ်သူတွေ သုံးနေသလဲဆိုတာ မသိနိုင်ပါ။

ပြဿနာမှာ model များ မစွမ်းဆောင်နိုင်ခြင်းမဟုတ်ဘဲ developer များ ရပ်တန့်သွားရခြင်းမှာ **tool ပေါင်းစည်းခြင်းက
အတားအဆီး ဖြစ်လာသောကြောင့်ဖြစ်သည်**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

လုပ်ငန်းကြီးများတွင် gateway၊ credential vault၊ မူဝါဒများနှင့် observability ကဲ့သို့ အခြေခံအဆောက်အအုံများ ရှိပြီးသားဖြစ်သည်။
မရှိခဲ့သည်မှာ ၎င်းတို့ကို ထုပ်ပိုးပြီး **ပြန်သုံးနိုင်၊
ရှာဖွေတွေ့ရှိနိုင်ကာ မူလကတည်းက စီမံအုပ်ချုပ်ထားသော**. အရာတစ်ခုအဖြစ် ဖန်တီးပေးသည့် developer အတွေ့အကြုံဖြစ်သည်။ ၎င်းမှာ Toolbox ဖြစ်သည်။

---

## ၂။ Toolbox ဆိုတာဘာလဲ

A **Toolbox** သည် **စီမံခန့်ခွဲထားသော Foundry ရင်းမြစ်**. တစ်ခုဖြစ်သည်။ စုစည်းရွေးချယ်ထားသော tool အစုတစ်ခုကို တစ်ကြိမ်သတ်မှတ်ပြီး
Foundry တွင် ဗဟိုမှ စီမံကာ **MCP နှင့် ကိုက်ညီသော endpoint တစ်ခုတည်းမှတစ်ဆင့်** မည်သည့်
agent မဆို အသုံးပြုနိုင်အောင် ပေးထားသည်။ Runtime တွင် platform က **အထောက်အထားစိစစ်မှုအချက်အလက် ထည့်သွင်းပေးခြင်း၊ token ပြန်လည်သက်တမ်းတိုးခြင်းနှင့်
လုပ်ငန်းအဆင့် မူဝါဒများကို အာမခံလိုက်နာစေခြင်း**.

တို့ကို ကိုင်တွယ်ပေးသည်။ Toolbox သည် စီမံခန့်ခွဲထားသော ရင်းမြစ်ဖြစ်သောကြောင့် tool များကို ထည့်၊ ဖယ်ရှား သို့မဟုတ် ပြင်ဆင်နိုင်ပြီး **သင့်
agent ထဲရှိ ကုဒ်ကို ပြောင်းလဲစရာမလိုပါ** — agent သည် အမြဲတမ်း endpoint တစ်ခုတည်းကိုသာ ချိတ်ဆက်သည်။

Toolbox သည် tool lifecycle ကို မဏ္ဍိုင်လေးခုဖြင့် လွှမ်းခြုံထားပြီး **တည်ဆောက်ခြင်း** နှင့် **အသုံးပြုခြင်း** တို့ကို
ယနေ့တွင် ရရှိနိုင်သည်-

| မဏ္ဍိုင် | အခြေအနေ | အသုံးဝင်ပုံ |
|--------|--------|-----------------|
| **တည်ဆောက်ခြင်း** | ယနေ့တွင် ရရှိနိုင်သည် | Tool များကို ရွေးချယ်ခြင်း၊ authentication ကို ဗဟိုမှ ပြင်ဆင်ခြင်းနှင့် team မည်သူမဆို အသုံးပြုနိုင်သော toolbox ကို ထုတ်ဝေခြင်း။ |
| **အသုံးပြုခြင်း** | ယနေ့တွင် ရရှိနိုင်သည် | Toolbox ရှိ tool အားလုံးကို dynamic ရှာဖွေတွေ့ရှိပြီး ခေါ်သုံးနိုင်ရန် မည်သည့် agent ကိုမဆို MCP နှင့် ကိုက်ညီသော endpoint တစ်ခုတည်းသို့ ချိတ်ဆက်ခြင်း။ |

အသုံးပြုနိုင်သည့် ပတ်ဝန်းကျင်သည် **ပွင့်လင်းသည်**: MCP နှင့် ကိုက်ညီသော runtime သို့မဟုတ် client မည်သည့်အရာမဆို toolbox ကို အသုံးပြုနိုင်သည်—
Microsoft Agent Framework၊ LangGraph၊ GitHub Copilot၊ Claude Code၊ Microsoft Copilot Studio သို့မဟုတ်
ကိုယ်ပိုင်ကုဒ်။

### Toolbox တွင် ပါဝင်နိုင်သည့် tool အမျိုးအစားများ

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent အချင်းချင်း
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill ရည်ညွှန်းချက်များ၊ ထို့အပြင်
**Guardrail (RAI) မူဝါဒတစ်ခု** ကို toolbox အဆင့်တွင် အသုံးချနိုင်သည်။

> **အကြံပြုချက်:** ထည့်ပါ `description` ကို **tool** တိုင်းတွင် ထည့်ထားပါက model သည် သင့်တော်သည့် tool ကို ရွေးနိုင်မည်။ Toolbox တွင်
> အများဆုံး **အမည်မပေးထားသော tool တစ်ခုစီသာ ခွင့်ပြုသည်** — အမျိုးအစားတူ ထပ်မံထည့်သည့် instance တစ်ခုစီကို
> သီးခြား `name`အမည်ပေးပါ၊ မဟုတ်ပါက `invalid_payload` အမှားဖြစ်မည်။

---

## ၃။ Toolbox တည်ဆောက်ခြင်း

Toolbox များကို Foundry SDK များဖြင့် စီမံခန့်ခွဲသည် (Python/.NET/JavaScript)တို့အပြင် REST API `azd`နှင့်
**VS Code အတွက် Microsoft Foundry Toolkit**. တို့ဖြင့်လည်း စီမံနိုင်သည်။ Python (`azure-ai-projects`) ပုံစံမှာ အောက်ပါအတိုင်းဖြစ်သည်-

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

သင် **မလုပ်** သည်ကို သတိပြုပါ- agent ထဲတွင် လျှို့ဝှက်အချက်အလက်များ မထည့်ပါ။ အထောက်အထားစိစစ်မှုအချက်အလက်များကို Foundry
**connection** (`project_connection_id`) တွင် သိမ်းဆည်းထားပြီး ခေါ်ဆိုသည့်အချိန်တွင် platform က ထည့်သွင်းပေးသည်။

> **အစမ်းသုံးအဆင့် မှတ်ချက်.** Toolbox **စီမံခန့်ခွဲမှု—** (ဖန်တီးခြင်းနှင့်/ဗားရှင်းများကို အပ်ဒိတ်လုပ်ခြင်း) တို့သည် အစမ်းသုံးလုပ်ဆောင်ချက်များဖြစ်သည်။
> အထက်ပါပြထားသော `project.toolboxes.*` လုပ်ဆောင်ချက်များကို ပံ့ပိုးပေးသည့် SDK အစမ်းသုံးဗားရှင်းများ၊ REST API `azd`,
> နှင့် **VS Code အတွက် Foundry Toolkit** တို့တွင် ပါဝင်သော်လည်း **မ** ဤသင်ခန်းစာ၏ အခြားနေရာများတွင် အသုံးပြုထားသည့် ပုံသေဗားရှင်းထဲတွင် `azure-ai-projects` ပါဝင်ပါ။
> ပါ။ အထက်ပါ code အပိုင်းကို Build အဆင့်၏ ပုံစံအဖြစ်သာ သဘောထားပါ။ အဆင့်လိုက်နှိပ်၍ လုပ်ဆောင်လိုပါက
> toolbox ကို **Foundry portal** သို့မဟုတ် **Foundry Toolkit**. တွင် ဖန်တီးပါ။ အောက်ပါ
> **အသုံးပြုခြင်း** အဆင့်သည် ယနေ့တွင် သင်ခန်းစာ၏ ပုံသေ SDK နှင့် အလုပ်လုပ်သည်။

---

## ၄။ သင့် agent မှ toolbox ကို အသုံးပြုခြင်း

Toolbox သည် **MCP endpoint**. တစ်ခုကို ပေးထားသည်။ ပုံစံနှစ်မျိုးရှိသည်-

| အခန်းကဏ္ဍ | Endpoint | အသုံးပြုရမည့်အချိန် |
|------|----------|-------------|
| **Toolbox အသုံးပြုသူ** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agent များကို ချိတ်ဆက်ပါ။ အမြဲတမ်း **ပုံသေဗားရှင်း**. |
| **ကို ပေးသည်။** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | မြှင့်တင်မတင်မီ သီးခြားဗားရှင်းတစ်ခုကို စမ်းသပ်ပါ။ |

> **Agent များကို *အသုံးပြုသူ* endpoint သို့ ချိတ်ဆက်ပါ။.** ၎င်းသည် အမြဲတမ်း ပုံသေဗားရှင်းကို ပေးသောကြောင့်
> ဗားရှင်းအသစ်များကို မြှင့်တင်နိုင်သည် **agent ကုဒ်ကို ပြောင်းလဲခြင်း သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်းမရှိဘဲ။**.

### Microsoft Agent Framework hosted agent နှင့် ပေါင်းစည်းခြင်း

သင်ခန်းစာ ၄ ရှိ agent တွင် တိုက်ရိုက်သတ်မှတ်ထားသော MCP tool တစ်ခု ထည့်ခဲ့သည်ကို သတိရပါ `client.get_mcp_tool(...)`။ Toolbox နှင့်အတူ
၎င်းအစား **တစ်ခုတည်းကို** `MCPStreamableHTTPTool` toolbox endpoint သို့ ညွှန်ပြပါ—ထိုအခါ agent
ရရှိမည် **toolbox ထဲရှိ** tool အားလုံးကို ဗဟိုမှ စီမံအုပ်ချုပ်ထားသည့်အတိုင်း-

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

သက်ဆိုင်ရာ `.env` (မှတ်ချက်- **လက်ရှိအသုံးပြုနိုင်သော** ဥပမာ `gpt-5.1`, **ကို အသုံးပြုပါ၊** အနားပေးရုပ်သိမ်းထားသော model ကို မသုံးပါနှင့်။
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **အရင်စစ်ဆေးပါ.** Agent အပြည့်အစုံကို ချိတ်ဆက်မီ MCP client SDK တစ်ခုကို (`pip install mcp`) ချိတ်ဆက်ပြီး
> ဗားရှင်းအလိုက် **endpoint သို့** ဝင်ရောက်ကာ tool များ မျှော်မှန်းထားသည့်အတိုင်း တင်လာကြောင်း အတည်ပြုရန် စာရင်းထုတ်ကြည့်ပါ။

### အသုံးပြုမှု နမူနာကို လုပ်ဆောင်ပါ

ဤသင်ခန်းစာတွင် အလုပ်လုပ်နိုင်သော အသုံးပြုမှုဘက် နမူနာတစ်ခု ပါဝင်သည်၊ [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)။ ၎င်းသည်
သင်ခန်းစာ ၂ တွင် သင်ခဲ့သော `FoundryChatClient.get_mcp_tool(...)` ပုံစံအတိုင်းဖြစ်သော်လည်း တစ်ခုတည်းသော
MCP tool ကို သင့် **toolbox** endpoint သို့ ညွှန်ပြထားသည်—ထိုအခါ agent သည် toolbox ထဲရှိ စီမံအုပ်ချုပ်ထားသော tool အားလုံးကို ရရှိမည်-

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

ပြထားသော `http://localhost:8096` URL ကို ဖွင့်ပြီး သင့်
toolbox ထဲရှိ tool တစ်ခုကို အသုံးပြုစေမည့် မေးခွန်းတစ်ခု မေးပါ။ Toolbox တွင် tool တစ်ခု ထည့်ပါ သို့မဟုတ် အဆင့်မြှင့်ပြီး ထပ်မေးပါ— **ဤ
ကုဒ်** ကို မပြောင်းဘဲ—ဗဟိုမှ စီမံအုပ်ချုပ်ခြင်းနှင့် ဗားရှင်းထိန်းချုပ်မှုကို လက်တွေ့ကြည့်ရှုရန်။

---

## ၅။ ဗားရှင်းထိန်းချုပ်မှု- tool ပြောင်းလဲမှုများကို ဘေးကင်းစွာ ထုတ်လွှတ်ခြင်း

Toolbox ဗားရှင်းထိန်းချုပ်မှုဖြင့် ပြောင်းလဲမှုများ အကျိုးသက်ရောက်မည့်အချိန်ကို တိတိကျကျ ထိန်းချုပ်နိုင်သည်-

1. **ဖန်တီးပါ** tool အစုကို အပ်ဒိတ်လုပ်ထားသော toolbox ဗားရှင်းအသစ်တစ်ခု။
2. **စမ်းသပ်ပါ** ၎င်းကို ဗားရှင်းအလိုက် (developer) endpoint တွင်။
3. **မြှင့်တင်ပါ** ၎င်းကို `default_version` အဆင်သင့်ဖြစ်သည့်အခါ။

တစ်ခုချင်းစီသော agent သည် **အသုံးပြုသူ** endpoint ကို ညွှန်ထားပါက မြှင့်တင်ထားသော ဗားရှင်းကို အလိုအလျောက် ရရှိမည်— **ကုဒ်
ပြောင်းလဲမှုနှင့် ပြန်လည်ဖြန့်ချိမှု မလိုပါ**. (သင်ဖန်တီးသော ပထမဆုံးဗားရှင်းကို အလိုအလျောက် ပုံသေဗားရှင်းအဖြစ် မြှင့်တင်ပေးသည်။)

၎င်းသည် tool စီမံအုပ်ချုပ်မှုအတွက် blue/green deployment နှင့် တူညီသည်- ပြောင်းလဲမှုတစ်ခုကို သီးခြားစမ်းသပ်ပြီး
ထို့နောက် အသုံးပြုသူအားလုံးအတွက် ပုံသေကို တစ်ပြိုင်နက် ပြောင်းလိုက်ခြင်းဖြစ်သည်။

---

## ၆။ စီမံအုပ်ချုပ်မှု- Toolbox က ထိန်းချုပ်မှုကို မည်သို့တိုးတက်စေသနည်း

Toolbox ကို **အစကတည်းက စီမံအုပ်ချုပ်ထားသည်**. သင်သိထားသင့်သော စီမံအုပ်ချုပ်မှု ထိန်းချုပ်နည်းများမှာ-

- **RBAC.** ပရောဂျက်တွင် **Foundry User** အခန်းကဏ္ဍကို အောက်ပါ အထောက်အထားအတည်ပြုသူတစ်ဦးစီအား ပေးပါ- **toolbox ဗားရှင်းများကို စီမံသည့်** developer
  ၊ hosted agent များက runtime တွင် tool များခေါ်သည့်အခါ အသုံးပြုသော **agent ၏ စီမံခန့်ခွဲထားသော identity** (နှင့်
  runtime)တွင် OAuth flow များအတွက် proxy လုပ်ပေးသည့် identity ဖြစ်သော **နောက်ဆုံးအသုံးပြုသူ** ။
- **အထောက်အထားစိစစ်မှုအချက်အလက်များကို ဗဟိုမှ စီမံခြင်း.** Tool အထောက်အထားစိစစ်မှုအချက်အလက်များသည် Foundry **connection**, များတွင် ရှိပြီး agent ကုဒ်
  သို့မဟုတ် `.env` ဖိုင်များတွင် မရှိပါ။ Platform က ၎င်းတို့ကို ထည့်သွင်းပေးပြီး runtime တွင် token များကို သက်တမ်းတိုးပေးသည်။
- **Guardrail များ (RAI မူဝါဒ).** ကို အမည်ပေး၍ တာဝန်ယူမှုရှိသော AI မူဝါဒအဖြစ် toolbox ဗားရှင်းတစ်ခုတွင် ချိတ်ဆက်နိုင်သည်
  `policies.rai_config.rai_policy_name`။ ၎င်းသည် **toolbox အဆင့်**, တွင် သီးခြားလုပ်ဆောင်ပြီး မည်သည့်
  model အဆင့် content filter နှင့်မဆို ကင်းလွတ်ကာ tool input နှင့် output များကို စစ်ဆေးသည်။
- **MCP အတည်ပြုချက်.** Tool တစ်ခုချင်းစီအလိုက် `require_approval` MCP tool ခေါ်ဆိုမှုတစ်ခုအတွက် အတည်ပြုချက်လိုမလိုကို ထိန်းချုပ်သည်—
  သင်တွေ့ခဲ့ပြီးဖြစ်သော အတည်ပြုချက်လုပ်ငန်းစဉ်အယူအဆနှင့် တူညီသည် [သင်ခန်းစာ ၅ §၇](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **သီးသန့်ကွန်ရက်ချိတ်ဆက်မှု.** Toolbox သည် အောက်ပါအဖွဲ့အစည်းများအတွက် virtual network ပြင်ဆင်မှုများကို ပံ့ပိုးပေးသည်
  ကွန်ရက်အတွင်း၌သာ traffic ကို ထိန်းသိမ်းလိုသော အဖွဲ့အစည်းများ။
- **မြင်သာမှု.** Tool များကို ဗဟိုမှ စာရင်းပြုစုထားသောကြောင့် နောက်ဆုံးတွင် မည်သည့်အရာများ
  ရှိကြောင်း၊ မည်သူက အသုံးပြုကြောင်း စာရင်းရရှိနိုင်သည်။

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **သင်ခန်းစာ ၄ ကို ပြန်လည်ဖွဲ့စည်းပါ.** သင်ခန်းစာ ၄ ရှိ agent တွင် Microsoft Learn MCP tool ကို တိုက်ရိုက်သတ်မှတ်ထားသည်။ ထို tool ကို
   toolbox `agent-tools` သို့ ရွှေ့ပြီး `main.py` toolbox အသုံးပြုသူ
   endpoint သို့ ပြန်ညွှန်မည်ဆိုပါစို့။ `main.py`တွင် ဘာတွေပြောင်းလဲမည်နည်း။ ဘာတွေ မရှိတော့မည်နည်း။
2. **ဗားရှင်းတိုးမြှင့်မှုကို ရေးဆွဲပါ.** Agent ငါးခုအသုံးပြုနေသော live toolbox တစ်ခုသို့ Web Search tool ထည့်ရန် လိုအပ်သည်။
   ဖန်တီး → စမ်းသပ် → မြှင့်တင် အဆင့်များကို ဖော်ပြပြီး agent ငါးခုလုံးကို
   အဘယ်ကြောင့် ပြန်လည်ဖြန့်ချိရန်မလိုကြောင်း ရှင်းပြပါ။
3. **Authentication identity များကို ရွေးချယ်ပါ.** OAuth အခြေခံ MCP tool တစ်ခုကို
   toolbox မှတစ်ဆင့် ခေါ်သည့် hosted agent အတွက် **Foundry User** အခန်းကဏ္ဍကို မည်သည့် identity များက လိုအပ်သနည်း၊ အဘယ်ကြောင့်နည်းဆိုသည်ကို စာရင်းပြုစုပါ။
4. **Guardrail ကို ထည့်သွင်းရမည့်နေရာ.** Model အဆင့် content filter နှင့်
   toolbox guardrail တို့၏ ကွာခြားချက်ကို ရှင်းပြပြီး toolbox guardrail ကို အထူးလိုအပ်သည့် အခြေအနေတစ်ခု ဥပမာပေးပါ။

---

## အရင်းအမြစ်များ

- [Foundry တွင် toolbox တစ်ခု ဖန်တီး၊ စမ်းသပ်၊ ဖြန့်ချိရန်](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tool catalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrail များအကြောင်း အကျဉ်းချုပ်](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code တွင် Foundry ကို စတင်အသုံးပြုခြင်း (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**ယခင်:** [သင်ခန်းစာ ၅ — Production Hosted Agent များ](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **နောက်တစ်ခု:** [သင်ခန်းစာ ၇ — Multi-Agent နှင့် A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->