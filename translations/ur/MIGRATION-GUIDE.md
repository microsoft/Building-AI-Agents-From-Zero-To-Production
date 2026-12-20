# مائیگریشن گائیڈ — Microsoft Foundry Agent Framework (جولائی 2026)

یہ گائیڈ SDK کی اُس سطح کو Microsoft Agent Framework کے اُن پیکیجز سے مربوط کرتی ہے جن کے خلاف کورس کے نمونے اصل میں لکھے گئے تھے
جو استعمال ہوتے ہیں **جولائی 2026 کی مائیگریشن**. اس وقت ہر مطابقت اور
ذیل کے دستخط شدہ طریقوں کی تصدیق انسٹال شدہ پیکیجز کا جائزہ لے کر کی گئی تھی
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK کا اسنیپ شاٹ، موجودہ API حوالہ نہیں.** روٹ `requirements.txt` اب نسبتاً نئے
> پیکیج ورژنز منتخب کرتا ہے، جو اس ریکارڈ شدہ مائیگریشن کے ورژنز سے مختلف ہیں۔ اسے کورس کے ماحول کے لیے استعمال کریں، اور مشورہ لیں
> اس [موجودہ Foundry انٹیگریشن کے حوالے](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> اور [ماڈل فراہم کنندہ کے حوالے](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK کالز اپ ڈیٹ کرنے سے پہلے۔ پہلے اور/بعد کے ذیل کے ٹکڑے تاریخی مائیگریشن کی مثالیں ہیں۔

موجودہ کورس کے لیے، ان اجزا کے پیکیجز انسٹال کریں جو [requirements.txt](../../requirements.txt).
خاص طور پر، پرانی `client.get_toolbox()` کال کو نیچے دی گئی جدول سے منتقل نہ کریں:
استعمال کریں [قابلِ اجرا Toolbox کلائنٹ](../../lesson-6-toolbox/toolbox_agent.py).
مقامی فریم ورک ایجنٹس کے بجائے ورژن شدہ ایجنٹ وسائل کے لیے، موازنہ کریں
[محفوظ شدہ پرامپٹ اور منظم ہارنس کی مثالوں کا](./lesson-2-agent-development/saved-agents/README.md)
کے ساتھ [میزبانی شدہ رن ٹائم](./lesson-4-agentdeployment/README.md).

> **یہ کیوں اہم ہے:** نام بدل کر **Microsoft Foundry**, کلائنٹ کی سطح منتقل ہو گئی
> سے `agent_framework.azure` (پرانی `AzureAI*` کلاسوں) کی طرف **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). پرانی اعلیٰ سطح کی میزبانی شدہ ٹول کلاسیں
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ہٹا دی گئیں؛ میزبانی شدہ
> ٹول اب بنائے جاتے ہیں **کلائنٹ کے ذریعے** کے تحت `get_*_tool(...)` فیکٹری طریقوں سے۔

---

## 1. امپورٹ اور کلائنٹ کی مطابقت

| پرانے (کورس کے نمونے) | نئے (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → واپس کرتا ہے `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (کلائنٹ سائیڈ MCP) | برقرار — اب بھی `from agent_framework import MCPStreamableHTTPTool` |

**اسناد کے پیرامیٹر کا نام بدلا گیا:** پرانے کلائنٹس میں تھا `async_credential=...`;
`FoundryChatClient` میں ہے `credential=...`.

---

## 2. تصدیق شدہ دستخط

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

## 3. پہلے / بعد — ایک واحد ایجنٹ جس میں میزبانی شدہ MCP ٹول ہے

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

## 4. پہلے / بعد — میزبانی شدہ فائل سرچ (ویکٹر اسٹور)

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

## 5. غیر تجویز کردہ async طریقۂ کار

**پہلے** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` غیر تجویز کردہ ہے۔ میزبانی شدہ کو ترجیح دیں `client.get_mcp_tool(...)`
(دستی کنکشن کے بغیر), یا اگر آپ کو کلائنٹ سائیڈ استعمال کرنا ہی ہو `MCPStreamableHTTPTool`, تو اسے لپیٹیں
میں `asyncio.run(...)` یا کسی `async with` سیاق میں۔

---

## 6. مائیگریشن کے وقت دستیاب اعلیٰ سطح کی خصوصیات

| صلاحیت | امپورٹ |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **مشاہدہ پذیری / تشخیصی جانچ** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **میزبانی شدہ ایجنٹ رن ٹائم** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **نوٹ.** اوپر کے ان ٹکڑوں کے امپورٹس اور دستخطوں کی تصدیق جولائی 2026 کے پیکیجز کے خلاف کی گئی تھی۔
> مکمل سرے سے سرے تک اجرا کے لیے مزید ایک Microsoft Foundry پروجیکٹ، تعینات شدہ چیٹ
> ماڈل، اور (فائل سرچ کے لیے) بھرا ہوا ویکٹر اسٹور درکار ہے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->