# မိုက်ခရိုဆော့ဖ် Foundry Agent Framework — ပြောင်းရွှေ့အသုံးပြုရန် လမ်းညွှန် (၂၀၂၆ ခုနှစ် ဇူလိုင်လ)

ဤလမ်းညွှန်တွင် သင်ခန်းစာနမူနာများကို မူလက ရေးသားခဲ့သည့် SDK မျက်နှာပြင်ကို
သို့ **လက်ရှိထုတ်ဝေထားသော** Microsoft Agent Framework ပက်ကေ့ဂျ်များနှင့် ကိုက်ညီအောင် ပြောင်းလဲဖော်ပြထားသည်။ Mapping တစ်ခုချင်းစီနှင့်
အောက်ပါ signature များကို ထည့်သွင်းထားသော ပက်ကေ့ဂျ်များကို စစ်ဆေးခြင်းဖြင့် အတည်ပြုထားသည်
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **ဘာကြောင့် အရေးကြီးသလဲ:** အမည်ပြောင်းလဲမှုကြောင့် **Microsoft Foundry**, ၏ client မျက်နှာပြင်သည် ရွှေ့ပြောင်းသွားပြီး
> မှ `agent_framework.azure` (ယခင် `AzureAI*` class များ) သို့ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ယခင် top-level hosted-tool class များကို
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ဖယ်ရှားလိုက်ပြီး၊ hosted
> tool များကို ယခုအခါ **client မှ** factory method များမှတစ်ဆင့် `get_*_tool(...)` ဖန်တီးသည်။

---

## ၁။ Import နှင့် client mapping

| အဟောင်း (သင်ခန်းစာနမူနာများ) | အသစ် (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ပြန်ပေးသည် `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (client ဘက်ရှိ MCP) | မပြောင်းလဲ — ယခင်အတိုင်း `from agent_framework import MCPStreamableHTTPTool` |

**Credential parameter အမည်ပြောင်းထားသည်:** ယခင် client များတွင် ရှိခဲ့သည် `async_credential=...`;
`FoundryChatClient` တွင် ရှိသည် `credential=...`.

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

## ၃။ ယခင် / နောက်ပိုင်း — hosted MCP tool ပါဝင်သည့် agent တစ်ခုတည်း

**ယခင်** (`azure-learning-agent.py`):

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

**နောက်ပိုင်း** (Microsoft Foundry):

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

## ၄။ ယခင် / နောက်ပိုင်း — hosted file search (vector store)

**ယခင်** (`employee-search-agent.py`):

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

**နောက်ပိုင်း**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ၅။ အကြံမပြုတော့သော async ပုံစံ

**ယခင်** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ကို deprecated အဖြစ် သတ်မှတ်ထားသည်။ hosted `client.get_mcp_tool(...)`
(ကို ကိုယ်တိုင်ချိတ်ဆက်ရန် မလို), သို့မဟုတ် client ဘက်ရှိကို မဖြစ်မနေ အသုံးပြုရပါက `MCPStreamableHTTPTool`, ၎င်းကို ထည့်သွင်းပါ
အတွင်း `asyncio.run(...)` သို့မဟုတ် `async with` context တစ်ခု။

---

## ၆။ ဤသင်တန်းတွင် ယခုအသုံးပြုသော အဆင့်မြင့် API များ

| လုပ်ဆောင်နိုင်မှု | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosted-agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **မှတ်ချက်.** ဤ code အပိုင်းများကို လက်ရှိပက်ကေ့ဂျ်များနှင့် ကိုက်ညီမှုရှိမရှိ import နှင့် signature များအရ အတည်ပြုထားသည်။
> အစမှအဆုံး လုပ်ဆောင်ရန်အတွက် Microsoft Foundry project တစ်ခု၊ deploy လုပ်ထားသော chat
> model တစ်ခုနှင့် (file search အတွက်) ဒေတာထည့်သွင်းထားသော vector store တစ်ခု လိုအပ်သည်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->