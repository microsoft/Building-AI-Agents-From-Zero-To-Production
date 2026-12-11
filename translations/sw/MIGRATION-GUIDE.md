# Mwongozo wa Uhamishaji — Microsoft Foundry Agent Framework (Julai 2026)

Mwongozo huu unaoanisha sehemu za SDK ambazo sampuli za kozi ziliandikwa awali kwa kuzingatia
na vifurushi vya Microsoft Agent Framework vinavyotumiwa kwa **uhamishaji wa Julai 2026**. Kila ulinganifu na
sahihi zilithibitishwa wakati huo kwa kukagua vifurushi vilivyosakinishwa
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Muhtasari wa SDK, si marejeleo ya API ya sasa.** Faili kuu `requirements.txt` sasa huchagua matoleo mapya zaidi ya vifurushi
> kuliko uhamishaji huu uliorekodiwa. Itumie kwa mazingira ya kozi, na urejee
> kwenye [marejeleo ya sasa ya ujumuishaji wa Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> na [marejeleo ya watoa huduma za modeli](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> kabla ya kusasisha miito ya SDK. Vijisehemu vya kabla ya/baada vilivyo hapa chini ni mifano ya kihistoria ya uhamishaji.

Kwa kozi ya sasa, sakinisha vifurushi vya vipengele katika [requirements.txt](../../requirements.txt).
Hasa, usihamishe `client.get_toolbox()` mwito wa zamani kutoka kwenye jedwali hapa chini:
tumia [mteja wa Toolbox unaoweza kuendeshwa](../../lesson-6-toolbox/toolbox_agent.py).
Kwa rasilimali za agent zenye matoleo badala ya agent za framework za ndani, linganisha
[mifano ya prompt zilizohifadhiwa na harness zinazodhibitiwa](./lesson-2-agent-development/saved-agents/README.md)
na [runtime iliyopangishwa](./lesson-4-agentdeployment/README.md).

> **Kwa nini hili ni muhimu:** pamoja na kubadilishwa kwa jina kuwa **Microsoft Foundry**, uso wa mteja ulihamia
> kutoka `agent_framework.azure` (za zamani `AzureAI*` madarasa) kwenda **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Madarasa ya zamani ya zana zilizopangishwa katika kiwango cha juu
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) yaliondolewa; zana zilizopangishwa
> sasa huundwa **kutoka kwa mteja** kupitia `get_*_tool(...)` mbinu za kiwandani.

---

## 1. Ulinganifu wa uingizaji na mteja

| Ya zamani (sampuli za kozi) | Mpya (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → hurudisha `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP ya upande wa mteja) | bila mabadiliko — bado `from agent_framework import MCPStreamableHTTPTool` |

**Kigezo cha kitambulisho kimepewa jina jipya:** wateja wa zamani walipokea `async_credential=...`;
`FoundryChatClient` hupokea `credential=...`.

---

## 2. Saini zilizothibitishwa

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

## 3. Kabla / baada — agent moja yenye zana ya MCP iliyopangishwa

**Kabla** (`azure-learning-agent.py`):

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

**Baada** (Microsoft Foundry):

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

## 4. Kabla / baada — utafutaji wa faili uliopangishwa (hifadhi ya vekta)

**Kabla** (`employee-search-agent.py`):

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

**Baada**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Muundo wa async uliopitwa na wakati

**Kabla** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` umepitwa na wakati. Pendelea ile iliyopangishwa `client.get_mcp_tool(...)`
(hakuna muunganisho wa mkono), au ikiwa ni lazima utumie ya upande wa mteja `MCPStreamableHTTPTool`, ifunge
ndani ya `asyncio.run(...)` au muktadha wa `async with` .

---

## 6. Vipengele vya hali ya juu wakati wa uhamishaji

| Uwezo | Uingizaji |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Uangalizi / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **runtime ya agent iliyopangishwa** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Kumbuka.** Vijisehemu hivi vilithibitishwa kwa uingizaji na sahihi dhidi ya vifurushi vya Julai 2026 vilivyo hapo juu.
> Uendeshaji wa mwisho hadi mwisho pia unahitaji mradi wa Microsoft Foundry, chat
> modeli, na (kwa utafutaji wa faili) hifadhi ya vekta iliyo na data.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->