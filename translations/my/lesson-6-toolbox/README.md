# သင်ခန်းစာ 6: Microsoft Toolbox — Agent များအတွက် စီမံအုပ်ချုပ်မှုရှိသော ကိရိယာများ

ရေးသားသူ [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md) တွင် သင့် hosted agent ကို လည်ပတ်စေသည်
သင့်အဖွဲ့အစည်းလိုအပ်သော သိုလှောင်မှုနှင့် စီမံအုပ်ချုပ်မှုအဆင့်အတန်းဖြင့် production တွင် လည်ပတ်နေသည်။ သို့သော်
သင်ခန်းစာ 4 agent ကို ပြန်ကြည့်ပါ။ ကိရိယာတိုင်းကို **ကုဒ်တွင် တိုက်ရိုက်သတ်မှတ်ထားပြီး** အောက်ပါတို့တွင် ထည့်သွင်းထားသည် `main.py` — Microsoft Learn MCP URL၊
ဖိုင်ရှာဖွေမှု vector store စသည်တို့ ဖြစ်သည်။ ၎င်းသည် agent တစ်ခုအတွက် အလုပ်ဖြစ်သော်လည်း **မ** အေးဂျင့်များနှင့် အဖွဲ့များစွာရှိသော
အဖွဲ့အစည်းတစ်ခုအတွက် အတိုင်းအတာချဲ့ထွင်ရန် မလွယ်ကူပါ။

