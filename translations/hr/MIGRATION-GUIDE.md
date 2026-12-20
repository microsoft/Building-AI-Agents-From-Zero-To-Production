# Vodič za migraciju — Microsoft Foundry Agent Framework (srpanj 2026.)

Ovaj vodič prikazuje preslikavanje sučelja SDK-a za koje su izvorno napisani primjeri tečaja
na pakete Microsoft Agent Frameworka koji se upotrebljavaju za **migraciju iz srpnja 2026.**. Svako preslikavanje i
potpis u nastavku provjereni su u to vrijeme pregledom instaliranih paketa
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **snimka stanja SDK-a, a ne aktualna referenca za API.** Datoteka u korijenu `requirements.txt` sada odabire novije
> verzije paketa od onih obuhvaćenih ovom zabilježenom migracijom. Upotrijebite je za okruženje tečaja i pogledajte
> u [aktualnoj referenci integracije s Foundryjem](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> i [referenci za pružatelje modela](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> prije ažuriranja poziva SDK-a. Isječci prije/i poslije u nastavku povijesni su primjeri migracije.

Za trenutačni tečaj instalirajte pakete komponenti navedene u [requirements.txt](../../requirements.txt).
Konkretno, nemojte prenijeti stari `client.get_toolbox()` poziv iz donje tablice:
upotrijebite [izvršivog potrošača Toolboksa](../../lesson-6-toolbox/toolbox_agent.py).
Za resurse agenata s verzijama umjesto lokalnih agenata okvira usporedite
[primjere spremljenih upita i upravljanih okruženja](./lesson-2-agent-development/saved-agents/README.md)
s [hostiranim okruženjem za izvršavanje](./lesson-4-agentdeployment/README.md).

> **Zašto je to važno:** s promjenom naziva u **Microsoft Foundry**, sučelje klijenta premjestilo se
> s `agent_framework.azure` (starih `AzureAI*` klasa) na **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Stare klase hostiranih alata najviše razine uklonjene su; hostirani
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) uklonjeni su; hostirani
> alati se sada stvaraju **iz klijenta** putem `get_*_tool(...)` tvorničkih metoda.

---

## 1. Mapiranje uvoza i klijenta

| Stari (primjeri tečaja) | Novi (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → vraća `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP na strani klijenta) | nepromijenjeno — i dalje `from agent_framework import MCPStreamableHTTPTool` |

**Preimenovan parametar vjerodajnice:** stari su klijenti prihvaćali `async_credential=...`;
`FoundryChatClient` prihvaća `credential=...`.

---

## 2. Provjereni potpisi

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

## 3. Prije / i poslije — jedan agent s hostiranim alatom MCP

**Prije** (`azure-learning-agent.py`):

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

**Poslije** (Microsoft Foundry):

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

## 4. Prije / i poslije — pretraživanje hostiranih datoteka (vektorska pohrana)

**Prije** (`employee-search-agent.py`):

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

**Poslije**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Zastarjeli asinkroni obrazac

**Prije** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` je zastario. Dajte prednost hostiranom `client.get_mcp_tool(...)`
(bez ručnog povezivanja), ili ako morate koristiti klijentski `MCPStreamableHTTPTool`, omotajte ga
u `asyncio.run(...)` ili `async with` kontekst.

---

## 6. Napredna sučelja u vrijeme migracije

| Mogućnost | Uvoz |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilnost / evaluacija** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Okruženje za hostirane agente** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Napomena.** Ovi su isječci provjereni u pogledu uvoza i potpisa prema gore navedenim paketima iz srpnja 2026.
> Za izvođenje od početka do kraja potrebni su i projekt Microsoft Foundry, implementirani model za čavrljanje
> i (za pretraživanje datoteka) popunjena vektorska pohrana.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->