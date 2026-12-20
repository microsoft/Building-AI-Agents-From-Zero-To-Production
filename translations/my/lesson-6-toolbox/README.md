# သင်ခန်းစာ ၆: Microsoft Toolbox — Agent များအတွက် စီမံအုပ်ချုပ်မှုရှိသော ကိရိယာများ

ရေးသားသူ [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md) တွင် သင့် hosted agent ကို
သင့်အဖွဲ့အစည်းလိုအပ်သည့် သိုလှောင်မှုနှင့် စီမံအုပ်ချုပ်မှုအခြေအနေများဖြင့် ထုတ်လုပ်ရေးပတ်ဝန်းကျင်တွင် လုပ်ဆောင်နိုင်ပါပြီ။ သို့သော်
သင်ခန်းစာ ၄ မှ agent ကို ပြန်ကြည့်ပါ၊ ကိရိယာတိုင်းကို **ကုဒ်ထဲတွင် တိုက်ရိုက်သတ်မှတ်ထား** သည် — Microsoft Learn MCP URL၊ `main.py` ဖိုင်ရှာဖွေမှု vector store စသည်တို့ကို။ ၎င်းသည် agent တစ်ခုအတွက် အဆင်ပြေသည်။ သို့သော်
ဖိုင်ရှာဖွေမှု vector store စသည်တို့ကို။ ၎င်းသည် agent တစ်ခုအတွက် အဆင်ပြေသည်။ သို့သော် **မ** အဖွဲ့အစည်းတစ်ခုအနှံ့ agent နှင့် အဖွဲ့ ဒါဇင်များစွာရှိလာသည့်အခါ
ချဲ့ထွင်အသုံးပြုနိုင်ပါ။

