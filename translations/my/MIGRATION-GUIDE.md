# ရွှေ့ပြောင်းမှုလမ်းညွှန် — Microsoft Foundry Agent Framework (၂၀၂၆ ဇူလိုင်)

ဤလမ်းညွှန်တွင် သင်ခန်းစာနမူနာများကို မူလက ရေးသားခဲ့သည့် SDK အစိတ်အပိုင်းများကို
၂၀၂၆ ဇူလိုင် ရွှေ့ပြောင်းမှုအတွက် အသုံးပြုသည့် Microsoft Agent Framework ပက်ကေ့ဂျ်များသို့ **၂၀၂၆ ဇူလိုင် ရွှေ့ပြောင်းမှု**. ကိုက်ညီမှုတစ်ခုချင်းစီနှင့်
အောက်ပါ signature များကို ထိုအချိန်က ထည့်သွင်းထားသည့် ပက်ကေ့ဂျ်များကို စစ်ဆေးခြင်းဖြင့် အတည်ပြုထားသည်
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK snapshot ဖြစ်ပြီး လက်ရှိ API ကို ကိုးကားထားခြင်းမဟုတ်ပါ.** root `requirements.txt` ယခု ပိုမိုသစ်လွင်သော
> ပက်ကေ့ဂျ်ဗားရှင်းများကို ရွေးချယ်ထားသည်။ သင်တန်းပတ်ဝန်းကျင်အတွက် ၎င်းကို အသုံးပြုပြီး၊ SDK ခေါ်ဆိုမှုများကို အပ်ဒိတ်မလုပ်မီ
> အဆိုပါ [လက်ရှိ Foundry ပေါင်းစည်းမှုဆိုင်ရာ ကိုးကားချက်](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> နှင့် [မော်ဒယ်ပံ့ပိုးသူဆိုင်ရာ ကိုးကားချက်](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> ကို တိုင်ပင်ပါ။ အောက်ပါ မပြင်ဆင်မီ/ပြင်ဆင်ပြီးနောက် နမူနာများသည် ယခင်ရွှေ့ပြောင်းမှုမှတ်တမ်းများဖြစ်သည်။

လက်ရှိသင်တန်းအတွက် component ပက်ကေ့ဂျ်များကို [requirements.txt](../../requirements.txt).
အထူးသဖြင့် အောက်ပါဇယားရှိ ယခင် `client.get_toolbox()` ခေါ်ဆိုမှုကို ပြောင်းမသုံးပါနှင့်။
အစား [အသုံးပြုနိုင်သော Toolbox သုံးစွဲသူ](../../lesson-6-toolbox/toolbox_agent.py).
ဒေသတွင်း framework agent များအစား ဗားရှင်းသတ်မှတ်ထားသော agent ရင်းမြစ်များကို အသုံးပြုရန်၊ အောက်ပါတို့ကို နှိုင်းယှဉ်ကြည့်ပါ-
[သိမ်းဆည်းထားသော prompt နှင့် စီမံခန့်ခွဲထားသော harness နမူနာများ](./lesson-2-agent-development/saved-agents/README.md)
နှင့် [hosted runtime](./lesson-4-agentdeployment/README.md).

> **ဤအချက်သည် အဘယ်ကြောင့် အရေးကြီးသနည်း:** အမည်ကို **Microsoft Foundry**, ဟု ပြောင်းလဲလိုက်သည့်အခါ client အစိတ်အပိုင်းများသည်
> မှ `agent_framework.azure` (ယခင် `AzureAI*` class များ) သို့ ပြောင်းရွှေ့သွားသည် **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ယခင် အဆင့်မြင့် hosted-tool class များ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ကို ဖယ်ရှားလိုက်ပြီး hosted
> tool များကို ယခုအခါ client မှ **ဖန်တီးသည်** မှတစ်ဆင့် `get_*_tool(...)` factory method များကို အသုံးပြု၍။

---

## ၁။ Import နှင့် client ကိုက်ညီမှု

| ယခင် (သင်တန်းနမူနာများ) | အသစ် (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ပြန်ပေးသည် `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (client ဘက်ရှိ MCP) | မပြောင်းလဲပါ — ယခင်အတိုင်း `from agent_framework import MCPStreamableHTTPTool` |

**Credential ပါရာမီတာ အမည်ပြောင်းလဲခြင်း:** ယခင် client များတွင် ပါဝင်ခဲ့သည် `async_credential=...`;
`FoundryChatClient` တွင် ပါဝင်သည် `credential=...`.

---

## ၂။ အတည်ပြုထားသော signature များ

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## ၃။ မပြင်ဆင်မီ / ပြင်ဆင်ပြီးနောက် — hosted MCP tool ပါသော agent တစ်ခုတည်း

**မပြင်ဆင်မီ** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**ပြင်ဆင်ပြီးနောက်** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## ၄။ မပြင်ဆင်မီ / ပြင်ဆင်ပြီးနောက် — hosted file search (vector store)

**မပြင်ဆင်မီ** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**ပြင်ဆင်ပြီးနောက်**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ၅။ အသုံးမပြုသင့်တော့သော async ပုံစံ

**မပြင်ဆင်မီ** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` အသုံးမပြုသင့်တော့ပါ။ hosted `client.get_mcp_tool(...)`
(ကို ကိုယ်တိုင်ချိတ်ဆက်ရန် မလိုပါ), သို့မဟုတ် client ဘက်ရှိ `MCPStreamableHTTPTool`ကို မဖြစ်မနေ အသုံးပြုရပါက ၎င်းကို
အတွင်း `asyncio.run(...)` သို့မဟုတ် `async with` context တစ်ခုဖြင့် ပတ်ထားပါ။

---

## ၆။ ရွှေ့ပြောင်းချိန်က အဆင့်မြင့်လုပ်ဆောင်ချက်များ

| လုပ်ဆောင်နိုင်စွမ်း | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **စောင့်ကြည့်လေ့လာမှု / အကဲဖြတ်မှု** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosted-agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **မှတ်ချက်.** ဤနမူနာများကို အထက်ပါ ၂၀၂၆ ဇူလိုင် ပက်ကေ့ဂျ်များနှင့် နှိုင်းယှဉ်၍ import နှင့် signature များကို အတည်ပြုထားသည်။
> အစအဆုံး လုပ်ဆောင်ရန် Microsoft Foundry project တစ်ခု၊ ဖြန့်ချထားသော chat
> မော်ဒယ်တစ်ခုနှင့် (file search အတွက်) ဖြည့်သွင်းပြီးသား vector store တစ်ခု လိုအပ်သည်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->