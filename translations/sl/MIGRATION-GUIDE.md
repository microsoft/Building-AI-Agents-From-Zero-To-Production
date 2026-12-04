# Vodnik za migracijo — Microsoft Foundry Agent Framework (julij 2026)

Ta vodnik preslika površino SDK, na kateri so bili prvotno napisani vzorci tečaja,
na **trenutne, objavljene** pakete Microsoft Agent Framework. Vsaka preslikava in
podpis spodaj je bil preverjen z inšpekcijo nameščenih paketov
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Zakaj je to pomembno:** ob preimenovanju v **Microsoft Foundry** se je odjemalska površina premaknila
> iz `agent_framework.azure` (stare `AzureAI*` razrede) v **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Stari vrhnji razredi za gostovana orodja
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) so bili odstranjeni; gostovana
> orodja se zdaj ustvarjajo **iz odjemalca** preko tvorničnih metod `get_*_tool(...)`.

---

## 1. Preslikava uvoza in odjemalca

| Staro (vzorce tečaja) | Novo (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → vrača `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (odjemalska MCP) | nespremenjeno — še vedno `from agent_framework import MCPStreamableHTTPTool` |

**Parameter poverilnic je bil preimenovan:** stari odjemalci so uporabljali `async_credential=...`;
`FoundryChatClient` sprejema `credential=...`.

---

## 2. Preverjeni podpisi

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

## 3. Pred / po — en sam agent z gostovanim MCP orodjem

**Pred** (`azure-learning-agent.py`):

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

**Po** (Microsoft Foundry):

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

## 4. Pred / po — gostovano iskanje po datotekah (vektorska shramba)

**Pred** (`employee-search-agent.py`):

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

**Po**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Zastarel asinhroni vzorec

**Pred** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` je zastarel. Raje uporabite gostovani `client.get_mcp_tool(...)`
(brez ročne povezave), ali če morate uporabiti odjemalski `MCPStreamableHTTPTool`, ga ovijte
v `asyncio.run(...)` ali znotraj konteksta `async with`.

---

## 6. Napredne površine, ki jih ta tečaj zdaj uporablja

| Funkcionalnost | Uvoz |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Opazovanje / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Gostovano izvajanje agenta** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Opomba.** Ti izrezki so preverjeni glede uvoza in podpisov z uporabo trenutnih paketov.
> Za dokončno izvajanje je poleg tega potreben projekt Microsoft Foundry, nameščen model klepeta
> in (za iskanje datotek) napolnjena vektorska shramba.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->