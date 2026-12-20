# Przewodnik migracji — Microsoft Foundry Agent Framework (lipiec 2026)

Ten przewodnik mapuje powierzchnię SDK, względem której pierwotnie napisano przykłady kursu
na pakiety Microsoft Agent Framework używane w ramach **migracji z lipca 2026 r.**. Każde mapowanie i
sygnatura poniżej zostały wówczas zweryfikowane przez introspekcję zainstalowanych pakietów
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **migawka SDK, a nie aktualna dokumentacja API.** główny `requirements.txt` wybiera teraz nowsze
> wersje pakietów niż te odnotowane w ramach tej migracji. Użyj go w środowisku kursu i zapoznaj się z
> z [aktualną dokumentacją integracji Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> oraz [dokumentacją dostawców modeli](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> przed aktualizacją wywołań SDK. Poniższe fragmenty przed/i po przedstawiają historyczne przykłady migracji.

W bieżącym kursie zainstaluj pakiety komponentów z [requirements.txt](../../requirements.txt).
W szczególności nie przenoś starego `client.get_toolbox()` wywołania z poniższej tabeli:
użyj [działającego konsumenta Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
W przypadku wersjonowanych zasobów agentów zamiast lokalnych agentów frameworka porównaj
[przykłady zapisanych promptów i zarządzanego harnessu](./lesson-2-agent-development/saved-agents/README.md)
z [hostowanym środowiskiem uruchomieniowym](./lesson-4-agentdeployment/README.md).

> **Dlaczego to ważne:** wraz ze zmianą marki na **Microsoft Foundry**, zmieniła się powierzchnia klienta
> z `agent_framework.azure` (starych `AzureAI*` klas) na **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Usunięto stare klasy narzędzi hostowanych najwyższego poziomu
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ; hostowane
> narzędzia są teraz tworzone **z klienta** za pomocą `get_*_tool(...)` metod fabrykujących.

---

## 1. Importy i mapowanie klienta

| Stare (przykłady kursu) | Nowe (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → zwraca `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP po stronie klienta) | bez zmian — nadal `from agent_framework import MCPStreamableHTTPTool` |

**Zmieniono nazwę parametru poświadczeń:** stare klienty przyjmowały `async_credential=...`;
`FoundryChatClient` przyjmuje `credential=...`.

---

## 2. Zweryfikowane sygnatury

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

## 3. Przed / i po — pojedynczy agent z hostowanym narzędziem MCP

**Przed** (`azure-learning-agent.py`):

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

## 4. Przed / i po — hostowane wyszukiwanie plików (magazyn wektorowy)

**Przed** (`employee-search-agent.py`):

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

## 5. Przestarzały wzorzec asynchroniczny

**Przed** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` jest przestarzałe. Zamiast tego używaj hostowanego `client.get_mcp_tool(...)`
(bez ręcznego łączenia), lub jeśli musisz użyć po stronie klienta `MCPStreamableHTTPTool`, opakuj go
w `asyncio.run(...)` lub w `async with` kontekst.

---

## 6. Zaawansowane interfejsy dostępne w chwili migracji

| Możliwość | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Pamięć Foundry** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Obserwowalność / ocena** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Środowisko uruchomieniowe hostowanego agenta** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Uwaga.** Poniższe fragmenty zweryfikowano pod kątem importów i sygnatur w wymienionych powyżej pakietach z lipca 2026 r.
> Uruchomienie kompleksowe wymaga ponadto projektu Microsoft Foundry, wdrożonego modelu czatu oraz
> oraz (do wyszukiwania plików) wypełnionego magazynu wektorowego.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->