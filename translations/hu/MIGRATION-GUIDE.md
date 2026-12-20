# Migrációs útmutató — Microsoft Foundry Agent Framework (2026. július)

Ez az útmutató megfelelteti az SDK azon felületét, amelyhez eredetileg a kurzus példái készültek
a Microsoft Agent Framework azon csomagjainak **2026. júliusi migráció**. Minden megfeleltetést és
aláírást az alább látható időpontban ellenőriztünk a telepített csomagok vizsgálatával
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-pillanatkép, nem aktuális API-referencia.** A gyökérszintű `requirements.txt` most újabb
> csomagverziókat választ ki, mint az ebben a rögzített migrációban szereplők. Használd a kurzus környezetéhez, az SDK-hívások frissítése előtt pedig tekintsd meg
> a [jelenlegi Foundry-integrációs referenciát](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> és a [modell-szolgáltatói referenciát](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> az SDK-hívások frissítése előtt. Az alábbi előtte/utána kódrészletek korábbi migrációs példák.

Az aktuális kurzushoz telepítsd a komponenscsomagokat a(z) [requirements.txt](../../requirements.txt).
Különösen ne portold a régi `client.get_toolbox()` hívást az alábbi táblázatból:
használd a [futtatható Toolbox-fogyasztót](../../lesson-6-toolbox/toolbox_agent.py).
A helyi keretrendszerügynökök helyett verziózott ügynökerőforrások esetén vesd össze a
[mentett prompt- és felügyelt harness-példákat](./lesson-2-agent-development/saved-agents/README.md)
a [hosztolt futtatókörnyezettel](./lesson-4-agentdeployment/README.md).

> **Miért fontos ez:** az átnevezéssel **Microsoft Foundryra**, megváltozott a kliensfelület
> a `agent_framework.azure` (régi `AzureAI*` osztályoktól) a **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). A régi, legfelső szintű hosztolt eszközosztályokat
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) eltávolították; a hosztolt
> eszközöket mostantól **az ügyfélből** gyári metódusokon `get_*_tool(...)` keresztül hozzuk létre.

---

## 1. Importálási és kliensleképezés

| Régi (kurzuspéldák) | Új (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ezt adja vissza `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (kliensoldali MCP) | változatlan — továbbra is `from agent_framework import MCPStreamableHTTPTool` |

**A hitelesítési paraméter átnevezése:** a régi kliensek ezt fogadták `async_credential=...`;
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
(nincs szükség kézi csatlakozásra), vagy ha mindenképpen a kliensoldalit kell használnod `MCPStreamableHTTPTool`, csomagold be
egy `asyncio.run(...)` vagy egy `async with` környezetbe.

---

## 6. Speciális felületek a migráció idején

| Képesség | Importálás |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Megfigyelhetőség / kiértékelés** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosztolt ügynökfuttatókörnyezet** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Megjegyzés.** A fenti kódrészletek importálását és aláírásait a 2026. júliusi csomagokkal ellenőriztük.
> A teljes körű végrehajtáshoz Microsoft Foundry-projekt, telepített csevegési
> modell, valamint (fájlkereséshez) feltöltött vektortár is szükséges.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->