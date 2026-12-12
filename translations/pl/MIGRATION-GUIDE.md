# Przewodnik migracji — Microsoft Foundry Agent Framework (lipiec 2026 r.)

Ten przewodnik mapuje powierzchnię SDK, na podstawie której pierwotnie napisano przykłady kursu
na pakiety Microsoft Agent Framework używane podczas **migracji z lipca 2026 r.**. Każde mapowanie i
sygnatura poniżej zostały wtedy zweryfikowane przez introspekcję zainstalowanych pakietów
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **migawka SDK, a nie aktualna dokumentacja API.** Główny `requirements.txt` wybiera teraz nowsze
> wersje pakietów niż te odnotowane podczas tej migracji. Użyj go w środowisku kursu i zapoznaj się z
> aktualną [dokumentacją integracji Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> oraz [dokumentacją dostawców modeli](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> przed aktualizacją wywołań SDK. Poniższe fragmenty przed/i po zmianie to historyczne przykłady migracji.

W bieżącym kursie zainstaluj pakiety komponentów z pliku [requirements.txt](../../requirements.txt).
W szczególności nie przenoś starego `client.get_toolbox()` wywołania z poniższej tabeli:
użyj [działającego przykładu klienta Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
W przypadku wersjonowanych zasobów agentów zamiast lokalnych agentów frameworka porównaj
[przykłady zapisanych promptów i zarządzanych harnessów](./lesson-2-agent-development/saved-agents/README.md)
ze środowiskiem [hostowanym](./lesson-4-agentdeployment/README.md).

> **Dlaczego to ważne:** wraz ze zmianą marki na **Microsoft Foundry**, interfejs klienta uległ zmianie
> z `agent_framework.azure` (dawnych `AzureAI*` klas) na **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Dawne klasy narzędzi hostowanych dostępne na najwyższym poziomie
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) zostały usunięte; hostowane
> narzędzia są teraz tworzone **z poziomu klienta** za pomocą `get_*_tool(...)` metod fabrykujących.

---

## 1. Mapowanie importów i klienta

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

`asyncio.get_event_loop()` jest przestarzałe. Preferuj hostowane `client.get_mcp_tool(...)`
(bez ręcznego łączenia), a jeśli musisz użyć po stronie klienta `MCPStreamableHTTPTool`, opakuj je
w `asyncio.run(...)` lub w `async with` kontekście.

---

## 6. Zaawansowane interfejsy dostępne w czasie migracji

| Możliwość | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Obserwowalność / ewaluacja** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Środowisko uruchomieniowe hostowanych agentów** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Uwaga.** Powyższe fragmenty zweryfikowano pod kątem importów i sygnatur w pakietach z lipca 2026 r.
> Do uruchomienia całości potrzebny jest ponadto projekt Microsoft Foundry, wdrożony model czatu
> oraz (na potrzeby wyszukiwania plików) zapełniony magazyn wektorowy.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->