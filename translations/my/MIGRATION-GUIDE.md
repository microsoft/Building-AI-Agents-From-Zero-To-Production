# ရွှေ့ပြောင်းအသုံးပြုမှု လမ်းညွှန် — Microsoft Foundry Agent Framework (၂၀၂၆ ခုနှစ် ဇူလိုင်လ)

ဤလမ်းညွှန်တွင် သင်ခန်းစာနမူနာများကို မူလက ရေးသားခဲ့သည့် SDK မျက်နှာပြင်ကို
၂၀၂၆ ခုနှစ် ဇူလိုင်လ ရွှေ့ပြောင်းမှုအတွက် အသုံးပြုသော Microsoft Agent Framework ပက်ကေ့ဂျ်များသို့ **ရွှေ့ပြောင်းခြင်း**. အောက်ပါ မြေပုံညွှန်းချက်တိုင်းနှင့်
signature များကို ထိုအချိန်က ထည့်သွင်းထားသော ပက်ကေ့ဂျ်များကို စစ်ဆေးခြင်းဖြင့် အတည်ပြုထားသည်
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **လက်ရှိ API ကိုးကားစာတမ်းမဟုတ်ဘဲ SDK အခြေအနေမှတ်တမ်းတစ်ခုဖြစ်သည်.** root `requirements.txt` ယခုအခါ ပိုမိုသစ်လွင်သော
> ဤမှတ်တမ်းတင်ထားသော ရွှေ့ပြောင်းမှုထက် ပက်ကေ့ဂျ်ဗားရှင်းများကို ရွေးချယ်ထားသည်။ သင်တန်းပတ်ဝန်းကျင်အတွက် ၎င်းကို အသုံးပြုပြီး၊ တိုင်ပင်ရန်
> အောက်ပါ [လက်ရှိ Foundry ပေါင်းစည်းမှု ကိုးကားစာတမ်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> နှင့် [မော်ဒယ်ပံ့ပိုးသူ ကိုးကားစာတမ်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK ခေါ်ဆိုမှုများကို အပ်ဒိတ်မလုပ်မီ။ အောက်ပါ မတိုင်မီ/ပြီးနောက် နမူနာများသည် ယခင်ရွှေ့ပြောင်းမှု နမူနာများဖြစ်သည်။

လက်ရှိသင်တန်းအတွက် component ပက်ကေ့ဂျ်များကို [requirements.txt](../../requirements.txt).
အထူးသဖြင့် အောက်ပါဇယားရှိ ရှေးဟောင်း `client.get_toolbox()` ခေါ်ဆိုမှုကို မပြောင်းရွှေ့ပါနှင့်။
အစား [အလုပ်လုပ်နိုင်သော Toolbox consumer ကို](../../lesson-6-toolbox/toolbox_agent.py).
ဒေသတွင်း framework agent များအစား ဗားရှင်းသတ်မှတ်ထားသော agent အရင်းအမြစ်များအတွက်၊ အောက်ပါတို့ကို နှိုင်းယှဉ်ပါ
[သိမ်းဆည်းထားသော prompt နှင့် စီမံခန့်ခွဲထားသော harness နမူနာများ](./lesson-2-agent-development/saved-agents/README.md)
နှင့် [hosted runtime](./lesson-4-agentdeployment/README.md).

> **ဤအချက်သည် အဘယ်ကြောင့် အရေးကြီးသနည်း:** အမည်ပြောင်းလဲမှုနှင့်အတူ **Microsoft Foundry**, client မျက်နှာပြင်သည် ပြောင်းရွှေ့သွားသည်
> မှ `agent_framework.azure` (ယခင် `AzureAI*` class များ) သို့ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ယခင် top-level hosted-tool class များ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ကို ဖယ်ရှားခဲ့ပြီး hosted
> tool များကို ယခုအခါ ဖန်တီးသည် **client မှ** အသုံးပြု၍ `get_*_tool(...)` factory method များဖြင့်။

---

## ၁။ Import နှင့် client အစားထိုးမှု

| အဟောင်း (သင်တန်းနမူနာများ) | အသစ် (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ပြန်ပေးသည် `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (client ဘက်ရှိ MCP) | မပြောင်းလဲ — ယခင်အတိုင်း `from agent_framework import MCPStreamableHTTPTool` |

**Credential parameter အမည်ပြောင်းထားသည်:** ယခင် client များက လက်ခံခဲ့သည် `async_credential=...`;
`FoundryChatClient` လက်ခံသည် `credential=...`.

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

## ၃။ မတိုင်မီ / ပြီးနောက် — hosted MCP tool ပါသော agent တစ်ခု

**မတိုင်မီ** (`azure-learning-agent.py`):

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

**ပြီးနောက်** (Microsoft Foundry):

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

## ၄။ မတိုင်မီ / ပြီးနောက် — hosted file search (vector store)

**မတိုင်မီ** (`employee-search-agent.py`):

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

**ပြီးနောက်**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ၅။ အသုံးမပြုရန် သတ်မှတ်ထားသော async ပုံစံ

**မတိုင်မီ** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ကို အသုံးမပြုရန် သတ်မှတ်ထားသည်။ hosted ကို ဦးစားပေးပါ `client.get_mcp_tool(...)`
((ကိုယ်တိုင် connect လုပ်ရန်မလို)), သို့မဟုတ် client ဘက်ရှိကို မဖြစ်မနေ အသုံးပြုရပါက `MCPStreamableHTTPTool`, ၎င်းကို ထုပ်ပိုးပါ
အတွင်း `asyncio.run(...)` သို့မဟုတ် `async with` context တစ်ခု။

---

## ၆။ ရွှေ့ပြောင်းစဉ်က အဆင့်မြင့် လုပ်ဆောင်ချက်များ

| စွမ်းဆောင်ရည် | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / အကဲဖြတ်ခြင်း** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosted-agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **မှတ်ချက်.** ဤနမူနာများကို အထက်ပါ ၂၀၂၆ ခုနှစ် ဇူလိုင်လ ပက်ကေ့ဂျ်များနှင့် ကိုက်ညီကြောင်း import နှင့် signature များကို စစ်ဆေးအတည်ပြုထားသည်။
> အစမှအဆုံး အကောင်အထည်ဖော်ရန် Microsoft Foundry ပရောဂျက်တစ်ခု၊ အသုံးပြုရန် ဖြန့်ချိထားသော chat
> မော်ဒယ်တစ်ခုနှင့် (file search အတွက်) အချက်အလက်ဖြည့်သွင်းထားသော vector store တစ်ခု လိုအပ်သည်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->