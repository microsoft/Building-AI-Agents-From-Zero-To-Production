# Guide to migrate — Microsoft Foundry Agent Framework (July 2026)

Dis guide show how SDK surface wey dem first use write the course samples take map
go meet the Microsoft Agent Framework packages wey dem use for di **July 2026 migration**. Every mapping and
signature wey dey below, dem verify am at dat time by checking the packages wey dem install
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK snapshot, no be current API reference.** The root `requirements.txt` now dey choose newer
> package versions pass the versions wey dis recorded migration use. Use am for the course environment, and check
> the [current Foundry integration reference](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> and [model-provider reference](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> before you update SDK calls. The before/after snippets wey dey below na old migration examples.

For the current course, install the component packages wey dey inside [requirements.txt](../../requirements.txt).
Most important, no carry the old `client.get_toolbox()` call wey dey the table below go port:
use the [Toolbox consumer wey you fit run](../../lesson-6-toolbox/toolbox_agent.py).
For agent resources wey get version, instead of local framework agents, compare the
[examples for saved prompt and managed harness](./lesson-2-agent-development/saved-agents/README.md)
with the [hosted runtime](./lesson-4-agentdeployment/README.md).

> **Why dis one matter:** as dem change the brand to **Microsoft Foundry**, the client surface move
> from `agent_framework.azure` (the old `AzureAI*` classes) go **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Dem remove the old top-level hosted-tool classes
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ; dem remove dem, and hosted
> tools dey get created now **from the client** through `get_*_tool(...)` factory methods.

---

## 1. Import and client mapping

| Old (course samples) | New (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → e return `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (client-side MCP) | no change — still `from agent_framework import MCPStreamableHTTPTool` |

**Credential parameter name don change:** the old clients dey take `async_credential=...`;
`FoundryChatClient` dey take `credential=...`.

---

## 2. Signatures wey dem verify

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

## 3. Before / after — one agent wey get hosted MCP tool

**Before** (`azure-learning-agent.py`):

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

**After** (Microsoft Foundry):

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

## 4. Before / after — hosted file search (vector store)

**Before** (`employee-search-agent.py`):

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

**After**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Old async pattern wey dem don stop to recommend

**Before** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` dem don stop to recommend am. Better use the hosted `client.get_mcp_tool(...)`
(no need connect am by hand)or, if you must use the client-side `MCPStreamableHTTPTool`wrap am
inside `asyncio.run(...)` or one `async with` context.

---

## 6. Advanced surfaces for the time wey dem migrate

| Ability | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observability / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosted-agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Note.** Dem check say these snippets import and signature match the July 2026 packages wey dey above.
> To run am from beginning reach end, you still need Microsoft Foundry project, one deployed chat
> model, and (for file search) one vector store wey get data inside.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->