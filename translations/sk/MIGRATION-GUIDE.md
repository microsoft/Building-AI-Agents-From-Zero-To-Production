# Sprievodca migráciou — Microsoft Foundry Agent Framework (júl 2026)

Táto príručka mapuje rozhranie SDK, pre ktoré boli pôvodne napísané ukážky kurzu
na balíky Microsoft Agent Framework používané pri migrácii v **júli 2026**. Každé mapovanie a
podpis uvedený nižšie bol v tom čase overený introspekciou nainštalovaných balíkov
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **snímka SDK, nie aktuálna referencia API.** Koreňový súbor `requirements.txt` teraz vyberá novšie
> verzie balíkov, než aké boli použité pri tejto zaznamenanej migrácii. Použite ho pre prostredie kurzu a pozrite si
> aj [aktuálnu referenciu integrácie Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> a [referenciu poskytovateľa modelu](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> pred aktualizáciou volaní SDK. Nasledujúce ukážky pred/a po migrácii sú historické príklady migrácie.

Pre aktuálny kurz nainštalujte balíky komponentov uvedené v [requirements.txt](../../requirements.txt).
Najmä neprevádzajte staré `client.get_toolbox()` volanie z tabuľky nižšie:
použite [spustiteľného klienta Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
V prípade verzovaných prostriedkov agentov namiesto lokálnych agentov frameworku porovnajte
[príklady uloženého promptu a spravovaného harnessu](./lesson-2-agent-development/saved-agents/README.md)
s [hostovaným runtime prostredím](./lesson-4-agentdeployment/README.md).

> **Prečo je to dôležité:** po premenovaní na **Microsoft Foundry**, sa zmenilo rozhranie klienta
> z `agent_framework.azure` (starých `AzureAI*` tried) na **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Staré triedy hostovaných nástrojov najvyššej úrovne
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) boli odstránené; hostované
> nástroje sa teraz vytvárajú **z klienta** pomocou `get_*_tool(...)` továrenských metód.

---

## 1. Mapovanie importov a klienta

| Staré (ukážky kurzu) | Nové (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → vracia `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP na strane klienta) | nezmenené — stále `from agent_framework import MCPStreamableHTTPTool` |

**Premenovanie parametra poverení:** starí klienti prijímali `async_credential=...`;
`FoundryChatClient` prijíma `credential=...`.

---

## 2. Overené signatúry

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

## 3. Pred / a po — jeden agent s hostovaným nástrojom MCP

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

## 4. Pred / a po — hostované vyhľadávanie súborov (úložisko vektorov)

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

## 5. Zastaraný asynchrónny vzor

**Pred** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` je zastaraný. Uprednostnite hostované `client.get_mcp_tool(...)`
(bez manuálneho pripojenia), alebo ak musíte použiť klientsku stranu `MCPStreamableHTTPTool`, obaľte ho
do `asyncio.run(...)` alebo do kontextu `async with` kontextu.

---

## 6. Pokročilé možnosti v čase migrácie

| Možnosť | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime hostovaného agenta** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Poznámka.** Tieto ukážky boli overené z hľadiska importov a signatúr oproti vyššie uvedeným balíkom z júla 2026.
> Na vykonanie od začiatku do konca je navyše potrebný projekt Microsoft Foundry, nasadený chatovací
> model a (v prípade vyhľadávania súborov) naplnené úložisko vektorov.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->