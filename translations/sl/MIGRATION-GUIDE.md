# Vodnik za selitev — Microsoft Foundry Agent Framework (julij 2026)

Ta vodnik preslika površino SDK-ja, na podlagi katere so bili prvotno napisani vzorci v tečaju
na pakete Microsoft Agent Framework, uporabljene pri **selitvi iz julija 2026**. Vsaka preslikava in
podpis sta bila takrat preverjena z introspekcijo nameščenih paketov
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Posnetek stanja SDK-ja, ne trenutna referenca API-ja.** Korenski `requirements.txt` zdaj izbere novejše
> različice paketov kot ta zabeležena selitev. Uporabite ga za okolje tečaja in si oglejte
> tudi [trenutno referenco za integracijo Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ter [referenco ponudnikov modelov](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> pred posodabljanjem klicev SDK-ja. Spodnji primeri pred/in po spremembi so zgodovinski primeri selitve.

Za trenutni tečaj namestite komponentne pakete iz [requirements.txt](../../requirements.txt).
Zlasti ne prenesite starega `client.get_toolbox()` klica iz spodnje tabele:
uporabite [delujočega odjemalca Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Za različicami določene vire agentov namesto lokalnih agentov ogrodja primerjajte
[primere shranjenih pozivov in upravljanih izvajalnih okolij](./lesson-2-agent-development/saved-agents/README.md)
z [gostovanim izvajalnim okoljem](./lesson-4-agentdeployment/README.md).

> **Zakaj je to pomembno:** s preimenovanjem v **Microsoft Foundry**, se je spremenil vmesnik odjemalca
> iz `agent_framework.azure` (starih `AzureAI*` razredov) v **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Stari razredi gostovanih orodij najvišje ravni
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) so bili odstranjeni; gostovana
> orodja se zdaj ustvarijo **iz odjemalca** prek `get_*_tool(...)` tovarniških metod.

---

## 1. Preslikava uvozov in odjemalcev

| Stari (vzorci tečaja) | Novi (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → vrne `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP na strani odjemalca) | nespremenjeno — še vedno `from agent_framework import MCPStreamableHTTPTool` |

**Preimenovan parameter poverilnice:** stari odjemalci so sprejemali `async_credential=...`;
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

## 3. Pred / po spremembi — en sam agent z gostovanim orodjem MCP

**Pred spremembo** (`azure-learning-agent.py`):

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

**Po spremembi** (Microsoft Foundry):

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

## 4. Pred / po spremembi — iskanje gostovanih datotek (vektorska zbirka)

**Pred spremembo** (`employee-search-agent.py`):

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

**Po spremembi**:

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

**Pred spremembo** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` je zastarel. Namesto njega raje uporabite gostovani `client.get_mcp_tool(...)`
((brez ročnega povezovanja)), če pa morate uporabiti odjemalski `MCPStreamableHTTPTool`, ga ovijte
v `asyncio.run(...)` ali v `async with` kontekst.

---

## 6. Napredni vmesniki v času selitve

| Zmožnost | Uvoz |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Opazljivost / evalvacija** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Izvajalno okolje gostovanih agentov** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Opomba.** Ti izseki so bili preverjeni glede uvozov in podpisov v zgoraj navedenih paketih iz julija 2026.
> Za izvedbo od začetka do konca potrebujete tudi projekt Microsoft Foundry, nameščen klepetalni
> model in (za iskanje datotek) napolnjeno vektorsko zbirko.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->