ဤသင်ခန်းစာတွင် **Microsoft Toolbox**: ကို မိတ်ဆက်ပေးမည်။ ၎င်းသည် Foundry တွင် သင်စိတ်ကြိုက်ရွေးချယ်ထားသော
ကိရိယာအစုံ **တစ်ကြိမ်**, အလယ်ဗဟိုမှ စီမံခန့်ခွဲပြီး **ကိရိယာများကို**, ကိရိယာတစ်ခုတည်းမှတစ်ဆင့် agent မည်သည့်ခုကိုမဆို ပေးသုံးနိုင်စေသည် **တစ်ခုတည်းသော၊
စီမံအုပ်ချုပ်မှုရှိသော endpoint**. Toolbox [ဝန်ဆောင်မှုကို ယေဘုယျအသုံးပြုနိုင်ပြီ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
သီးခြားကိရိယာများနှင့် client ပေါင်းစည်းမှုများ၏ ဖြန့်ချိမှုအခြေအနေမှာ ကွဲပြားနိုင်သည်။

## သင်ယူမှုရည်မှန်းချက်များ

ဤသင်ခန်းစာပြီးဆုံးချိန်တွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်-

- Toolbox ဖြေရှင်းပေးသည့် ကိရိယာများပြန့်ကျဲနေမှု ပြဿနာကို ရှင်းပြပါ။
- Toolbox ကိရိယာများကို တည်ဆောက်ခြင်း၊ ရှာဖွေခြင်း၊ အသုံးပြုခြင်းနှင့် စီမံအုပ်ချုပ်ခြင်းတို့ကို ဖော်ပြပါ။
- **တည်ဆောက်ပါ** Foundry SDK ဖြင့် toolbox ဗားရှင်းတစ်ခုကို။
- **အသုံးပြုပါ** MCP endpoint တစ်ခုတည်းမှတစ်ဆင့် local Microsoft Agent Framework agent တစ်ခုမှ toolbox ကို။
- အသုံးချပါ **ဗားရှင်းသတ်မှတ်ခြင်းကို** agent ကုဒ်ပြောင်းလဲခြင်း သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်းမလိုဘဲ ကိရိယာပြောင်းလဲမှုများကို ထုတ်ပေးရန်။
- ကျင့်သုံးပါ **စီမံအုပ်ချုပ်မှုကို**: RBAC၊ အထောက်အထားစိစစ်မှု အချက်အလက်ထည့်သွင်းခြင်းနှင့် ကာကွယ်ရေးစည်းမျဉ်း (RAI) မူဝါဒများ။

---

## လိုအပ်ချက်များ

1. ပြီးမြောက်ထားသော [သင်ခန်းစာ ၄](../lesson-4-agentdeployment/README.md) ဖြစ်ပြီး၊ ဖြစ်နိုင်လျှင်
   [သင်ခန်းစာ ၅](../lesson-5-hosted-agents-production/README.md).
2. တစ်ခု **Microsoft Foundry** ပရောဂျက်နှင့် toolbox အရင်းအမြစ်များ ဖန်တီးစီမံရန် ခွင့်ပြုချက်။
3. **Azure CLI** တွင် အထောက်အထားစိစစ်ပြီးဖြစ်ရမည် `az login`. နမူနာသည် token ရယူရန်
   `https://ai.azure.com/.default` သင့် developer identity ကို အသုံးပြုသည်။
4. **Python 3.12+** နှင့် သင်တန်းအတွက်လိုအပ်သော dependency များ ထည့်သွင်းထားရမည် (`python -m pip install -r requirements.txt`
   repository ၏ root directory မှ).
5. မော်ဒယ် deployment (ဥပမာ `gpt-5.1`). root directory ထဲတွင် `.env`သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT`
   သင့်ပရောဂျက် endpoint အဖြစ်နှင့် `FOUNDRY_MODEL` အဖြစ် **deployment အမည်**.

---

## ၁။ ပြဿနာ- ကိရိယာများ ပြန့်ကျဲနေခြင်း

Agent တစ်ခုတည်းပင် REST API၊ MCP server၊ connector နှင့် flow များကဲ့သို့ ကိရိယာများစွာကို မှီခိုနိုင်ပြီး ၎င်းတို့တစ်ခုစီတွင်
ကိုယ်ပိုင်အထောက်အထားစိစစ်မှုနည်းလမ်းနှင့် တာဝန်ယူသည့်အဖွဲ့ ရှိသည်။ အဖွဲ့အစည်းတစ်ခုလုံးတွင် အတိုင်းအတာချဲ့ထွင်လာသည်နှင့်အမျှ-

- အဖွဲ့များသည် **တူညီသောကိရိယာများကို ပြန်လည်အကောင်အထည်ဖော်ကြသည်** သီးခြားစီ။
- **အထောက်အထားစိစစ်မှု အချက်အလက်များသည်** agent နှင့် repository များအကြား ထပ်နေသည်။
- **စီမံအုပ်ချုပ်မှုသည် တသမတ်တည်းမရှိတော့ပါ** — agent တစ်ခုစီသည် (မူဝါဒကို ကျင့်သုံးရန် သို့မဟုတ် မေ့လျော့ရန်) ကိုယ်တိုင် ဆုံးဖြတ်သည်။
- ရှိနေသော **မြင်နိုင်မှု နည်းပါးသည်** မည်သည့်ကိရိယာများ ရှိသည်၊ မည်သူအသုံးပြုနေသည်ကို သိရန်။

Developer များ အလုပ်မတိုးနိုင်တော့သည်မှာ မော်ဒယ်များ စွမ်းဆောင်ရည်မရှိသောကြောင့်မဟုတ်ဘဲ **ကိရိယာပေါင်းစည်းမှုက
အဓိကအတားအဆီးဖြစ်လာသောကြောင့်ဖြစ်သည်**.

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

လုပ်ငန်းများတွင် gateway၊ credential vault၊ မူဝါဒနှင့် observability ကဲ့သို့ အခြေခံအဆောက်အအုံများ ရှိနှင့်ပြီးဖြစ်သည်။
လိုအပ်နေခဲ့သည်မှာ ယင်းတို့ကို **ပြန်လည်အသုံးပြုနိုင်၊
ရှာဖွေတွေ့ရှိနိုင်ပြီး မူလကတည်းက စီမံအုပ်ချုပ်မှုရှိသော အရာတစ်ခုအဖြစ် ထုပ်ပိုးပေးသည့် developer အတွေ့အကြုံဖြစ်သည်**. ထိုအရာမှာ Toolbox ဖြစ်သည်။

---

## ၂။ Toolbox ဆိုသည်မှာ

Toolbox **တစ်ခု** သည် **စီမံခန့်ခွဲထားသော Foundry အရင်းအမြစ်**. ဖြစ်သည်။ သင်စိတ်ကြိုက်ရွေးချယ်ထားသော ကိရိယာအစုံကို တစ်ကြိမ်သတ်မှတ်ပြီး ၎င်းတို့ကို
Foundry တွင် အလယ်ဗဟိုမှ စီမံခန့်ခွဲကာ **MCP နှင့် ကိုက်ညီသော endpoint တစ်ခုတည်းမှတစ်ဆင့် ပေးသုံးနိုင်သည်** မည်သည့်
agent မဆို အသုံးပြုနိုင်သည်။ လုပ်ဆောင်ချိန်တွင် ပလက်ဖောင်းက **အထောက်အထားစိစစ်မှု အချက်အလက်ထည့်သွင်းခြင်း၊ token သက်တမ်းတိုးခြင်းနှင့်
လုပ်ငန်းမူဝါဒများ ကျင့်သုံးခြင်းတို့ကို ကိုင်တွယ်ပေးသည်**.

Toolbox သည် စီမံခန့်ခွဲထားသော အရင်းအမြစ်ဖြစ်သောကြောင့် ကိရိယာများကို ထည့်ခြင်း၊ ဖယ်ရှားခြင်း သို့မဟုတ် ပြင်ဆင်ခြင်းတို့ကို **မလိုဘဲ
သင့် agent ရှိ ကုဒ်ကို ပြောင်းလဲ** နိုင်သည် — agent သည် တူညီသော endpoint သို့ အမြဲချိတ်ဆက်သည်။

Toolbox [အကြောင်းအကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
တွင် ကိရိယာများနှင့် လုပ်ဆောင်ရန် နည်းလမ်းလေးမျိုးကို ဖော်ပြထားသည်-

| အဓိကလုပ်ဆောင်ချက် | ပေးစွမ်းသည့်အရာ |
|--------|-----------------|
| **တည်ဆောက်ခြင်း** | ကိရိယာများကို ရွေးချယ်၊ ချိတ်ဆက်မှုများကို ပြင်ဆင်ပြီး ဗားရှင်းတစ်ခု ထုတ်ဝေပါ။ |
| **ရှာဖွေခြင်း** | မော်ဒယ်တောင်းဆိုချက်တစ်ခုစီတွင် အဓိပ္ပာယ်ဖွင့်ဆိုချက်အားလုံးကို စာရင်းမပြုဘဲ သက်ဆိုင်ရာကိရိယာများကို ရှာဖွေရန် tool search ကို အသုံးပြုပါ။ |
| **အသုံးပြုခြင်း** | ကိရိယာများကို ရှာဖွေခေါ်ယူရန် agent တစ်ခုကို MCP နှင့်ကိုက်ညီသော endpoint တစ်ခုတည်းသို့ ချိတ်ဆက်ပါ။ |
| **စီမံအုပ်ချုပ်ခြင်း** | ဝင်ရောက်ခွင့်၊ မူဝါဒနှင့် ဗားရှင်းမြှင့်တင်မှုတို့ကို အလယ်ဗဟိုမှ စီမံခန့်ခွဲပါ။ |

အသုံးပြုနိုင်သည့် interface သည် **ဖွင့်လှစ်ထားပြီး**: MCP နှင့် ကိုက်ညီသော runtime သို့မဟုတ် client မည်သည့်တစ်ခုမဆို toolbox ကို အသုံးပြုနိုင်သည် —
Microsoft Agent Framework၊ LangGraph၊ GitHub Copilot၊ Claude Code၊ Microsoft Copilot Studio သို့မဟုတ်
စိတ်ကြိုက်ကုဒ်။

Toolbox များကို hosted agent များအတွက်သာ သတ်မှတ်ထားခြင်းမဟုတ်ဘဲ agent အမျိုးအစားအားလုံးတွင် မျှဝေအသုံးပြုနိုင်သည်။
Microsoft Copilot harness ကို အသုံးပြုသော prompt agent တစ်ခု **(အစမ်းသုံး)** သည် toolbox ကို ခေါ်ယူနိုင်သော်လည်း ၎င်း၏ကိုယ်ပိုင်
instance identity အတွက် **Foundry User** အခန်းကဏ္ဍကို ပရောဂျက်တွင် သတ်မှတ်ပေးရမည်ဖြစ်ပြီး၊ ၎င်းသည် သင့်အသုံးပြုသူအခန်းကဏ္ဍနှင့် သီးခြားဖြစ်သည်။
ထိုအခန်းကဏ္ဍကို agent ရှိပြီးမှသာ သတ်မှတ်ပါ။ ကြည့်ရန်
[harness identity လိုအပ်ချက်များ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox တွင် ပါဝင်နိုင်သော ကိရိယာအမျိုးအစားများ

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill အညွှန်းများ (အစမ်းသုံး)တို့အပြင်
**Guardrail (RAI) မူဝါဒကို** toolbox အဆင့်တွင် ကျင့်သုံးနိုင်သည်။

> **အကြံပြုချက်:** ဆင်တူသောကိရိယာများကို မော်ဒယ်က ခွဲခြားနိုင်ရန် ထူးခြားသောအမည်များနှင့် ရှင်းလင်းသောဖော်ပြချက်များကို အသုံးပြုပါ။
> ကိရိယာ၊ ဒေသ၊ မော်ဒယ်နှင့် client တစ်ခုချင်းအလိုက် ပံ့ပိုးမှုကို သိရှိရန် [toolbox လမ်းညွှန်](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ကို ကြည့်ပါ။

---

## ၃။ Toolbox တည်ဆောက်ခြင်း

သင်တန်း၏ `azure-ai-projects` package ဖြင့် `project.toolboxes.create_version` နှင့်
toolbox အတွက် သီးသန့် tool class ကို အသုံးပြုပါ။ အောက်ပါဥပမာသည် ဖတ်ရန်သာဖြစ်သော
Microsoft Learn စာရွက်စာတမ်းရှာဖွေမှု **ပါဝင်သည့် ဗားရှင်းတစ်ခုကို ထုတ်ဝေသည်။ ၎င်းကို လုပ်ဆောင်ခြင်းသည် သင့် Foundry ပရောဂျက်သို့ ရေးသားသည်။**. ရှိပြီးသား
toolbox တစ်ခုရှိပါက ဤအဆင့်ကို ကျော်ပြီး ၎င်း၏ consumer endpoint ကို အသုံးပြုပါ။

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

အများသုံး Learn MCP server သည် အောက်ခံဝန်ဆောင်မှုသို့ အထောက်အထားစိစစ်မှု မလိုအပ်ပါ။ ကာကွယ်ထားသော server အတွက်
Foundry **ချိတ်ဆက်မှုတစ်ခုကို ပြင်ဆင်သတ်မှတ်ပြီး** ၎င်းကို ရည်ညွှန်းပါ `project_connection_id`; သင့် agent ထဲတွင် API
key ကို မထည့်ပါနှင့်။ REST API ကို အသုံးပြုပြီး toolbox များကိုလည်း စီမံနိုင်သည်၊ `azd`, သို့မဟုတ် Foundry Toolkit ကို အသုံးပြုပါ။

---

## ၄။ သင့် agent မှ toolbox ကို အသုံးပြုခြင်း

Toolbox သည် **MCP endpoint**. တစ်ခုကို ပေးသည်။ ပုံစံနှစ်မျိုးရှိသည်-

| အခန်းကဏ္ဍ | Endpoint | အသုံးပြုရမည့်အချိန် |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agent များကို ချိတ်ဆက်ပါ။ အမြဲတမ်း **မူလဗားရှင်း**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | မြှင့်တင်မည့်အစား သီးခြားဗားရှင်းကို စမ်းသပ်ပါ။ |

> **Agent များကို *consumer* endpoint သို့ ချိတ်ဆက်ပါ.** ၎င်းသည် မူလဗားရှင်းကို အမြဲပေးသောကြောင့်
> ဗားရှင်းအသစ်များကို မြှင့်တင်နိုင်သည် **agent ကုဒ်ကို မပြောင်းလဲဘဲ သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်းမပြုဘဲ**.

### local agent ကို ချိတ်ဆက်ခြင်း

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) သည် `FoundryToolbox`ကို အသုံးပြုပြီး၊ ၎င်းကို
ကြိုတင်ဖြန့်ချိမှု `agent-framework-foundry-hosting` package က ပံ့ပိုးထားသည်။ မော်ဒယ်ဝန်ဆောင်မှုက ခေါ်ယူသည့် hosted MCP tool နှင့် မတူဘဲ
ဤ adapter သည် သင့် agent process အတွင်း လုပ်ဆောင်သည်။ ၎င်းသည် **ကိရိယာရှာဖွေမှုနှင့် ကိရိယာခေါ်ယူမှု နှစ်ခုစလုံးကို** အထောက်အထားစိစစ်ပေးပြီး
tool တစ်ခုချင်းစီအတွက် toolbox ၏ ခွင့်ပြုချက်ဆက်တင်များကို Agent Framework ၏ ခွင့်ပြုချက်တောင်းခံမှုများအဖြစ် ပြောင်းလဲပေးသည်။

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

သင့် root directory တွင် ဤ variable များကို သတ်မှတ်ပါ `.env`. သင့်ကိုယ်ပိုင် toolbox ၏ ယုံကြည်စိတ်ချရသော HTTPS endpoint ကို အသုံးပြုပါ-
adapter သည် ထို URL သို့ Foundry bearer token ပေးပို့သည်။

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **အရင်ဆုံး စစ်ဆေးပါ.** အထောက်အထားစိစစ်ထားသော MCP client ကို အသုံးပြုပြီး **ဗားရှင်းသီးသန့်** endpoint နှင့်
> `tools/list` တို့ဖြင့် tool အမည်များကို စစ်ဆေးပါ။ စာရင်းပြသခြင်းက ရှာဖွေတွေ့ရှိမှုကိုသာ သက်သေပြသည်၊ အောက်ခံဝန်ဆောင်မှုသို့ ဝင်ရောက်ခွင့်ကို မပြပါ။ ဗားရှင်းကို မြှင့်တင်မီ
> ဖတ်ရန်သာဖြစ်သော tool တစ်ခုကို ခေါ်ယူစမ်းသပ်ပါ။

### အသုံးပြုမှုနမူနာကို လုပ်ဆောင်ပါ

repository ၏ root directory မှ-

```bash
python lesson-6-toolbox/toolbox_agent.py
```

port **8096**. အတွက် ပြသထားသော local DevUI URL ကို ဖွင့်ပါ။
သတိပေးလာပါက သင့် terminal တွင် ပြသထားသည့် DevUI token ကို အသုံးပြုပါ။ ၎င်းသည် ဤ local session အတွက်သာ ဖြစ်သည်။ အထက်ပါဥပမာအတွက် “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” ဟု မေးပါ။ ရှာဖွေမှုကို
အတည်ပြုမီ tool အမည်နှင့် အကြောင်းပြချက်များကို စစ်ဆေးပါ။ ရှာဖွေတွေ့ရှိမှု သို့မဟုတ် ခေါ်ယူမှုမှ `401` သို့မဟုတ် `403`ပြန်လာပါက မည်သည့် identity က
toolbox ကို ဝင်ရောက်အသုံးပြုသည်၊ ထို့အပြင် မည်သည့် connection က ၎င်း၏အောက်ခံဝန်ဆောင်မှုကို အသုံးပြုသည်ကို သီးခြားစီ စစ်ဆေးပါ။

နမူနာချိတ်ဆက်မှုများကို **Azure မပါဘဲ**, စစ်ဆေးရန် `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Foundry ပရောဂျက်အစား loopback MCP server နှင့် စမ်းသပ် token ကို အသုံးပြုပါ။

---

## ၅။ ဗားရှင်းသတ်မှတ်ခြင်း- ကိရိယာပြောင်းလဲမှုများကို လုံခြုံစွာ ထုတ်ပေးခြင်း

Toolbox ဗားရှင်းသတ်မှတ်မှုက ပြောင်းလဲမှုများ အကျိုးသက်ရောက်မည့်အချိန်ကို တိတိကျကျ ထိန်းချုပ်နိုင်စေသည်-

1. **ဖန်တီးပါ** ပြင်ဆင်ထားသော ကိရိယာအစုံပါဝင်သည့် toolbox ဗားရှင်းအသစ်တစ်ခုကို။
2. **စမ်းသပ်ပါ** ၎င်းကို ဗားရှင်းသီးသန့် (developer) endpoint တွင်။
3. **မြှင့်တင်ပါ** အဆင်သင့်ဖြစ်သည့်အခါ ၎င်းကို `default_version` သို့။

အဆိုပါ **consumer** endpoint ကို ချိတ်ဆက်ထားသည့် agent အားလုံးသည် မြှင့်တင်ထားသောဗားရှင်းကို အလိုအလျောက်ရရှိသည် — **ကုဒ်
ပြောင်းလဲရန်မလို၊ ပြန်လည်ဖြန့်ချိရန်မလို**. (သင်ဖန်တီးသည့် ပထမဆုံးဗားရှင်းကို မူလဗားရှင်းအဖြစ် အလိုအလျောက်မြှင့်တင်သည်။)

ဤနည်းသည် tool စီမံအုပ်ချုပ်မှုအတွက် blue/green ဖြန့်ချိမှုနှင့် တူညီသည်- ပြောင်းလဲမှုကို သီးခြားစမ်းသပ်ပြီး
ထို့နောက် consumer အားလုံးအတွက် မူလဗားရှင်းကို တစ်ပြိုင်နက် ပြောင်းလဲလိုက်သည်။

---

## ၆။ စီမံအုပ်ချုပ်မှု- Toolbox က ထိန်းချုပ်မှုကို မည်သို့တိုးတက်စေသနည်း

Toolbox သည် **အစကတည်းက စီမံအုပ်ချုပ်မှုရှိသည်**. သိထားသင့်သော စီမံအုပ်ချုပ်ရေး ထိန်းချုပ်မှုများမှာ-

- **RBAC.** toolbox ၏ ပရောဂျက်တွင် **Foundry User** အခန်းကဏ္ဍကို ဗားရှင်းများကို **စီမံခန့်ခွဲသူ** နှင့် OAuth လုပ်ငန်းစဉ်များတွင် မိမိ၏ identity ကို proxy လုပ်ပေးသည့်
  အသုံးပြုသူတစ်ဦးချင်းစီ **တို့အား သတ်မှတ်ပေးပါ။** တို့၏ identity ကို proxy လုပ်ပေးသည်။
  Prompt agent များအတွက်လည်း ၎င်းတို့၏ ကိုယ်ပိုင် instance identity တွင် အခန်းကဏ္ဍ သတ်မှတ်ပေးရန် လိုအပ်သည်။ Hosted agent များအတွက်
  ခေါ်ဆိုသူ၏ identity နှင့် connection ၏ အထောက်အထားစိစစ်မှု လိုအပ်ချက်များကို စစ်ဆေးပါ၊ သင့် developer ခွင့်ပြုချက်များ runtime သို့ ဆက်လက်ပါလာသည်ဟု မယူဆပါနှင့်။
  သင့် developer ခွင့်ပြုချက်များကို runtime တွင် ဆက်သုံးနိုင်သည်ဟု မယူဆပါနှင့်။
- **အထောက်အထားစိစစ်မှု အချက်အလက်များကို ဗဟိုမှ စီမံခြင်း.** ကိရိယာ၏ အထောက်အထားစိစစ်မှု အချက်အလက်များကို Foundry **connection များတွင် သိမ်းဆည်းပြီး**, agent ကုဒ်တွင် မထားပါ
  သို့မဟုတ် `.env` ဖိုင်များတွင် မထားပါ။ ပလက်ဖောင်းက ၎င်းတို့ကို ထည့်သွင်းပေးပြီး runtime တွင် token များကို သက်တမ်းတိုးပေးသည်။
- **Guardrail များ (RAI မူဝါဒ).** အမည်ပေးထားသော တာဝန်ယူမှုရှိသော AI မူဝါဒတစ်ခုကို toolbox ဗားရှင်းတွင်
  `policies.rai_config.rai_policy_name`မှတစ်ဆင့် ချိတ်ဆက်ပါ။ ၎င်းသည် **toolbox အဆင့်တွင်**, မည်သည့်
  မော်ဒယ်အဆင့် content filter နှင့်မဆို သီးခြားစီ လုပ်ဆောင်ပြီး tool ၏ အဝင်နှင့် အထွက်များကို စစ်ဆေးသည်။
- **MCP ခွင့်ပြုချက်.** `tools/list` သည် tool တစ်ခုချင်းစီ၏ မူဝါဒကို ဖော်ပြသည်။ Toolbox endpoint သည် **မ**
  ပိတ်ပင်ပါ `tools/call` အတွက် `require_approval="always"`: **agent runtime** သည် ခေါ်ယူမှုတစ်ခုစီမတိုင်မီ ရပ်ပြီး
  အသုံးပြုသူ၏ ဆုံးဖြတ်ချက်ကို စောင့်ရမည်။ Adapter ၏ metadata မူဝါဒကို “ဘယ်တော့မှ မလိုအပ်” ဟူသော အထွေထွေသတ်မှတ်ချက်ဖြင့် မလွှမ်းမိုးပါနှင့်။ ကြည့်ရန်
  အထွေထွေသတ်မှတ်ချက်ကို မသုံးပါနှင့်။ ကြည့်ရန် [ကိရိယာခွင့်ပြုချက်ကို ကျင့်သုံးခြင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **သီးသန့်ကွန်ရက်ချိတ်ဆက်မှု.** Toolbox သည် လုပ်ငန်းများအတွက် virtual network ဖွဲ့စည်းမှုများကို ပံ့ပိုးပေးသည်။ ၎င်းတို့သည်
  ကွန်ရက်အတွင်း၌သာ အသွားအလာကို ထိန်းထားနိုင်သည်။
- **မြင်နိုင်မှု.** ကိရိယာများကို ဗဟိုမှ စာရင်းပြုစုထားသောကြောင့် မည်သည့်အရာများ
  ရှိနေပြီး မည်သူတို့က အသုံးပြုနေသည်ကို နောက်ဆုံးတွင် စာရင်းပြုစုနိုင်သည်။

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **သင်ခန်းစာ ၄ ကို ပြန်လည်ဖွဲ့စည်းပါ.** သင်ခန်းစာ ၄ မှ agent သည် Microsoft Learn MCP tool ကို ကုဒ်ထဲတွင် တိုက်ရိုက်သတ်မှတ်ထားသည်။ ထိုကိရိယာကို
   toolbox ထဲသို့ ရွှေ့ပြီး `agent-tools` ကို toolbox consumer `main.py` endpoint သို့ ပြန်ညွှန်းမည်ဆိုပါက မည်သို့လုပ်မည်ကို အကြမ်းဖျဉ်းရေးပါ။ မည်သည့်အရာများ ပြောင်းလဲမည်
   မည်သည့်အရာများ `main.py`မရှိတော့မည်နည်း။
2. **ဗားရှင်းတိုးမြှင့်မှုကို ဒီဇိုင်းဆွဲပါ.** တိုက်ရိုက်အသုံးပြုနေပြီး agent ငါးခုက သုံးနေသော toolbox တစ်ခုတွင် Web Search tool ထည့်ရန် လိုအပ်သည်။
   ဖန်တီး → စမ်းသပ် → မြှင့်တင် အဆင့်များကို ဖော်ပြပြီး agent ငါးခုလုံးကို
   အဘယ်ကြောင့် ပြန်လည်ဖြန့်ချိရန် မလိုကြောင်း ရှင်းပြပါ။
3. **အထောက်အထားစိစစ်မှု identity များကို ရွေးချယ်ပါ.** OAuth အခြေပြု MCP tool ကို
   toolbox မှတစ်ဆင့် ခေါ်ယူသော hosted agent အတွက် မည်သည့် identity များတွင် **Foundry User** အခန်းကဏ္ဍ လိုအပ်ပြီး အဘယ်ကြောင့်ဆိုသည်ကို စာရင်းပြုစုပါ။
4. **ကာကွယ်ရေးစည်းမျဉ်း ထားရှိသည့်နေရာ.** မော်ဒယ်အဆင့် content filter နှင့်
   toolbox guardrail တို့၏ ကွာခြားချက်ကို ရှင်းပြပြီး toolbox guardrail ကို အထူးလိုအပ်သည့် အခြေအနေတစ်ခုကို ဥပမာပေးပါ။

---

## ဆက်စပ်အကြောင်းအရာ- skills

Toolbox သည် **ကိရိယာများကို** (agent က ခေါ်ယူအသုံးပြုနိုင်သည့် အရာများကို)မျှဝေပေးသည်။ **Skill** သည် **ညွှန်ကြားချက်များကို** (agent လိုက်နာသည့် အသိပညာအစုံအလင်၏ ဗားရှင်းသတ်မှတ်ထားသော package အဖြစ် မျှဝေပေးသည်). [သင်ခန်းစာ ၁၄](../lesson-14-memory-and-skills/README.md) (အစမ်းသုံး) တွင် ၎င်းတို့နှစ်ခုကို နှိုင်းယှဉ်ပြပြီး skill တစ်ခု ဖန်တီးခြင်းနှင့် ဗားရှင်းသတ်မှတ်ခြင်းကို ပြသထားသည်။

---

## အရင်းအမြစ်များ

- [Foundry တွင် toolbox ဖန်တီးခြင်း၊ စမ်းသပ်ခြင်းနှင့် ဖြန့်ချိခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ကိရိယာစာရင်း — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (ကိရိယာများ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrails အကြောင်းအကျဉ်းချုပ်](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code တွင် Foundry ကို စတင်အသုံးပြုခြင်း (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service အကြောင်းအကျဉ်းချုပ်](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry တွင် Prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent များနှင့်အတူ Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းသုံး)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ဖြင့် စွမ်းအားမြှင့်ထားသော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative နှင့် custom engine agent များကို နှိုင်းယှဉ်ရန်](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ကို Foundry Agent Service နှင့် ပေါင်းစည်းခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ယခင်:** [သင်ခန်းစာ ၅ — ထုတ်လုပ်မှုပတ်ဝန်းကျင်တွင် လက်ခံဆောင်ရွက်ထားသော Agent များ](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **နောက်တစ်ခု:** [သင်ခန်းစာ ၇ — Multi-Agent နှင့် A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->