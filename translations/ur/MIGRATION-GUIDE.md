# مائیگریشن گائیڈ — Microsoft Foundry Agent Framework (جولائی 2026)

یہ گائیڈ SDK کے اُس انٹرفیس کی نقشہ بندی کرتی ہے جس کے لیے کورس کے نمونے اصل میں لکھے گئے تھے
Microsoft Agent Framework کے اُن پیکیجز کی طرف جو استعمال کیے گئے **جولائی 2026 کی مائیگریشن کے لیے**. ہر نقشہ بندی اور
ذیل کے سگنیچر کی اُس وقت انسٹال شدہ پیکیجز کا جائزہ لے کر تصدیق کی گئی تھی
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK کا اسنیپ شاٹ، موجودہ API حوالہ نہیں.** روٹ `requirements.txt` اب زیادہ نئے
> پیکیج ورژنز منتخب کرتا ہے، جو اس ریکارڈ شدہ مائیگریشن کے بعد کے ہیں۔ اسے کورس کے ماحول کے لیے استعمال کریں، اور SDK کالز اپ ڈیٹ کرنے سے پہلے
> موجودہ [Foundry انٹیگریشن کا حوالہ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> اور [ماڈل فراہم کنندہ کا حوالہ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK کالز اپ ڈیٹ کرنے سے پہلے۔ نیچے دیے گئے پہلے/بعد کے اسنیپٹس تاریخی مائیگریشن کی مثالیں ہیں۔

موجودہ کورس کے لیے، درج ذیل میں اجزا کے پیکیجز انسٹال کریں [requirements.txt](../../requirements.txt).
خاص طور پر، نیچے دیے گئے جدول میں موجود پرانی `client.get_toolbox()` کال کو منتقل نہ کریں:
اس کے بجائے استعمال کریں [چلانے کے قابل Toolbox صارف](../../lesson-6-toolbox/toolbox_agent.py).
مقامی فریم ورک ایجنٹس کے بجائے ورژن شدہ ایجنٹ وسائل کے لیے، موازنہ کریں
[محفوظ کردہ پرامپٹ اور منظم harness کی مثالوں](./lesson-2-agent-development/saved-agents/README.md)
کا [میزبان رن ٹائم سے](./lesson-4-agentdeployment/README.md).

> **یہ کیوں اہم ہے:** نام کی تبدیلی کے ساتھ **Microsoft Foundry**, کلائنٹ کا انٹرفیس منتقل ہو گیا
> سے `agent_framework.azure` (پرانی `AzureAI*` کلاسز) کی طرف **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)۔ پرانی اعلیٰ سطح کی میزبان ٹول کلاسز
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ہٹا دی گئیں؛ میزبان
> ٹولز اب بنائے جاتے ہیں **کلائنٹ سے** کے ذریعے `get_*_tool(...)` فیکٹری طریقوں سے۔

---

## ۱۔ امپورٹ اور کلائنٹ کی نقشہ بندی

| پرانا (کورس کے نمونے) | نیا (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → واپس کرتا ہے `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (کلائنٹ سائیڈ MCP) | بغیر تبدیلی — اب بھی `from agent_framework import MCPStreamableHTTPTool` |

**کریڈینشل پیرامیٹر کا نام بدل دیا گیا:** پرانے کلائنٹس یہ لیتے تھے `async_credential=...`;
`FoundryChatClient` لیتا ہے `credential=...`.

---

## ۲۔ تصدیق شدہ سگنیچر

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

## ۳۔ پہلے / بعد — میزبان MCP ٹول والا ایک ایجنٹ

**پہلے** (`azure-learning-agent.py`):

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

**بعد** (Microsoft Foundry):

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

## ۴۔ پہلے / بعد — میزبان فائل سرچ (ویکٹر اسٹور)

**پہلے** (`employee-search-agent.py`):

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

**بعد**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ۵۔ غیر تجویز کردہ غیر ہم وقتی پیٹرن

**پہلے** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` غیر تجویز کردہ ہے۔ میزبان `client.get_mcp_tool(...)`
(دستی کنکشن کے بغیر)، یا اگر آپ کو کلائنٹ سائیڈ استعمال کرنا ہی ہو `MCPStreamableHTTPTool`، تو اسے لپیٹیں
میں `asyncio.run(...)` یا ایک `async with` کانٹیکسٹ۔

---

## ۶۔ مائیگریشن کے وقت کے ایڈوانسڈ انٹرفیس

| صلاحیت | امپورٹ |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **آبزرویبیلٹی / ایوال** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **میزبان ایجنٹ رن ٹائم** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **نوٹ.** مندرجہ بالا پیکیجز کے مقابلے میں ان اسنیپٹس کے امپورٹس اور سگنیچرز کی تصدیق کی گئی تھی۔
> مکمل آغاز سے اختتام تک عمل کے لیے Microsoft Foundry پروجیکٹ، تعینات شدہ چیٹ
> ماڈل، اور (فائل سرچ کے لیے) ڈیٹا سے بھرا ہوا ویکٹر اسٹور بھی درکار ہے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->