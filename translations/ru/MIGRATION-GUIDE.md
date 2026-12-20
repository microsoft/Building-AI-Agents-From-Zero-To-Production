# Руководство по миграции — Microsoft Foundry Agent Framework (Июль 2026 года)

В этом руководстве сопоставляется поверхность SDK, для которой изначально были написаны примеры курса
с пакетами Microsoft Agent Framework, используемыми для **миграции в июле 2026 года**. Каждое сопоставление и
приведенная ниже сигнатура проверялись тогда путем интроспекции установленных пакетов
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Снимок SDK, а не актуальная справочная документация по API.** Корневой `requirements.txt` теперь выбирает более новые
> версии пакетов, чем в этой зафиксированной миграции. Используйте ее для среды курса, а также ознакомьтесь с
> с [актуальной справкой по интеграции с Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> и [справкой по поставщикам моделей](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> прежде чем обновлять вызовы SDK. Примеры до/и после ниже — исторические примеры миграции.

Для текущего курса установите пакеты компонентов из [requirements.txt](../../requirements.txt).
В частности, не переносите старый `client.get_toolbox()` вызов из таблицы ниже:
используйте [запускаемый пример потребителя Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Для версионируемых ресурсов агентов, а не локальных агентов фреймворка, сравните
[примеры сохраненного промпта и управляемой оболочки](./lesson-2-agent-development/saved-agents/README.md)
с [размещенной средой выполнения](./lesson-4-agentdeployment/README.md).

> **Почему это важно:** при ребрендинге в **Microsoft Foundry**, интерфейс клиента переместился
> с `agent_framework.azure` (старых `AzureAI*` классов) на **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Старые классы размещенных инструментов верхнего уровня
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) были удалены; размещенные
> инструменты теперь создаются **из клиента** с помощью `get_*_tool(...)` фабричных методов.

---

## 1. Сопоставление импортов и клиентов

| Старые (примеры курса) | Новые (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → возвращает `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP на стороне клиента) | без изменений — по-прежнему `from agent_framework import MCPStreamableHTTPTool` |

**Переименован параметр учетных данных:** старые клиенты принимали `async_credential=...`;
`FoundryChatClient` принимает `credential=...`.

---

## 2. Проверенные сигнатуры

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

## 3. До / и после — один агент с размещенным инструментом MCP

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

**После** (Microsoft Foundry):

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

## 4. До / и после — поиск файлов в размещенном режиме (хранилище векторов)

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

**После**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Устаревший асинхронный шаблон

**До** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` устарел. Предпочтительно использовать размещенный `client.get_mcp_tool(...)`
(без ручного подключения), или, если необходимо использовать клиентский `MCPStreamableHTTPTool`, оберните его
в `asyncio.run(...)` или `async with` контекст.

---

## 6. Расширенные возможности на момент миграции

| Возможность | Импорт |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Наблюдаемость / оценка** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **среда выполнения размещенных агентов** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Примечание.** Эти фрагменты кода проверены на возможность импорта и соответствие сигнатур пакетам за июль 2026 года, указанным выше.
> развернутая модель чата
> , а также (для поиска файлов —) заполненное хранилище векторов.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->