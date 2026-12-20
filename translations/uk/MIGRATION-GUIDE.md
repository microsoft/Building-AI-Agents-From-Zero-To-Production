# Посібник із міграції — Microsoft Foundry Agent Framework (липень 2026 року)

У цьому посібнику зіставлено поверхню SDK, на яку спиралися початкові приклади курсу,
з пакетами Microsoft Agent Framework, що використовуються для **міграції в липні 2026 року**. Кожне зіставлення та
сигнатуру нижче було перевірено тоді шляхом інтроспекції встановлених пакетів
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **знімок SDK, а не актуальна довідка API.** Кореневий проєкт `requirements.txt` тепер вибирає новіші
> версії пакетів, ніж у цьому зафіксованому описі міграції. Використовуйте його для середовища курсу та звертайтеся до
> актуальної [довідки з інтеграції Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> і [довідки з постачальників моделей](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> приклади до/після нижче — це історичні приклади міграції.

Для поточного курсу встановіть пакети компонентів із [requirements.txt](../../requirements.txt).
Зокрема, не переносьте старий `client.get_toolbox()` виклик із таблиці нижче:
скористайтеся [прикладом споживача Toolbox, який можна запустити](../../lesson-6-toolbox/toolbox_agent.py).
Для версіонованих ресурсів агентів, а не локальних агентів фреймворку, порівняйте
[приклади зі збереженим промптом і керованим середовищем](./lesson-2-agent-development/saved-agents/README.md)
із [розміщеним середовищем виконання](./lesson-4-agentdeployment/README.md).

> **Чому це важливо:** зі зміною бренду на **Microsoft Foundry**, поверхня клієнта змінилася
> з `agent_framework.azure` (старих `AzureAI*` класів) на **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Старі класи розміщених інструментів верхнього рівня
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) було вилучено; розміщені
> інструменти тепер створюються **у клієнта** за допомогою `get_*_tool(...)` фабричних методів.

---

## 1. Зіставлення імпортів і клієнта

| Старі (приклади курсу) | Нові (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → повертає `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP на стороні клієнта) | без змін — досі `from agent_framework import MCPStreamableHTTPTool` |

**Перейменовано параметр облікових даних:** старі клієнти приймали `async_credential=...`;
`FoundryChatClient` приймає `credential=...`.

---

## 2. Перевірені сигнатури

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

## 3. До / після — один агент із розміщеним інструментом MCP

**До** (`azure-learning-agent.py`):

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

**Після** (Microsoft Foundry):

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

## 4. До / після — розміщений пошук файлів (векторне сховище)

**До** (`employee-search-agent.py`):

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

**Після**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Застарілий асинхронний шаблон

**До** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` застарілий. Надавайте перевагу розміщеному `client.get_mcp_tool(...)`
((без ручного підключення)), або, якщо потрібно використовувати клієнтський `MCPStreamableHTTPTool`, обгорніть його
у `asyncio.run(...)` або в `async with` контекст.

---

## 6. Розширені можливості на момент міграції

| Можливість | Імпорт |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Спостережуваність / оцінювання** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Середовище виконання розміщених агентів** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Примітка.** Ці фрагменти перевірено щодо імпортів і сигнатур у наведених вище пакетах за липень 2026 року.
> Для наскрізного виконання також потрібні проєкт Microsoft Foundry, розгорнута чат-
> модель і (для пошуку файлів) заповнене векторне сховище.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->