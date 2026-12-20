# Migratiehandleiding — Microsoft Foundry Agent Framework (juli 2026)

Deze handleiding koppelt het SDK-oppervlak waartegen de cursusvoorbeelden oorspronkelijk zijn geschreven
aan de pakketten van Microsoft Agent Framework die worden gebruikt voor de **migratie van juli 2026**. Elke mapping en
onderstaande signatuur is destijds geverifieerd door de geïnstalleerde pakketten te introspecteren
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-snapshot, geen actuele API-referentie.** Het hoofdbestand `requirements.txt` selecteert nu nieuwere
> pakketversies dan deze vastgelegde migratie. Gebruik dit voor de cursusomgeving en raadpleeg
> de [actuele referentie voor Foundry-integratie](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> en de [referentie voor modelproviders](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> voordat u SDK-aanroepen bijwerkt. De onderstaande voor-/na-fragmenten zijn historische migratievoorbeelden.

Installeer voor de huidige cursus de componentpakketten in [requirements.txt](../../requirements.txt).
Migreer met name de oude `client.get_toolbox()` aanroep uit de onderstaande tabel niet:
gebruik de [uitvoerbare Toolbox-consument](../../lesson-6-toolbox/toolbox_agent.py).
Vergelijk voor versiegebonden agentbronnen in plaats van lokale frameworkagents de
[voorbeelden met opgeslagen prompts en beheerde harnesses](./lesson-2-agent-development/saved-agents/README.md)
met de [gehoste runtime](./lesson-4-agentdeployment/README.md).

> **Waarom dit belangrijk is:** met de naamswijziging naar **Microsoft Foundry**, is het clientoppervlak verplaatst
> van `agent_framework.azure` (de oude `AzureAI*` klassen) naar **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). De oude top-levelklassen voor gehoste tools
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) zijn verwijderd; gehoste
> tools worden nu aangemaakt **vanuit de client** via `get_*_tool(...)` factorymethoden.

---

## 1. Import- en clientmapping

| Oud (cursusvoorbeelden) | Nieuw (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → retourneert `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (client-side MCP) | ongewijzigd — nog steeds `from agent_framework import MCPStreamableHTTPTool` |

**Credentialparameter hernoemd:** de oude clients accepteerden `async_credential=...`;
`FoundryChatClient` accepteert `credential=...`.

---

## 2. Geverifieerde signaturen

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

## 3. Voor / na — één agent met een gehoste MCP-tool

**Voor** (`azure-learning-agent.py`):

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

**Na** (Microsoft Foundry):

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

## 4. Voor / na — gehoste bestandzoekfunctie (vectorstore)

**Voor** (`employee-search-agent.py`):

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

**Na**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Verouderd asynchroon patroon

**Voor** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` is verouderd. Geef de voorkeur aan de gehoste `client.get_mcp_tool(...)`
(geen handmatige verbinding), of, als u toch de client-side `MCPStreamableHTTPTool`moet gebruiken, wikkel die dan in
in `asyncio.run(...)` of een `async with` context.

---

## 6. Geavanceerde oppervlakken ten tijde van de migratie

| Mogelijkheid | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime voor gehoste agents** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Opmerking.** Deze fragmenten zijn op imports en signaturen geverifieerd aan de hand van de bovenstaande pakketten van juli 2026.
> Voor end-to-end-uitvoering zijn daarnaast een Microsoft Foundry-project, een geïmplementeerd chat-
> model en (voor bestandzoeken) een gevulde vectorstore vereist.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->