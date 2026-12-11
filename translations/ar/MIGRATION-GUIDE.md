# دليل الترحيل — إطار عمل الوكلاء Microsoft Foundry (يوليو 2026)

يوضح هذا الدليل واجهة SDK التي كُتبت أمثلة الدورة في الأصل للتعامل معها
ونقلها إلى حزم Microsoft Agent Framework المستخدمة في **ترحيل يوليو 2026**. جرى التحقق من كل مواءمة وكل
توقيع أدناه آنذاك عن طريق فحص الحزم المثبّتة
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **لقطة من SDK، وليست مرجعًا حاليًا لواجهة API.** يحدد الملف الجذر `requirements.txt` الآن إصدارات أحدث من
> الحزم مما ورد في هذا الترحيل المسجّل. استخدمه لبيئة الدورة، وراجع
> الـ [مرجع تكامل Foundry الحالي](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> و [مرجع موفّر النماذج](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> قبل تحديث استدعاءات SDK. أمثلة ما قبل/وبعد أدناه أمثلة تاريخية للترحيل.

للدورة الحالية، ثبّت حزم المكونات الواردة في [requirements.txt](../../requirements.txt).
وعلى وجه الخصوص، لا تنقل `client.get_toolbox()` الاستدعاء القديم من الجدول أدناه:
استخدم [مستهلك Toolbox القابل للتشغيل](../../lesson-6-toolbox/toolbox_agent.py).
بالنسبة إلى موارد الوكلاء ذات الإصدارات بدلًا من وكلاء إطار العمل المحليين، قارن
[أمثلة المطالبات المحفوظة وبيئة التنفيذ المُدارة](./lesson-2-agent-development/saved-agents/README.md)
بـ [بيئة التشغيل المستضافة](./lesson-4-agentdeployment/README.md).

> **لماذا يهم ذلك:** مع تغيير العلامة التجارية إلى **Microsoft Foundry**, انتقلت واجهة العميل
> من `agent_framework.azure` (القديمة `AzureAI*` الفئات) إلى **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). وقد أزيلت الفئات القديمة للأدوات المستضافة على المستوى الأعلى
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ؛ وأصبحت الأدوات المستضافة
> تُنشأ الآن **من العميل** عبر `get_*_tool(...)` أساليب المصنع.

---

## 1. مواءمة الاستيراد والعميل

| القديم (أمثلة الدورة) | الجديد (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → يعيد `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP من جهة العميل) | دون تغيير — لا يزال `from agent_framework import MCPStreamableHTTPTool` |

**تغيير اسم معلمة بيانات الاعتماد:** كانت العملاء القديمة تقبل `async_credential=...`;
`FoundryChatClient` يقبل `credential=...`.

---

## 2. التواقيع التي جرى التحقق منها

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

## 3. قبل / وبعد — وكيل واحد مع أداة MCP مستضافة

**قبل** (`azure-learning-agent.py`):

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

## 4. قبل / وبعد — البحث عن الملفات المستضافة (مخزن المتجهات)

**قبل** (`employee-search-agent.py`):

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

## 5. نمط غير متزامن مهمل

**قبل** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` مهمل. يُفضّل استخدام المستضاف `client.get_mcp_tool(...)`
(دون اتصال يدوي)، أو إذا اضطررت إلى استخدام ما هو من جهة العميل `MCPStreamableHTTPTool`، فغلّفه
داخل `asyncio.run(...)` أو `async with` سياق.

---

## 6. الواجهات المتقدمة وقت الترحيل

| الإمكانية | الاستيراد |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **ذاكرة Foundry** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **قابلية الملاحظة / التقييم** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **بيئة تشغيل الوكيل المستضاف** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ملاحظة.** جرى التحقق من صحة الاستيرادات والتواقيع في هذه المقتطفات بمقارنتها بحزم يوليو 2026 المذكورة أعلاه.
> يتطلب التنفيذ من البداية إلى النهاية أيضًا مشروع Microsoft Foundry ونموذج محادثة منشورًا
> و (للبحث عن الملفات) مخزن متجهات مملوءًا.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->