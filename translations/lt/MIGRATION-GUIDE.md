# Perkėlimo vadovas — Microsoft Foundry Agent Framework (2026 m. liepa)

Šiame vadove apžvelgiama SDK sąsaja, kuriai iš pradžių buvo parašyti kurso pavyzdžiai
ir pateikiami atitikmenys Microsoft Agent Framework paketams, naudojamiems **perkelti 2026 m. liepą**. Kiekvienas atitikmuo ir
toliau pateiktas signatūras tuo metu patikrinome išnagrinėję įdiegtus paketus
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK momentinė kopija, o ne dabartinė API nuoroda.** Pagrindiniame projekte `requirements.txt` dabar pasirenkamos naujesnės
> paketų versijos nei šio perkėlimo metu užfiksuotos. Naudokite šį vadovą kurso aplinkoje ir prieš atnaujindami SDK iškvietimus peržiūrėkite
> dabartinę [Foundry integravimo nuorodą](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ir [modelių teikėjų nuorodą](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> „prieš“/„po“ pavyzdžiai toliau yra istoriniai perkėlimo pavyzdžiai.

Dabartiniam kursui įdiekite komponentų paketus, nurodytus faile [requirements.txt](../../requirements.txt).
Visų pirma, neperkelkite senojo `client.get_toolbox()` iškvietimo iš toliau pateiktos lentelės:
naudokite [paleidžiamą „Toolbox“ vartotojo pavyzdį](../../lesson-6-toolbox/toolbox_agent.py).
Jei jums reikia versijuojamų agentų išteklių, o ne vietinių karkaso agentų, palyginkite
[išsaugoto raginimo ir valdomo vykdymo aplinkos pavyzdžius](./lesson-2-agent-development/saved-agents/README.md)
su [priglobta vykdymo aplinka](./lesson-4-agentdeployment/README.md).

> **Kodėl tai svarbu:** pakeitus prekės ženklą į **Microsoft Foundry**, pasikeitė kliento sąsaja
> iš `agent_framework.azure` (senųjų `AzureAI*` klasių) į **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Senosios aukščiausio lygmens priglobtų įrankių klasės
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) buvo pašalintos; priglobti
> įrankiai dabar kuriami **iš kliento** naudojant `get_*_tool(...)` gamyklinius metodus.

---

## 1. Importavimo ir kliento atitikmenys

| Seni (kurso pavyzdžiai) | Nauji (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → grąžina `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (kliento MCP) | nepakitęs — vis dar `from agent_framework import MCPStreamableHTTPTool` |

**Pervadintas kredencialo parametras:** senieji klientai priimdavo `async_credential=...`;
`FoundryChatClient` priima `credential=...`.

---

## 2. Patikrintos signatūros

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

## 3. Prieš / ir po — vienas agentas su priglobtu MCP įrankiu

**Prieš** (`azure-learning-agent.py`):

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

## 4. Prieš / ir po — priglobta failų paieška (vektorių saugykla)

**Prieš** (`employee-search-agent.py`):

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

## 5. Nebenaudojamas asinchroninis šablonas

**Prieš** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` nebenaudojamas. Pirmenybę teikite priglobtam `client.get_mcp_tool(...)`
(nereikia jungtis rankiniu būdu), arba, jei būtina naudoti kliento pusės `MCPStreamableHTTPTool`, apgaubkite jį
į `asyncio.run(...)` arba `async with` kontekstą.

---

## 6. Išplėstinės sąsajos perkėlimo metu

| Galimybė | Importas |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry atmintis** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Stebėsena / vertinimas** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Priglobtų agentų vykdymo aplinka** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Pastaba.** Šie pavyzdžiai buvo patikrinti pagal importus ir signatūras, naudojant pirmiau nurodytus 2026 m. liepos paketus.
> Be to, norint atlikti vykdymą nuo pradžios iki galo, reikia Microsoft Foundry projekto, įdiegto pokalbių
> modelio ir (failų paieškai) užpildytos vektorių saugyklos.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->