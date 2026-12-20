# Migreringsguide — Microsoft Foundry Agent Framework (juli 2026)

Den här guiden mappar SDK-ytan som kursens exempel ursprungligen skrevs för
till Microsoft Agent Framework-paketen som används för **migreringen i juli 2026**. Varje mappning och
signatur nedan verifierades då genom introspektion av de installerade paketen
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-ögonblicksbild, inte en aktuell API-referens.** Roten `requirements.txt` väljer nu nyare
> paketversioner än den här dokumenterade migreringen. Använd den för kursmiljön och konsultera
> den [aktuella Foundry-integrationsreferensen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> och [modellleverantörsreferensen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> innan du uppdaterar SDK-anrop. Före/efter-kodsnuttarna nedan är historiska migrationsexempel.

För den aktuella kursen installerar du komponentpaketen i [requirements.txt](../../requirements.txt).
I synnerhet ska du inte överföra det gamla `client.get_toolbox()` anropet från tabellen nedan:
använd [den körbara Toolbox-konsumenten](../../lesson-6-toolbox/toolbox_agent.py).
För versionshanterade agentresurser i stället för lokala ramverksagenter jämför du
[exemplen på sparade promptar och hanterade harnessar](./lesson-2-agent-development/saved-agents/README.md)
med [den hostade körmiljön](./lesson-4-agentdeployment/README.md).

> **Varför det här spelar roll:** i samband med namnbytet till **Microsoft Foundry**, flyttades klientytan
> från `agent_framework.azure` (de gamla `AzureAI*` klasserna) till **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). De gamla värdbaserade verktygsklasserna på toppnivå
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) togs bort; värdbaserade
> verktyg skapas nu **från klienten** med hjälp av `get_*_tool(...)` fabriksmetoder.

---

## 1. Import- och klientmappning

| Gamla (kursexempel) | Nya (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → returnerar `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP på klientsidan) | oförändrad — fortfarande `from agent_framework import MCPStreamableHTTPTool` |

**Parametern credential har bytt namn:** de gamla klienterna använde `async_credential=...`;
`FoundryChatClient` använder `credential=...`.

---

## 2. Verifierade signaturer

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

## 3. Före / efter — en enda agent med ett värdbaserat MCP-verktyg

**Före** (`azure-learning-agent.py`):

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

**Efter** (Microsoft Foundry):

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

## 4. Före / efter — värdbaserad filsökning (vektorlager)

**Före** (`employee-search-agent.py`):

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

**Efter**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Utfasat asynkront mönster

**Före** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` är utfasat. Föredra det värdbaserade `client.get_mcp_tool(...)`
(ingen manuell anslutning), eller, om du måste använda det på klientsidan `MCPStreamableHTTPTool`, omslut det
i `asyncio.run(...)` eller en `async with` kontext.

---

## 6. Avancerade API-ytor vid tidpunkten för migreringen

| Funktion | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observerbarhet / utvärdering** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Värdbaserad agentkörmiljö** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Obs.** Dessa kodsnuttar verifierades vad gäller importer och signaturer mot paketen från juli 2026 ovan.
> Körning från början till slut kräver dessutom ett Microsoft Foundry-projekt och en distribuerad chatt
> modell och (för filsökning) ett vektorlager med innehåll.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->