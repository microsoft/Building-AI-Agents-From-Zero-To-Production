# Gabay sa paglilipat — Microsoft Foundry Agent Framework (Hulyo 2026)

Itinatapat ng gabay na ito ang surface ng SDK na orihinal na pinagsulatan ng mga sample ng kurso
sa mga package ng Microsoft Agent Framework na ginagamit para sa **paglilipat noong Hulyo 2026**. Ang bawat pagtutumbas at
lagda sa ibaba ay napatunayan noon sa pamamagitan ng pagsisiyasat sa mga naka-install na package
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Snapshot ng SDK, hindi kasalukuyang sanggunian ng API.** Ang root `requirements.txt` ay pumipili na ngayon ng mas bagong
> mga bersyon ng package kaysa sa naitalang paglilipat na ito. Gamitin ito para sa kapaligiran ng kurso, at sumangguni sa
> sa [kasalukuyang sanggunian sa integrasyon ng Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> at [sanggunian ng provider ng modelo](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> bago i-update ang mga tawag sa SDK. Ang mga halimbawa ng paglilipat mula sa luma/tungo sa bago sa ibaba ay mga makasaysayang halimbawa.

Para sa kasalukuyang kurso, i-install ang mga component package sa [requirements.txt](../../requirements.txt).
Sa partikular, huwag ilipat ang lumang `client.get_toolbox()` tawag mula sa talahanayan sa ibaba:
gamitin ang [naisasagawang Toolbox consumer](../../lesson-6-toolbox/toolbox_agent.py).
Para sa mga resource ng agent na may bersyon sa halip na mga lokal na agent ng framework, ihambing ang
[mga halimbawa ng naka-save na prompt at pinamamahalaang harness](./lesson-2-agent-development/saved-agents/README.md)
sa [naka-host na runtime](./lesson-4-agentdeployment/README.md).

> **Bakit ito mahalaga:** kasabay ng pagpapalit ng pangalan sa **Microsoft Foundry**, nagbago ang surface ng client
> mula sa `agent_framework.azure` (mga lumang `AzureAI*` klase) tungo sa **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Ang mga lumang top-level na klase ng hosted tool
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ay inalis; ang mga naka-host na
> tool ay nililikha na ngayon **mula sa client** sa pamamagitan ng `get_*_tool(...)` mga factory method.

---

## 1. Pagmamapa ng import at client

| Luma (mga sample ng kurso) | Bago (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → nagbabalik ng `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP sa panig ng client) | hindi nagbago — nananatiling `from agent_framework import MCPStreamableHTTPTool` |

**Pinalitan ang pangalan ng parameter ng credential:** tumatanggap noon ang mga lumang client ng `async_credential=...`;
`FoundryChatClient` tumatanggap ng `credential=...`.

---

## 2. Mga napatunayang lagda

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

## 3. Bago / at pagkatapos — iisang agent na may naka-host na MCP tool

**Bago** (`azure-learning-agent.py`):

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

**Pagkatapos** (Microsoft Foundry):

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

## 4. Bago / at pagkatapos — paghahanap sa naka-host na file (vector store)

**Bago** (`employee-search-agent.py`):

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

**Pagkatapos**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Hindi na inirerekomendang async pattern

**Bago** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ay hindi na inirerekomenda. Mas piliin ang naka-host na `client.get_mcp_tool(...)`
(walang manu-manong pagkonekta), o kung kailangan mong gamitin ang nasa panig ng client `MCPStreamableHTTPTool`, balutin ito
sa `asyncio.run(...)` o isang `async with` konteksto.

---

## 6. Mga advanced na surface noong panahon ng paglilipat

| Kakayahan | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime ng naka-host na agent** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Paalala.** Napatunayan ang mga snippet na ito para sa import at lagda gamit ang mga package sa itaas noong Hulyo 2026.
> Nangangailangan din ang end-to-end na pagpapatakbo ng Microsoft Foundry project, isang naka-deploy na chat
> modelo, at (para sa paghahanap ng file) isang napunong vector store.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->