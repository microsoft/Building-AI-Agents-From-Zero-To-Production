# راهنمای مهاجرت — Microsoft Foundry Agent Framework (ژوئیهٔ ۲۰۲۶)

این راهنما سطح SDKای را که نمونه‌های دوره در ابتدا بر اساس آن نوشته شده‌اند، نگاشت می‌کند
به بسته‌های Microsoft Agent Framework مورد استفاده برای **مهاجرت ژوئیهٔ ۲۰۲۶**. هر نگاشت و
امضای زیر در آن زمان با بررسی بسته‌های نصب‌شده تأیید شد
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **تصویری لحظه‌ای از SDK، نه مرجع API فعلی.** ریشه `requirements.txt` اکنون نسخه‌های جدیدتری از
> بسته‌ها را نسبت به این مهاجرت ثبت‌شده انتخاب می‌کند. از آن برای محیط دوره استفاده کنید و برای به‌روزرسانی فراخوانی‌های SDK، به
> مرجع [یکپارچه‌سازی فعلی Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> و [مرجع ارائه‌دهندگان مدل](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> پیش از به‌روزرسانی فراخوانی‌های SDK. نمونه‌های «قبل از»/و «بعد از» زیر، نمونه‌های تاریخی مهاجرت هستند.

برای دورهٔ فعلی، بسته‌های مؤلفه را از [requirements.txt](../../requirements.txt).
به‌ویژه، فراخوانی قدیمیِ `client.get_toolbox()` جدول زیر را منتقل نکنید:
از [مصرف‌کنندهٔ قابل‌اجرا در Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
برای منابع عامل نسخه‌بندی‌شده، به‌جای عامل‌های چارچوب محلی، نمونه‌های
[پرامپت ذخیره‌شده و هارنس مدیریت‌شده](./lesson-2-agent-development/saved-agents/README.md)
را با [زمان‌اجرای میزبانی‌شده](./lesson-4-agentdeployment/README.md).

> **چرا این موضوع اهمیت دارد:** با تغییر نام به **Microsoft Foundry**, سطح کلاینت جابه‌جا شد
> از `agent_framework.azure` (کلاس‌های قدیمیِ `AzureAI*` به) کلاس‌های **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). کلاس‌های قدیمی ابزار میزبانی‌شده در سطح بالا
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) حذف شدند؛ ابزارهای میزبانی‌شده
> اکنون ساخته می‌شوند **از کلاینت** از طریق `get_*_tool(...)` متدهای کارخانه‌ای.

---

## ۱. نگاشت واردسازی و کلاینت

| قدیمی (نمونه‌های دوره) | جدید (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` ← برمی‌گرداند `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP سمت کلاینت) | بدون تغییر — همچنان `from agent_framework import MCPStreamableHTTPTool` |

**تغییر نام پارامتر اعتبارنامه:** کلاینت‌های قدیمی می‌گرفتند `async_credential=...`;
`FoundryChatClient` می‌گیرد `credential=...`.

---

## ۲. امضاهای تأییدشده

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

## ۳. قبل از / و بعد از — یک عامل با یک ابزار MCP میزبانی‌شده

**قبل از** (`azure-learning-agent.py`):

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

**بعد از** (Microsoft Foundry):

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

## ۴. قبل از / و بعد از — جست‌وجوی فایل میزبانی‌شده (مخزن برداری)

**قبل از** (`employee-search-agent.py`):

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

**بعد از**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ۵. الگوی ناهمگام منسوخ‌شده

**قبل از** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` منسوخ شده است. ابزار میزبانی‌شده را ترجیح دهید `client.get_mcp_tool(...)`
(بدون اتصال دستی)، یا اگر ناچارید از مورد سمت کلاینت استفاده کنید `MCPStreamableHTTPTool`، آن را بپیچید
در `asyncio.run(...)` یا یک زمینهٔ `async with` زمینه.

---

## ۶. قابلیت‌های پیشرفته در زمان مهاجرت

| قابلیت | واردسازی |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **حافظهٔ Foundry** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **مشاهده‌پذیری / ارزیابی** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **زمان‌اجرای عامل میزبانی‌شده** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **نکته.** این نمونه‌ها از نظر واردسازی و امضا با بسته‌های ژوئیهٔ ۲۰۲۶ بالا تأیید شدند.
> اجرای سرتاسری همچنین به یک پروژهٔ Microsoft Foundry، یک مدل گفت‌وگوی مستقرشده
> و (برای جست‌وجوی فایل) یک مخزن برداریِ پُرشده نیاز دارد.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->