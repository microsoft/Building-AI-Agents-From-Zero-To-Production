# Guida alla migrazione — Microsoft Foundry Agent Framework (Luglio 2026)

Questa guida mappa la superficie dell’SDK rispetto alla quale erano stati originariamente scritti gli esempi del corso
nei pacchetti Microsoft Agent Framework utilizzati per la **migrazione di luglio 2026**. Ogni corrispondenza e
firma riportata di seguito è stata verificata in quel momento tramite introspezione dei pacchetti installati
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **istantanea dell’SDK, non un riferimento API attuale.** La configurazione principale `requirements.txt` ora seleziona versioni più recenti
> dei pacchetti rispetto a questa migrazione documentata. Usala per l’ambiente del corso e consulta
> la [documentazione attuale sull’integrazione di Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> e la [documentazione sui provider di modelli](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> prima di aggiornare le chiamate SDK. Gli esempi prima/e dopo riportati di seguito sono esempi storici di migrazione.

Per il corso attuale, installa i pacchetti dei componenti elencati in [requirements.txt](../../requirements.txt).
In particolare, non trasferire la vecchia `client.get_toolbox()` chiamata dalla tabella qui sotto:
usa il [consumer Toolbox eseguibile](../../lesson-6-toolbox/toolbox_agent.py).
Per le risorse degli agenti con versione, anziché gli agenti framework locali, confronta gli
[esempi dei prompt salvati e degli harness gestiti](./lesson-2-agent-development/saved-agents/README.md)
con il [runtime ospitato](./lesson-4-agentdeployment/README.md).

> **Perché è importante:** con il rebranding in **Microsoft Foundry**, la superficie del client è cambiata
> da `agent_framework.azure` (le vecchie `AzureAI*` classi) a **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Le classi degli strumenti ospitati di primo livello
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) sono state rimosse; gli strumenti ospitati
> ora vengono creati **dal client** tramite `get_*_tool(...)` metodi factory.

---

## 1. Corrispondenza di importazioni e client

| Precedenti (esempi del corso) | Nuovi (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → restituisce `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP lato client) | invariato — ancora `from agent_framework import MCPStreamableHTTPTool` |

**Rinominato il parametro delle credenziali:** i vecchi client accettavano `async_credential=...`;
`FoundryChatClient` accetta `credential=...`.

---

## 2. Firme verificate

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

## 3. Prima / dopo — un singolo agente con uno strumento MCP ospitato

**Prima** (`azure-learning-agent.py`):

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

**Dopo** (Microsoft Foundry):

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

## 4. Prima / dopo — ricerca di file ospitata (archivio vettoriale)

**Prima** (`employee-search-agent.py`):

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

**Dopo**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Pattern asincrono deprecato

**Prima** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` è deprecato. Preferisci lo strumento ospitato `client.get_mcp_tool(...)`
(senza connessione manuale), oppure, se devi usare quello lato client `MCPStreamableHTTPTool`racchiudilo
in `asyncio.run(...)` o in un `async with` contesto.

---

## 6. Funzionalità avanzate al momento della migrazione

| Funzionalità | Importazione |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Osservabilità / valutazione** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime degli agenti ospitati** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Nota.** Questi frammenti sono stati verificati per importazioni e firme con i pacchetti di luglio 2026 sopra indicati.
> L’esecuzione end-to-end richiede inoltre un progetto Microsoft Foundry, un modello di chat
> distribuito e (per la ricerca di file) un archivio vettoriale popolato.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->