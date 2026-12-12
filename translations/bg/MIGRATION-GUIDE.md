# Ръководство за миграция — Microsoft Foundry Agent Framework (юли 2026 г.)

Това ръководство съпоставя API повърхността на SDK, за която първоначално са написани примерите от курса
с пакетите на Microsoft Agent Framework, използвани за **миграцията през юли 2026 г.**. Всяко съпоставяне и
сигнатура по-долу беше проверено тогава чрез инспектиране на инсталираните пакети
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Моментна снимка на SDK, а не актуална справка за API.** Основният `requirements.txt` вече избира по-нови
> версии на пакетите от тази записана миграция. Използвайте го за средата на курса и прегледайте
> справката за [актуалната интеграция с Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> и [справката за доставчиците на модели](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> преди актуализиране на извикванията на SDK. Примерите „преди“/„след“ по-долу са исторически примери за миграция.

За текущия курс инсталирайте пакетите на компонентите, посочени в [requirements.txt](../../requirements.txt).
По-специално, не пренасяйте старото `client.get_toolbox()` извикване от таблицата по-долу:
използвайте [работещия пример за потребител на Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
За ресурси на агенти с версии, а не за локални агенти на framework-а, сравнете
[примерите със запазени подкани и управляван harness](./lesson-2-agent-development/saved-agents/README.md)
с [хостваната среда за изпълнение](./lesson-4-agentdeployment/README.md).

> **Защо това е важно:** при преименуването на **Microsoft Foundry**, интерфейсът на клиента се промени
> от `agent_framework.azure` (старите `AzureAI*` класове) към **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Старите класове за хоствани инструменти от най-горно ниво
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) бяха премахнати; хостваните
> инструменти вече се създават **от клиента** чрез `get_*_tool(...)` фабрични методи.

---

## 1. Съпоставяне на импорти и клиенти

| Старите (примери от курса) | Новите (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → връща `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP от страна на клиента) | непроменен — все още `from agent_framework import MCPStreamableHTTPTool` |

**Параметърът за удостоверения е преименуван:** старите клиенти приемаха `async_credential=...`;
`FoundryChatClient` приема `credential=...`.

---

## 2. Проверени сигнатури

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

## 3. Преди / след — един агент с хостван MCP инструмент

**Преди** (`azure-learning-agent.py`):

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

**След** (Microsoft Foundry):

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

## 4. Преди / след — търсене на хоствани файлове (хранилище на вектори)

**Преди** (`employee-search-agent.py`):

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

**След**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Остарял асинхронен шаблон

**Преди** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` е остаряло. Предпочитайте хоствания `client.get_mcp_tool(...)`
(без ръчно свързване), или ако задължително трябва да използвате MCP от страна на клиента `MCPStreamableHTTPTool`, обвийте го
в `asyncio.run(...)` или контекст `async with` .

---

## 6. Разширени възможности към момента на миграцията

| Възможност | Импорт |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Наблюдаемост / оценяване** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Среда за изпълнение на хоствани агенти** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Забележка.** Тези фрагменти бяха проверени по импорти и сигнатури спрямо пакетите от юли 2026 г., посочени по-горе.
> Пълното изпълнение от край до край изисква допълнително проект в Microsoft Foundry, разгърнат чат
> модел и (за търсене на файлове) попълнено хранилище на вектори.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->