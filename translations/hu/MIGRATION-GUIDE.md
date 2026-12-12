# Migrációs útmutató — Microsoft Foundry Agent Framework (2026. július)

Ez az útmutató megfelelteti az SDK felületét, amelyhez a kurzus mintái eredetileg készültek,
a Microsoft Agent Framework által használt csomagoknak **a 2026. júliusi migrációhoz**. Minden megfeleltetést és
az alábbi aláírásokat akkor ellenőriztük a telepített csomagok vizsgálatával
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-pillanatkép, nem aktuális API-referencia.** A gyökér `requirements.txt` most újabb
> csomagverziókat választ, mint ez a rögzített migráció. Használd a kurzuskörnyezethez, és tekintsd meg
> a [jelenlegi Foundry-integrációs referenciát](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> és a [modell-szolgáltatói referenciát](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> mielőtt frissítenéd az SDK-hívásokat. Az alábbi előtte/utána kódrészletek történelmi migrációs példák.

A jelenlegi kurzushoz telepítsd a komponenscsomagokat a [requirements.txt](../../requirements.txt).
Különösen ne portold át a régi `client.get_toolbox()` hívást az alábbi táblázatból:
használd a [futtatható Toolbox-fogyasztót](../../lesson-6-toolbox/toolbox_agent.py).
Verziózott ügynökerőforrások esetén, nem pedig helyi framework-ügynökök esetén, hasonlítsd össze a
[mentett prompt- és felügyelt harness-példákat](./lesson-2-agent-development/saved-agents/README.md)
a [hosztolt futtatókörnyezettel.](./lesson-4-agentdeployment/README.md).

> **Miért fontos ez:** a márkaváltással **Microsoft Foundry-ra**, az ügyféloldali felület megváltozott
> a `agent_framework.azure` (régi `AzureAI*` osztályokról) az **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). A régi, legfelső szintű hosztolt eszközosztályokat eltávolították; a hosztolt
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) eszközöket
> mostantól hozzuk létre **a kliensből** gyári metódusokkal `get_*_tool(...)` .

---

## 1. Importálás- és kliensmegfeleltetés

| Régi (kurzusminták) | Új (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ezt adja vissza `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (kliensoldali MCP) | változatlan — továbbra is `from agent_framework import MCPStreamableHTTPTool` |

**Hitelesítési adat paraméterének átnevezése:** a régi kliensek ezt fogadták `async_credential=...`;
`FoundryChatClient` ezt fogadja `credential=...`.

---

## 2. Ellenőrzött aláírások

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

## 3. Előtte / utána — egyetlen ügynök hosztolt MCP-eszközzel

**Előtte** (`azure-learning-agent.py`):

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

**Utána** (Microsoft Foundry):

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

## 4. Előtte / utána — hosztolt fájlkeresés (vektortár)

**Előtte** (`employee-search-agent.py`):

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

**Utána**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Elavult aszinkron minta

**Előtte** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` elavult. Részesítsd előnyben a hosztolt `client.get_mcp_tool(...)`
(nincs szükség manuális kapcsolódásra), vagy ha mindenképpen a kliensoldali `MCPStreamableHTTPTool`, csomagold be
egy `asyncio.run(...)` vagy egy `async with` kontextusba.

---

## 6. Fejlett felületek a migráció idején

| Képesség | Importálás |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Megfigyelhetőség / értékelés** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosztolt ügynökfuttatókörnyezet** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Megjegyzés.** A fenti kódrészletek importálását és aláírásait a 2026. júliusi csomagokkal ellenőriztük.
> A teljes körű végrehajtáshoz emellett Microsoft Foundry-projekt és egy üzembe helyezett csevegési
> modellre, valamint (fájlkereséshez) egy feltöltött vektortárra van szükség.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->