# Průvodce migrací — Microsoft Foundry Agent Framework (červenec 2026)

Tento průvodce mapuje rozhraní SDK, vůči němuž byly původně napsány ukázky kurzu,
na balíčky Microsoft Agent Framework používané při **migraci v červenci 2026**. Každé mapování a
signatura níže byly v té době ověřeny introspekcí nainstalovaných balíčků
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Snímek SDK, nikoli aktuální reference API.** Kořenový soubor `requirements.txt` nyní vybírá novější
> verze balíčků než tato zaznamenaná migrace. Použijte jej v prostředí kurzu a prostudujte
> také [aktuální referenci integrace Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> a [referenci poskytovatele modelu](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> než aktualizujete volání SDK. Níže uvedené ukázky před/a po migraci jsou historické příklady.

Pro aktuální kurz nainstalujte komponentové balíčky uvedené v [requirements.txt](../../requirements.txt).
Zejména nepřenášejte staré `client.get_toolbox()` volání z tabulky níže:
použijte [spustitelného klienta Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Pokud místo lokálních agentů frameworku používáte verzované prostředky agenta, porovnejte
[příklady uložených promptů a spravovaných harnessů](./lesson-2-agent-development/saved-agents/README.md)
s [hostovaným runtime](./lesson-4-agentdeployment/README.md).

> **Proč je to důležité:** po přejmenování na **Microsoft Foundry**, se změnilo klientské rozhraní
> z `agent_framework.azure` (původních `AzureAI*` tříd) na **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Staré třídy hostovaných nástrojů na nejvyšší úrovni
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) byly odebrány; hostované
> nástroje se nyní vytvářejí **z klienta** pomocí `get_*_tool(...)` továrních metod.

---

## 1. Mapování importů a klienta

| Staré (ukázky kurzu) | Nové (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → vrací `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP na straně klienta) | beze změny — stále `from agent_framework import MCPStreamableHTTPTool` |

**Přejmenovaný parametr přihlašovacích údajů:** staré klienty přijímaly `async_credential=...`;
`FoundryChatClient` přijímá `credential=...`.

---

## 2. Ověřené signatury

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

## 3. Před / a po — jeden agent s hostovaným nástrojem MCP

**Před** (`azure-learning-agent.py`):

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

## 4. Před / a po — hostované vyhledávání souborů (vektorové úložiště)

**Před** (`employee-search-agent.py`):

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

## 5. Zastaralý asynchronní vzor

**Před** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` je zastaralé. Upřednostněte hostovaný `client.get_mcp_tool(...)`
(bez ručního připojení)nebo pokud musíte použít klientský `MCPStreamableHTTPTool`jej zabalte
do `asyncio.run(...)` nebo `async with` kontextu.

---

## 6. Pokročilá rozhraní v době migrace

| Možnost | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Pozorovatelnost / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime hostovaného agenta** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Poznámka.** Tyto ukázky byly ověřeny z hlediska importů a signatur vůči výše uvedeným balíčkům z července 2026.
> Spuštění od začátku do konce navíc vyžaduje projekt Microsoft Foundry, nasazený chatovací
> model a (pro vyhledávání souborů) naplněné vektorové úložiště.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->