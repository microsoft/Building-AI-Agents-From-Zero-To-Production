# Migreringsveiledning — Microsoft Foundry Agent Framework (juli 2026)

Denne veiledningen kobler SDK-overflaten som kursprøvene opprinnelig ble skrevet for,
til Microsoft Agent Framework-pakkene som brukes i **migreringen i juli 2026**. Alle tilordninger og
signaturene nedenfor ble verifisert på det tidspunktet ved å undersøke de installerte pakkene
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-øyeblikksbilde, ikke en aktuell API-referanse.** Roten `requirements.txt` velger nå nyere
> pakkeversjoner enn denne dokumenterte migreringen. Bruk den for kursmiljøet, og se i
> den [aktuelle referansen for Foundry-integrering](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> og [referansen for modelltilbydere](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> før du oppdaterer SDK-kall. Før-/etter-kodeeksemplene nedenfor er historiske migreringseksempler.

For det aktuelle kurset installerer du komponentpakkene i [requirements.txt](../../requirements.txt).
Ikke overfør det gamle `client.get_toolbox()` kallet fra tabellen nedenfor:
bruk den [kjørbare Toolbox-forbrukeren](../../lesson-6-toolbox/toolbox_agent.py).
Hvis du vil bruke versjonerte agentressurser i stedet for lokale rammeverksagenter, kan du sammenligne
[eksemplene med lagrede prompter og administrerte kjøremiljøer](./lesson-2-agent-development/saved-agents/README.md)
med [det vertsbaserte kjøremiljøet](./lesson-4-agentdeployment/README.md).

> **Hvorfor dette er viktig:** med omprofileringen til **Microsoft Foundry**, ble klientoverflaten flyttet
> fra `agent_framework.azure` (de gamle `AzureAI*` klassene) til **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). De gamle klassene for vertsbaserte verktøy på toppnivå
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ble fjernet; vertsbaserte
> verktøy opprettes nå **fra klienten** via `get_*_tool(...)` fabrikkmetoder.

---

## 1. Tilordning av importer og klienter

| Gammel (kursprøver) | Ny (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → returnerer `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (klientside-MCP) | uendret — fortsatt `from agent_framework import MCPStreamableHTTPTool` |

**Endret navn på legitimasjonsparameter:** de gamle klientene tok imot `async_credential=...`;
`FoundryChatClient` tar imot `credential=...`.

---

## 2. Verifiserte signaturer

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

## 3. Før / etter — én enkelt agent med et vertsbasert MCP-verktøy

**Før** (`azure-learning-agent.py`):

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

**Etter** (Microsoft Foundry):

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

## 4. Før / etter — vertsbasert filsøk (vektorlager)

**Før** (`employee-search-agent.py`):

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

**Etter**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Utdatert asynkront mønster

**Før** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` er utdatert. Foretrekk det vertsbaserte `client.get_mcp_tool(...)`
(uten manuell tilkobling), eller pakk det inn hvis du må bruke klientsidevarianten `MCPStreamableHTTPTool`,
i `asyncio.run(...)` eller en `async with` kontekst.

---

## 6. Avanserte overflater på migreringstidspunktet

| Funksjonalitet | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / evaluering** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Vertsbasert agentkjøremiljø** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Merk.** Disse kodeeksemplene ble verifisert med hensyn til importer og signaturer mot pakkene for juli 2026 som er nevnt ovenfor.
> Kjøring fra ende til ende krever i tillegg et Microsoft Foundry-prosjekt, en distribuert chatmodell
> og (for filsøk) et utfylt vektorlager.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->