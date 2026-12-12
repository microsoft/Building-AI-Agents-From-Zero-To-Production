# Ghid de migrare — Microsoft Foundry Agent Framework (iulie 2026)

Acest ghid corelează suprafața SDK-ului pentru care au fost scrise inițial exemplele cursului
cu pachetele Microsoft Agent Framework utilizate pentru **migrarea din iulie 2026**. Fiecare corespondență și
semnătură de mai jos a fost verificată la momentul respectiv prin introspectarea pachetelor instalate
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **instantaneu SDK, nu o referință API actuală.** Fișierul root `requirements.txt` selectează acum versiuni mai noi ale
> pachetelor decât cele din această migrare documentată. Folosiți-l pentru mediul cursului și consultați
> referința [actuală pentru integrarea Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> și [referința pentru furnizorii de modele](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> înainte de a actualiza apelurile SDK. Fragmentele de mai jos, cu varianta anterioară/și cea ulterioară, sunt exemple istorice de migrare.

Pentru cursul actual, instalați pachetele componentelor din [requirements.txt](../../requirements.txt).
În special, nu adaptați vechiul `client.get_toolbox()` apel din tabelul de mai jos:
folosiți [consumatorul Toolbox care poate fi rulat](../../lesson-6-toolbox/toolbox_agent.py).
Pentru resurse de agenți versionate, în locul agenților locali ai frameworkului, comparați exemplele pentru
[prompturi salvate și harness-uri gestionate](./lesson-2-agent-development/saved-agents/README.md)
cu [runtime-ul găzduit](./lesson-4-agentdeployment/README.md).

> **De ce este important:** odată cu schimbarea numelui în **Microsoft Foundry**, suprafața API a clientului s-a mutat
> de la `agent_framework.azure` (vechile `AzureAI*` clase) la **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Vechile clase de instrumente găzduite de nivel superior
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) au fost eliminate; instrumentele găzduite
> sunt acum create **din client** prin `get_*_tool(...)` metode factory.

---

## 1. Corespondența importurilor și a clientului

| Vechile (exemple ale cursului) | Noul (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → returnează `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP pe partea clientului) | neschimbat — încă `from agent_framework import MCPStreamableHTTPTool` |

**Numele parametrului de acreditare a fost schimbat:** clienții vechi primeau `async_credential=...`;
`FoundryChatClient` primește `credential=...`.

---

## 2. Semnături verificate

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

## 3. Înainte / după — un singur agent cu un instrument MCP găzduit

**Înainte** (`azure-learning-agent.py`):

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

**După** (Microsoft Foundry):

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

## 4. Înainte / după — căutare de fișiere găzduită (magazin de vectori)

**Înainte** (`employee-search-agent.py`):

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

**După**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Model asincron depreciat

**Înainte** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` este depreciat. Preferați instrumentul găzduit `client.get_mcp_tool(...)`
(fără conectare manuală), sau, dacă trebuie să folosiți varianta de pe partea clientului `MCPStreamableHTTPTool`, încadrați-l
în `asyncio.run(...)` sau într-un `async with` context.

---

## 6. Suprafețe avansate la momentul migrării

| Capacitate | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilitate / evaluare** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime pentru agenți găzduiți** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Notă.** Aceste fragmente au fost verificate în privința importurilor și a semnăturilor folosind pachetele din iulie 2026 menționate mai sus.
> Executarea de la un capăt la altul necesită, de asemenea, un proiect Microsoft Foundry, un model de chat
> implementat și (pentru căutarea de fișiere) un magazin de vectori populat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->