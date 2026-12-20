# Migreringsvejledning — Microsoft Foundry Agent Framework (juli 2026)

Denne vejledning kortlægger SDK-overfladen, som kursuseksemplerne oprindeligt blev skrevet til
til Microsoft Agent Framework-pakkerne, der bruges til **migreringen i juli 2026**. Alle tilknytninger og
signaturer nedenfor blev på det tidspunkt verificeret ved at inspicere de installerede pakker
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-snapshot, ikke en aktuel API-reference.** Rodprojektet `requirements.txt` vælger nu nyere
> pakkeversioner end denne dokumenterede migrering. Brug det til kursusmiljøet, og se
> den [aktuelle Foundry-integrationsreference](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> og [modeludbyderreferencen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> før SDK-kald opdateres. Før- og/efter-kodestykkerne nedenfor er historiske migrationseksempler.

Til det aktuelle kursus skal komponentpakkerne installeres i [requirements.txt](../../requirements.txt).
Overfør især ikke det gamle `client.get_toolbox()` kald fra tabellen nedenfor:
brug [den kørbare Toolbox-forbruger](../../lesson-6-toolbox/toolbox_agent.py).
For versionerede agentressourcer i stedet for lokale framework-agenter kan du sammenligne
[eksemplerne med gemte prompts og administrerede harnesses](./lesson-2-agent-development/saved-agents/README.md)
med [det hostede runtime-miljø](./lesson-4-agentdeployment/README.md).

> **Derfor er det vigtigt:** med omdøbningen til **Microsoft Foundry**, flyttede klientoverfladen sig
> fra `agent_framework.azure` (de gamle `AzureAI*` klasser) til **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). De gamle topniveauklasser til hostede værktøjer
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) blev fjernet; hostede
> værktøjer oprettes nu **fra klienten** via `get_*_tool(...)` factory-metoder.

---

## 1. Kortlægning af imports og klienter

| Gammel (kursusprøver) | Ny (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → returnerer `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (klientbaseret MCP) | uændret — stadig `from agent_framework import MCPStreamableHTTPTool` |

**Omdøbt legitimationsparameter:** de gamle klienter tog imod `async_credential=...`;
`FoundryChatClient` tager imod `credential=...`.

---

## 2. Verificerede signaturer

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

## 3. Før / efter — en enkelt agent med et hostet MCP-værktøj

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

## 4. Før / efter — hostet filsøgning (vektorlager)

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

## 5. Forældet asynkront mønster

**Før** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` er forældet. Foretræk det hostede `client.get_mcp_tool(...)`
(ingen manuel tilslutning), eller hvis du skal bruge den klientbaserede `MCPStreamableHTTPTool`, så pak den ind
i `asyncio.run(...)` eller en `async with` kontekst.

---

## 6. Avancerede funktioner på migreringstidspunktet

| Funktion | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observerbarhed / evaluering** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime-miljø for hostede agenter** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Bemærk.** Disse kodestykker blev verificeret med hensyn til imports og signaturer mod pakkerne fra juli 2026, der er nævnt ovenfor.
> Udførelse fra start til slut kræver desuden et Microsoft Foundry-projekt, en udrullet chat
> model samt (til filsøgning) et udfyldt vektorlager.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->