# Migreringsvejledning — Microsoft Foundry Agent Framework (Juli 2026)

Denne vejledning knytter SDK-overfladen, som kursuseksemplerne oprindeligt blev skrevet til,
til Microsoft Agent Framework-pakkerne, der bruges til **migreringen i juli 2026**. Alle tilknytninger og
signaturer nedenfor blev på det tidspunkt verificeret ved introspektion af de installerede pakker
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-snapshot, ikke en aktuel API-reference.** Rodprojektet `requirements.txt` vælger nu nyere
> pakkeversioner end dem, der blev brugt i denne dokumenterede migrering. Brug det til kursusmiljøet, og se
> i [den aktuelle reference til Foundry-integrationen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> og [referencen til modeludbydere](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> før du opdaterer SDK-kald. Før-/efter-eksemplerne nedenfor er historiske migreringseksempler.

Til det aktuelle kursus skal du installere komponentpakkerne i [requirements.txt](../../requirements.txt).
Du skal især ikke overføre det gamle `client.get_toolbox()` kald fra tabellen nedenfor:
brug den [kørbare Toolbox-forbruger](../../lesson-6-toolbox/toolbox_agent.py).
Hvis du vil bruge versionsstyrede agentressourcer i stedet for lokale framework-agenter, kan du sammenligne
[eksemplerne med gemte prompts og administrerede harnesses](./lesson-2-agent-development/saved-agents/README.md)
med [det hostede runtime-miljø](./lesson-4-agentdeployment/README.md).

> **Hvorfor det er vigtigt:** med omprofileringen til **Microsoft Foundry**, blev klientgrænsefladen flyttet
> fra `agent_framework.azure` (de gamle `AzureAI*` klasser) til **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). De gamle hosted-tool-klasser på øverste niveau
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) blev fjernet; hostede
> værktøjer oprettes nu **fra klienten** via `get_*_tool(...)` fabrikmetoder.

---

## 1. Tilknytning af imports og klienter

| Gammelt (kursuseksempler) | Nyt (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → returnerer `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP på klientsiden) | uændret — stadig `from agent_framework import MCPStreamableHTTPTool` |

**Omdøbning af legitimationsparameter:** de gamle klienter tog `async_credential=...`;
`FoundryChatClient` tager `credential=...`.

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

## 3. Før / efter — én agent med et hostet MCP-værktøj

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

## 5. Udfaset asynkront mønster

**Før** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` er udfaset. Brug helst den hostede `client.get_mcp_tool(...)`
(uden manuel forbindelse), eller pak det ind, hvis du er nødt til at bruge MCP på klientsiden `MCPStreamableHTTPTool`i
en `asyncio.run(...)` eller en `async with` kontekst.

---

## 6. Avancerede funktioner på tidspunktet for migreringen

| Funktion | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observerbarhed / evaluering** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hostet agent-runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Bemærk.** Disse eksempler blev verificeret for imports og signaturer mod pakkerne fra juli 2026, der er nævnt ovenfor.
> End-to-end-kørsel kræver desuden et Microsoft Foundry-projekt, en udrullet chat
> model samt (til filsøgning) et udfyldt vektorlager.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->