ဤသင်ခန်းစာတွင် **Microsoft Toolbox**: ကို မိတ်ဆက်ပေးထားပြီး၊ ၎င်းသည် Foundry တွင် စီစဉ်ရွေးချယ်ထားသော
ကိရိယာများ **ကို တစ်ကြိမ်တည်း သတ်မှတ်ကာ**, စီမံခန့်ခွဲပြီး **ဗဟိုမှ**, ထိန်းချုပ်ကာ အေးဂျင့်တိုင်းအတွက် **တစ်ခုတည်းသော၊
စီမံအုပ်ချုပ်မှုရှိသည့် endpoint မှတစ်ဆင့် အသုံးပြုနိုင်စေသည့် နည်းလမ်းဖြစ်သည်**. ဤ [Toolbox ဝန်ဆောင်မှုကို အထွေထွေရရှိနိုင်ပြီ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ဖြစ်သော်လည်း တစ်ဦးချင်းကိရိယာများနှင့် client ပေါင်းစည်းမှုများ၏ ထုတ်ဝေမှုအခြေအနေမှာ ကွဲပြားနိုင်သည်။

## သင်ယူရမည့် ရည်မှန်းချက်များ

ဤသင်ခန်းစာပြီးဆုံးသည့်အခါ သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်။

- Toolbox က ဖြေရှင်းပေးသည့် ကိရိယာများ အလွန်များပြားလာမှု ပြဿနာကို ရှင်းပြနိုင်ရန်။
- toolbox ကိရိယာများ တည်ဆောက်ခြင်း၊ ရှာဖွေခြင်း၊ အသုံးပြုခြင်းနှင့် စီမံအုပ်ချုပ်ခြင်းတို့ကို ဖော်ပြနိုင်ရန်။
- **တည်ဆောက်ခြင်း** Foundry SDK ဖြင့် toolbox ဗားရှင်းတစ်ခု။
- **အသုံးပြုခြင်း** MCP endpoint တစ်ခုမှတစ်ဆင့် local Microsoft Agent Framework agent တစ်ခုက toolbox ကို အသုံးပြုရန်။
- အသုံးပြုခြင်း **ဗားရှင်းထိန်းချုပ်မှု** အေးဂျင့်ကုဒ် ပြောင်းလဲခြင်း သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်းမလိုဘဲ ကိရိယာပြောင်းလဲမှုများကို ထုတ်ပေးရန်။
- ကျင့်သုံးခြင်း **စီမံအုပ်ချုပ်မှု**: RBAC၊ အထောက်အထားစိစစ်မှု အချက်အလက်ထည့်သွင်းခြင်းနှင့် guardrail (RAI) မူဝါဒများ။

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးမြောက်ထားရန် [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) ဖြစ်နိုင်လျှင်
   [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).
2. တစ်ခု **Microsoft Foundry** toolbox အရင်းအမြစ်များကို ဖန်တီးစီမံရန် ခွင့်ပြုချက်ရှိသော project။
3. **Azure CLI** တွင် အထောက်အထားစိစစ်မှု ပြုလုပ်ပြီးဖြစ်ရန် `az login`. နမူနာသည် token တောင်းယူရာတွင်
   `https://ai.azure.com/.default` သင့် developer အထောက်အထားကို အသုံးပြုသည်။
4. **Python 3.12+** သင်တန်း၏ dependencies များ ထည့်သွင်းထားပြီးဖြစ်ရန် (`python -m pip install -r requirements.txt`
   repository root မှ).
5. မော်ဒယ် deployment တစ်ခု (ဥပမာ `gpt-5.1`)ဖြစ်သည်။ root ထဲရှိ `.env`တွင် သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT`
   ကို သင့် project endpoint အဖြစ်လည်းကောင်း `FOUNDRY_MODEL` ကို **deployment အမည်အဖြစ်လည်းကောင်း**.

---

## 1. ပြဿနာ - ကိရိယာများ အလွန်များပြားလာခြင်း

Agent တစ်ခုတည်းသည် REST API များ၊ MCP server များ၊ connector များနှင့် flow များကဲ့သို့ ကိရိယာများစွာကို အားကိုးနိုင်ပြီး တစ်ခုချင်းစီတွင်
ကိုယ်ပိုင် အထောက်အထားစိစစ်မှုပုံစံနှင့် တာဝန်ယူသည့်အဖွဲ့ ရှိသည်။ အဖွဲ့အစည်းတစ်ခုလုံးအနှံ့ အတိုင်းအတာချဲ့ထွင်လာသည့်အခါ-

- အဖွဲ့များသည် **တူညီသည့် ကိရိယာများကို ထပ်မံတည်ဆောက်ကြသည်** သီးခြားစီ။
- **အထောက်အထားစိစစ်မှု အချက်အလက်များကို** အေးဂျင့်များနှင့် repository များအကြား ထပ်တူပွားထားရသည်။
- **စီမံအုပ်ချုပ်မှုမှာ တစ်သမတ်တည်းမရှိတော့ဘဲ** အေးဂျင့်တိုင်းက (မူဝါဒကို လိုက်နာခြင်း သို့မဟုတ် မေ့လျော့ခြင်းကို) ကိုယ်တိုင် ဆုံးဖြတ်ရသည်။
- ထို့အပြင် **မြင်သာမှုနည်းပါးသည်** မည်သည့်ကိရိယာများ ရှိသည်၊ မည်သူက အသုံးပြုနေသည်ကို သိရှိရန်။

Developer များ အလုပ်ရပ်တန့်နေခြင်းမှာ မော်ဒယ်များ မစွမ်းဆောင်နိုင်၍ မဟုတ်ဘဲ **ကိရိယာပေါင်းစည်းမှုက
အတားအဆီးဖြစ်နေသောကြောင့် ဖြစ်သည်**.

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

လုပ်ငန်းကြီးများတွင် gateway များ၊ အထောက်အထားစိစစ်မှု အချက်အလက်သိမ်းဆည်းရာများ၊ မူဝါဒများနှင့် စောင့်ကြည့်မြင်နိုင်မှုတို့အပါအဝင် အခြေခံအဆောက်အအုံများ ရှိပြီးသားဖြစ်သည်။
လိုအပ်နေခဲ့သည်မှာ ၎င်းတို့ကို တစ်စုတစ်စည်းတည်း ထည့်သွင်းပေးပြီး **ပြန်လည်အသုံးပြုနိုင်၊
ရှာဖွေတွေ့ရှိနိုင်ကာ ပုံမှန်အားဖြင့် စီမံအုပ်ချုပ်ထားသည့် developer အတွေ့အကြုံ ဖြစ်သည်**. ထိုအရာမှာ Toolbox ဖြစ်သည်။

---

## 2. Toolbox ဆိုသည်မှာ အဘယ်နည်း

တစ်ခု **Toolbox** သည် **Foundry တွင် စီမံခန့်ခွဲထားသော အရင်းအမြစ်**. ဖြစ်သည်။ သင်သည် ရွေးချယ်စီစဉ်ထားသော ကိရိယာအစုတစ်ခုကို တစ်ကြိမ်တည်း သတ်မှတ်ပြီး
၎င်းတို့ကို Foundry တွင် ဗဟိုမှ စီမံခန့်ခွဲကာ **MCP နှင့် ကိုက်ညီသည့် endpoint တစ်ခုတည်းမှတစ်ဆင့် အသုံးပြုနိုင်စေသည်** မည်သည့်
agent မဆို အသုံးပြုနိုင်သည်။ လုပ်ဆောင်နေချိန်တွင် ပလက်ဖောင်းက **အထောက်အထားစိစစ်မှု အချက်အလက်ထည့်သွင်းခြင်း၊ token သက်တမ်းတိုးခြင်းနှင့်
လုပ်ငန်းသုံး မူဝါဒများကို အတည်ပြုကျင့်သုံးခြင်းတို့ကို ကိုင်တွယ်ပေးသည်**.

Toolbox သည် စီမံခန့်ခွဲထားသော အရင်းအမြစ်ဖြစ်သောကြောင့် ကိရိယာများကို ထည့်ခြင်း၊ ဖယ်ရှားခြင်း သို့မဟုတ် ပြန်လည်သတ်မှတ်ခြင်းတို့ကို **မလိုဘဲ
သင့် agent ၏ကုဒ်ကို ပြောင်းလဲနိုင်သည်** — agent သည် အမြဲတမ်း endpoint တစ်ခုတည်းကိုသာ ချိတ်ဆက်သည်။

ဤ [Toolbox အကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
တွင် ကိရိယာများနှင့် အလုပ်လုပ်နိုင်သည့် နည်းလမ်းလေးမျိုးကို ဖော်ပြထားသည်-

| အဓိကလုပ်ဆောင်ချက် | ပံ့ပိုးပေးသည့်အရာ |
|--------|-----------------|
| **တည်ဆောက်ခြင်း** | ကိရိယာများရွေးချယ်ခြင်း၊ ၎င်းတို့၏ ချိတ်ဆက်မှုများကို ပြင်ဆင်သတ်မှတ်ခြင်းနှင့် ဗားရှင်းတစ်ခု ထုတ်ဝေခြင်း။ |
| **ရှာဖွေခြင်း** | မော်ဒယ်တောင်းဆိုမှုတိုင်းတွင် အဓိပ္ပာယ်ဖွင့်ဆိုချက်အားလုံးကို စာရင်းမပြုဘဲ tool search ဖြင့် သက်ဆိုင်ရာကိရိယာများကို ရှာဖွေခြင်း။ |
| **အသုံးပြုခြင်း** | ကိရိယာများကို ရှာဖွေခေါ်ယူရန် agent တစ်ခုကို MCP နှင့်ကိုက်ညီသော endpoint တစ်ခုတည်းသို့ ချိတ်ဆက်ခြင်း။ |
| **စီမံအုပ်ချုပ်ခြင်း** | ဝင်ရောက်ခွင့်၊ မူဝါဒများနှင့် ဗားရှင်းမြှင့်တင်မှုများကို ဗဟိုမှ စီမံခန့်ခွဲခြင်း။ |

အသုံးပြုမှုအပိုင်းသည် **ဖွင့်လှစ်ထားပြီး**: MCP နှင့်ကိုက်ညီသော runtime သို့မဟုတ် client မည်သည့်အရာမဆို toolbox ကို အသုံးပြုနိုင်သည် —
Microsoft Agent Framework၊ LangGraph၊ GitHub Copilot၊ Claude Code၊ Microsoft Copilot Studio သို့မဟုတ်
ကိုယ်ပိုင်ကုဒ်။

Toolbox များကို agent အမျိုးအစားအားလုံးအကြား မျှဝေအသုံးပြုနိုင်ပြီး hosted agent များအတွက်သာ သီးသန့်မဟုတ်ပါ။
Microsoft Copilot harness ကို အသုံးပြုသည့် prompt agent **(အစမ်းသုံးအဆင့်)** သည် toolbox ကို ခေါ်ယူနိုင်သော်လည်း ၎င်း၏ကိုယ်ပိုင်
instance identity တွင် **Foundry User** အခန်းကဏ္ဍကို သင့်အသုံးပြုသူအခန်းကဏ္ဍနှင့် သီးခြားစီ project ပေါ်၌ သတ်မှတ်ပေးရမည်။
ထိုအခန်းကဏ္ဍကို agent ရှိလာပြီးမှသာ သတ်မှတ်ပါ။ ကြည့်ရန်
[harness အထောက်အထားစိစစ်မှု ကြိုတင်လိုအပ်ချက်များ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox တစ်ခုတွင် ပါဝင်နိုင်သော ကိရိယာအမျိုးအစားများ

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill ရည်ညွှန်းချက်များ (အစမ်းသုံးအဆင့်)အပြင်၊
**Guardrail (RAI) မူဝါဒကို** toolbox အဆင့်တွင် အသုံးချနိုင်သည်။

> **အကြံပြုချက်:** တူညီသောကိရိယာများကို မော်ဒယ်က ခွဲခြားနိုင်ရန် ထူးခြားရှင်းလင်းသော အမည်များနှင့် ဖော်ပြချက်များကို အသုံးပြုပါ။
> အထောက်အပံ့အကြောင်းကို [toolbox လမ်းညွှန်](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> တွင် ကိရိယာ၊ ဒေသ၊ မော်ဒယ်နှင့် client အလိုက် စစ်ဆေးပါ။

---

## 3. Toolbox တည်ဆောက်ခြင်း

သင်တန်း၏ `azure-ai-projects` package ကို အသုံးပြုပြီး `project.toolboxes.create_version` နှင့် toolbox အတွက် သီးသန့် tool class ကို အသုံးပြုပါ။ အောက်ပါဥပမာသည် ဖတ်ရှုရန်သာဖြစ်သော
Microsoft Learn စာရွက်စာတမ်းရှာဖွေမှု ပါဝင်သည့် ဗားရှင်းတစ်ခုကို ထုတ်ဝေသည်။
Microsoft Learn စာရွက်စာတမ်းရှာဖွေမှု။ **၎င်းကို လုပ်ဆောင်ခြင်းသည် သင့် Foundry project ထဲသို့ ရေးသားသိမ်းဆည်းသည်။**. သင့်တွင် ရှိပြီးသားဖြစ်ပါက
toolbox တစ်ခု၊ ဤအဆင့်ကို ကျော်ပြီး ၎င်း၏ consumer endpoint ကို အသုံးပြုပါ။

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

အများပြည်သူသုံး Learn MCP server အတွက် downstream အထောက်အထားစိစစ်မှု မလိုအပ်ပါ။ ကာကွယ်ထားသော server အတွက်
Foundry **ချိတ်ဆက်မှုတစ်ခုကို** ပြင်ဆင်သတ်မှတ်ပြီး ၎င်း၏ `project_connection_id`ကို ရည်ညွှန်းပါ။ သင့် agent ထဲတွင် API
key ကို မထည့်ပါနှင့်။ REST API ကို အသုံးပြုပြီး toolbox များကို စီမံနိုင်သကဲ့သို့၊ `azd`သို့မဟုတ် Foundry Toolkit ကိုလည်း အသုံးပြုနိုင်သည်။

---

## 4. သင့် agent မှ toolbox ကို အသုံးပြုခြင်း

Toolbox တစ်ခုက **MCP endpoint**. တစ်ခုကို ထုတ်ပေးသည်။ ပုံစံနှစ်မျိုး ရှိသည်-

| အခန်းကဏ္ဍ | Endpoint | အသုံးပြုရမည့်အချိန် |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | အေးဂျင့်များကို ချိတ်ဆက်ပါ။ အမြဲတမ်း **မူလဗားရှင်းကို**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | မြှင့်တင်မတိုင်မီ သတ်မှတ်ဗားရှင်းတစ်ခုကို စမ်းသပ်ရန်။ |

> **အေးဂျင့်များကို *consumer* endpoint သို့ ချိတ်ဆက်ပါ.** ၎င်းသည် အမြဲတမ်း မူလဗားရှင်းကို ပေးဆောင်သောကြောင့်
> ဗားရှင်းအသစ်များကို မြှင့်တင်နိုင်သည် **agent ကုဒ်ပြောင်းလဲခြင်း သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်းမရှိဘဲ**.

### local agent ကို ချိတ်ဆက်ပါ

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) အသုံးပြုသည် `FoundryToolbox`, ၎င်းကို
ကြိုတင်ထုတ်ဝေမှု `agent-framework-foundry-hosting` package က ပံ့ပိုးပေးသည်။ မော်ဒယ်ဝန်ဆောင်မှုက ခေါ်ယူသည့် hosted MCP tool နှင့်မတူဘဲ
ဤ adapter သည် သင့် agent process အတွင်းတွင် လည်ပတ်သည်။ ၎င်းသည် **နှစ်မျိုးစလုံးအတွက်** ကိရိယာရှာဖွေမှုနှင့် ကိရိယာခေါ်ယူမှုတို့တွင် အထောက်အထားစိစစ်ပေးပြီး
toolbox ၏ tool တစ်ခုချင်းစီအတွက် အတည်ပြုချက်ဆက်တင်များကို Agent Framework ၏ အတည်ပြုချက်တောင်းဆိုမှုများနှင့် ချိတ်ဆက်ပေးသည်။

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ဤပြောင်းလဲနိုင်သောအချက်များကို သင့် root `.env`ထဲတွင် သတ်မှတ်ပါ။ သင့်ကိုယ်ပိုင် toolbox ၏ ယုံကြည်စိတ်ချရသော HTTPS endpoint ကို အသုံးပြုပါ-
adapter သည် ထို URL သို့ Foundry bearer token ကို ပေးပို့သည်။

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **အရင်ဆုံး အတည်ပြုပါ.** အထောက်အထားစိစစ်ပြီး MCP client တစ်ခုကို အသုံးပြု၍ **သတ်မှတ်ဗားရှင်း** endpoint ကို ခေါ်ယူကာ
> `tools/list` tool အမည်များကို စစ်ဆေးပါ။ စာရင်းရခြင်းက ရှာဖွေတွေ့ရှိမှုကိုသာ အတည်ပြုသည်၊ downstream ဝင်ရောက်ခွင့်ကို မဟုတ်ပါ။ ဗားရှင်းကို မြှင့်တင်မီ
> ဖတ်ရှုရန်သာဖြစ်သော tool ခေါ်ယူမှုကို စမ်းသပ်ပါ။

### အသုံးပြုမှုနမူနာကို လုပ်ဆောင်ခြင်း

repository root မှ

```bash
python lesson-6-toolbox/toolbox_agent.py
```

port **8096**. အတွက် ဖော်ပြထားသည့် local DevUI URL ကို ဖွင့်ပါ။
တောင်းဆိုလာပါက သင့် terminal တွင် ဖော်ပြထားသော DevUI token ကို အသုံးပြုပါ။ ၎င်းသည် ဤ local session အတွက်သာ ဖြစ်သည်။ အထက်ပါဥပမာတွင် “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” ဟု မေးပါ။ အတည်ပြုမီ tool အမည်နှင့် argument များကို ပြန်လည်စစ်ဆေးပါ။ ရှာဖွေမှု သို့မဟုတ် ခေါ်ယူမှုမှ
အောက်ပါတို့ ပြန်လာပါက `401` သို့မဟုတ် `403`toolbox ကို မည်သည့် identity က ဝင်ရောက်အသုံးပြုသည်၊ သီးခြားစီ downstream service ကို မည်သည့် connection က ဝင်ရောက်အသုံးပြုသည်ကို စစ်ဆေးပါ။
။

နမူနာချိတ်ဆက်ပုံကို **Azure မပါဘဲ**, စစ်ဆေးရန် `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
၎င်းသည် Foundry project မဟုတ်ဘဲ loopback MCP server နှင့် ဖန်တီးထားသော token ကို အသုံးပြုသည်။

---

## 5. ဗားရှင်းထိန်းချုပ်မှု - ကိရိယာပြောင်းလဲမှုများကို လုံခြုံစွာ ထုတ်ပေးခြင်း

Toolbox ဗားရှင်းထိန်းချုပ်မှုသည် ပြောင်းလဲမှုများ အကျိုးသက်ရောက်မည့်အချိန်ကို သင်ကိုယ်တိုင် ထိန်းချုပ်နိုင်စေသည်-

1. **ဖန်တီးပါ** ကိရိယာအသစ်များပါဝင်သည့် toolbox ဗားရှင်းအသစ်တစ်ခုကို။
2. **စမ်းသပ်ပါ** သတ်မှတ်ဗားရှင်း (developer) endpoint တွင် ၎င်းကို။
3. **မြှင့်တင်ပါ** ၎င်းကို `default_version` အဆင်သင့်ဖြစ်သည့်အခါ။

ညွှန်ပြထားသည့် agent တိုင်းသည် **consumer** endpoint သည် မြှင့်တင်ထားသောဗားရှင်းကို အလိုအလျောက် ရရှိသည် — **ကုဒ်
ပြောင်းလဲရန်မလို၊ ပြန်လည်ဖြန့်ချိရန်မလို**. (သင်ဖန်တီးသည့် ပထမဗားရှင်းကို အလိုအလျောက် မူလဗားရှင်းအဖြစ် မြှင့်တင်သည်။)

ဤနည်းသည် ကိရိယာစီမံအုပ်ချုပ်မှုတွင် blue/green ဖြန့်ချိမှုနှင့် တူညီသည်။ ပြောင်းလဲမှုကို သီးခြားစမ်းသပ်အတည်ပြုပြီး
ထို့နောက် consumer အားလုံးအတွက် မူလဗားရှင်းကို တစ်ပြိုင်နက် ပြောင်းလဲနိုင်သည်။

---

## 6. စီမံအုပ်ချုပ်မှု - Toolbox က ထိန်းချုပ်မှုကို မည်သို့တိုးတက်စေသနည်း

Toolbox ကို **ပုံမှန်အားဖြင့် စီမံအုပ်ချုပ်ထားသည်**. သိထားသင့်သည့် စီမံအုပ်ချုပ်မှုနည်းလမ်းများမှာ-

- **RBAC.** သတ်မှတ်ပါ **Foundry User** အခန်းကဏ္ဍကို toolbox ၏ project ပေါ်ရှိ **ဗားရှင်းများကို** စီမံသူ
  developer နှင့် OAuth စီးဆင်းမှုများအတွက် မိမိတို့၏ identity ကို proxy လုပ်ပေးသည့် **အသုံးပြုသူတစ်ဦးချင်းစီ** အတွက်။
  Prompt agent များသည် ၎င်းတို့၏ ကိုယ်ပိုင် instance identity တွင်လည်း အခန်းကဏ္ဍ သတ်မှတ်ပေးရန် လိုအပ်သည်။ Hosted agent များအတွက်
  ခေါ်ဆိုနေသည့် identity နှင့် connection ၏ အထောက်အထားစိစစ်မှု လိုအပ်ချက်များကို စစ်ဆေးပါ။ သင့် developer ခွင့်ပြုချက်များသည် runtime တွင်ပါ ဆက်လက်သက်ရောက်မည်ဟု မယူဆပါနှင့်။
  ။
- **ဗဟိုမှ အထောက်အထားစိစစ်မှု အချက်အလက်များ.** ကိရိယာ၏ အထောက်အထားစိစစ်မှု အချက်အလက်များကို Foundry **connections**, တွင် သိမ်းဆည်းထားပြီး
  agent ကုဒ် သို့မဟုတ် `.env` ဖိုင်များတွင် မထားပါ။ ပလက်ဖောင်းက ၎င်းတို့ကို ထည့်သွင်းပေးပြီး runtime တွင် token များကို သက်တမ်းတိုးပေးသည်။
- **Guardrail များ (RAI မူဝါဒ).** အမည်ပေးထားသည့် တာဝန်ယူမှုရှိသော AI မူဝါဒတစ်ခုကို toolbox ဗားရှင်းသို့ ချိတ်ဆက်ပါ။ အသုံးပြုရန်
  `policies.rai_config.rai_policy_name`။ ၎င်းသည် **toolbox အဆင့်တွင် လုပ်ဆောင်ပြီး**, မည်သည့်
  မော်ဒယ်အဆင့် content filter နှင့်မဆို သီးခြားလွတ်လပ်စွာ tool ထည့်သွင်းမှုများနှင့် ထုတ်ပေးမှုများကို စစ်ဆေးသည်။
- **MCP အတည်ပြုချက်.** `tools/list` သည် tool တစ်ခုချင်းစီ၏ မူဝါဒကို ဖော်ပြသည်။ toolbox endpoint သည် **မ**
  ပိတ်ပင်ပါ `tools/call` အတွက် `require_approval="always"`- **agent runtime** သည် ခေါ်ယူမှုတစ်ခုစီမတိုင်မီ ရပ်တန့်ပြီး
  အသုံးပြုသူ၏ ဆုံးဖြတ်ချက်ကို စောင့်ရမည်။ Adapter ၏ metadata မူဝါဒကို
  “never require” ဟု အားလုံးအတွက် အစားထိုးမသတ်မှတ်ပါနှင့်။ ကြည့်ရန် [ကိရိယာအတည်ပြုချက်ကို အတည်ပြုကျင့်သုံးခြင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **သီးသန့်ကွန်ရက်ချိတ်ဆက်မှု.** Toolbox သည် အောက်ပါအခြေအနေများရှိ လုပ်ငန်းကြီးများအတွက် virtual network ဖွဲ့စည်းပုံများကို ပံ့ပိုးပေးသည်-
  ကွန်ရက်အတွင်းတွင်သာ အသွားအလာကို ထိန်းသိမ်းထားခြင်း။
- **မြင်သာမှု.** ကိရိယာများကို ဗဟိုမှ စာရင်းပြုစုထားသောကြောင့် နောက်ဆုံးတွင် မည်သည့်အရာများ
  ရှိသည်၊ မည်သူက အသုံးပြုနေသည်ကို စာရင်းပြုစုနိုင်သည်။

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **သင်ခန်းစာ 4 ကို ပြန်လည်ပြင်ဆင်ခြင်း.** သင်ခန်းစာ 4 agent တွင် Microsoft Learn MCP tool ကို ကုဒ်အတွင်း တိုက်ရိုက်သတ်မှတ်ထားသည်။ ထိုကိရိယာကို
   toolbox တစ်ခုထဲသို့ ပြောင်းရွှေ့ပြီး `agent-tools` ကို toolbox consumer `main.py` endpoint သို့ ပြန်လည်ညွှန်ပြမည့်ပုံကို စီစဉ်ရေးဆွဲပါ။
   တွင် ဘာများ ပြောင်းလဲမည်နည်း `main.py`? ၎င်းတွင် မည်သည့်အရာများ မရှိတော့မည်နည်း။
2. **ဗားရှင်းတိုးမြှင့်မှုတစ်ခုကို စီစဉ်ခြင်း.** တိုက်ရိုက်အသုံးပြုနေသော toolbox တစ်ခုတွင် Web Search tool ထည့်ရန်လိုအပ်ပြီး ၎င်းကို agent ငါးခုက အသုံးပြုနေသည်။
   ဖန်တီးခြင်း → စမ်းသပ်ခြင်း → မြှင့်တင်ခြင်း အစဉ်ကို ဖော်ပြပြီး agent ငါးခုစလုံးကို
   ဘာကြောင့် ပြန်လည်ဖြန့်ချိရန် မလိုကြောင်း ရှင်းပြပါ။
3. **အထောက်အထားစိစစ်မှု identity များကို ရွေးချယ်ခြင်း.** OAuth အခြေပြု MCP tool ကို
   toolbox မှတစ်ဆင့် ခေါ်ယူသည့် hosted agent အတွက် မည်သည့် identity များတွင် **Foundry User** အခန်းကဏ္ဍ လိုအပ်ပြီး
4. **အကြောင်းရင်းကို ဖော်ပြပါ။.** Guardrail ထားရှိရာ
   မော်ဒယ်အဆင့် content filter နှင့် toolbox guardrail တို့၏ ကွာခြားချက်ကို ရှင်းပြပြီး toolbox guardrail ကို သီးသန့်လိုအပ်မည့် အခြေအနေတစ်ခု ဥပမာပေးပါ။

---

## ဆက်စပ်အကြောင်းအရာ - skills

Toolbox သည် **ကိရိယာများကို** (agent က ခေါ်ယူနိုင်သော အရာများ)မျှဝေပေးသည်။ Skill တစ်ခုက **skill** ကို မျှဝေပေးသည်။ ၎င်းသည် **ညွှန်ကြားချက်များနှင့်** (agent လိုက်နာရမည့် သိရှိနားလည်မှုများ၏ ဗားရှင်းထိန်းချုပ်ထားသော package ဖြစ်သည်). [သင်ခန်းစာ 14](../lesson-14-memory-and-skills/README.md) (အစမ်းသုံးအဆင့်) တွင် နှစ်ခုကို နှိုင်းယှဉ်ပြပြီး skill တစ်ခုဖန်တီးခြင်းနှင့် ဗားရှင်းထိန်းချုပ်ခြင်းကို ပြသထားသည်။

---

## အရင်းအမြစ်များ

- [Foundry တွင် toolbox တစ်ခု ဖန်တီးခြင်း၊ စမ်းသပ်ခြင်းနှင့် ဖြန့်ချိခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ကိရိယာစာရင်း — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (ကိရိယာများ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrail များ အကျဉ်းချုပ်](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code တွင် Foundry ကို စတင်အသုံးပြုခြင်း (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service အကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ Prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent များနှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းသုံးအဆင့်)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ဖြင့် ပံ့ပိုးထားသော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative နှင့် custom engine agent များကို နှိုင်းယှဉ်ပါ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ကို Foundry Agent Service နှင့် ပေါင်းစည်းခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ယခင်:** [သင်ခန်းစာ ၅ — ထုတ်လုပ်မှုပတ်ဝန်းကျင်တွင် လက်ခံထားသော Agent များ](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **နောက်တစ်ခု:** [သင်ခန်းစာ ၇ — Multi-Agent နှင့် A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->