# Водич за миграцију — Microsoft Foundry Agent Framework (јул 2026.)

Овај водич повезује површину SDK-а за коју су узорци курса првобитно писани
са пакетима Microsoft Agent Framework-а који се користе за **миграцију у јулу 2026.**. Свако мапирање и
потпис у наставку проверен је у то време увидом у инсталиране пакете
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **снимак стања SDK-а, а не актуелни референтни приручник за API.** Коренски пројекат `requirements.txt` сада бира новије
> верзије пакета од оних из ове забележене миграције. Користите га за окружење курса, а погледајте
> актуелни [референтни приручник за интеграцију са Foundry-јем](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> и [референтни приручник за добављаче модела](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> пре ажурирања позива SDK-а. Примери пре/и после у наставку представљају историјске примере миграције.

За актуелни курс инсталирајте пакете компоненти наведене у [requirements.txt](../../requirements.txt).
Конкретно, немојте преносити стари `client.get_toolbox()` позив из табеле у наставку:
користите [извршиви потрошач Toolbox-а](../../lesson-6-toolbox/toolbox_agent.py).
За ресурсе агената са верзијама, уместо локалних агената оквира, упоредите
[примере сачуваних упита и управљаних окружења](./lesson-2-agent-development/saved-agents/README.md)
са [хостованим окружењем за извршавање](./lesson-4-agentdeployment/README.md).

> **Зашто је ово важно:** са променом имена у **Microsoft Foundry**, површина клијента је промењена
> са `agent_framework.azure` (старих `AzureAI*` класа) на **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Старе класе хостованих алатки највишег нивоа
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) су уклоњене; хостоване
> алатке се сада праве **помоћу клијента** преко `get_*_tool(...)` фабричких метода.

---

## 1. Мапирање увоза и клијента

| Стари (узорци курса) | Нови (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → враћа `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP на страни клијента) | непромењено — и даље `from agent_framework import MCPStreamableHTTPTool` |

**Преименован параметар акредитива:** стари клијенти су примали `async_credential=...`;
`FoundryChatClient` прима `credential=...`.

---

## 2. Проверени потписи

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

## 3. Пре / и после — један агент са хостованом алатком MCP

**Пре** (`azure-learning-agent.py`):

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

## 4. Пре / и после — хостовано претраживање датотека (складиште вектора)

**Пре** (`employee-search-agent.py`):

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

## 5. Застарели асинхрони образац

**Пре** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` је застарело. Дајте предност хостованом `client.get_mcp_tool(...)`
(без ручног повезивања), или, ако морате да користите MCP на страни клијента `MCPStreamableHTTPTool`, обавијте га
у `asyncio.run(...)` или у контексту `async with` контексту.

---

## 6. Напредне могућности у време миграције

| Могућност | Увоз |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Надгледање / евалуација** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Окружење за извршавање хостованих агената** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Напомена.** Ови исечци су проверени у погледу увоза и потписа према горенаведеним пакетима из јула 2026.
> За извршавање од почетка до краја додатно су потребни Microsoft Foundry пројекат, примењени модел за ћаскање
> и (за претраживање датотека) попуњено складиште вектора.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->