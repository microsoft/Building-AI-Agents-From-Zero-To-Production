# ವಲಸೆ ಮಾರ್ಗದರ್ಶಿ — Microsoft Foundry Agent Framework (ಜುಲೈ 2026)

ಈ ಮಾರ್ಗದರ್ಶಿ ಕೋರ್ಸ್‌ನ ಮಾದರಿಗಳನ್ನು ಮೂಲತಃ ಬರೆಯಲಾದ SDK ಮೇಲ್ಮೈಯನ್ನು
ಗೆ ಬಳಸಿದ Microsoft Agent Framework ಪ್ಯಾಕೇಜುಗಳಿಗೆ ಹೊಂದಿಸುತ್ತದೆ **ಜುಲೈ 2026ರ ವಲಸೆಗಾಗಿ**. ಪ್ರತಿ ಮ್ಯಾಪಿಂಗ್ ಮತ್ತು
ಸಿಗ್ನೇಚರ್ ಅನ್ನು ಆ ಸಮಯದಲ್ಲಿ ಸ್ಥಾಪಿತ ಪ್ಯಾಕೇಜುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ದೃಢೀಕರಿಸಲಾಗಿದೆ
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK ಸ್ನ್ಯಾಪ್‌ಶಾಟ್, ಪ್ರಸ್ತುತ API ಉಲ್ಲೇಖವಲ್ಲ.** ಮೂಲ `requirements.txt` ಈಗ ಇನ್ನಷ್ಟು ಹೊಸ
> ಪ್ಯಾಕೇಜ್ ಆವೃತ್ತಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡುತ್ತದೆ. ಇದನ್ನು ಕೋರ್ಸ್ ಪರಿಸರಕ್ಕಾಗಿ ಬಳಸಿ, ಮತ್ತು ಸಂಪರ್ಕಿಸಿ
> ಪ್ರಸ್ತುತ [Foundry ಏಕೀಕರಣದ ಉಲ್ಲೇಖವನ್ನು](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ಮತ್ತು [ಮಾದರಿ ಪೂರೈಕೆದಾರರ ಉಲ್ಲೇಖವನ್ನೂ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> ಮುಂಚಿನ/ನಂತರದ ಕೆಳಗಿನ ತುಣುಕುಗಳು ಐತಿಹಾಸಿಕ ವಲಸೆ ಉದಾಹರಣೆಗಳಾಗಿವೆ.

ಪ್ರಸ್ತುತ ಕೋರ್ಸ್‌ಗಾಗಿ, ಇದರಲ್ಲಿ ಘಟಕ ಪ್ಯಾಕೇಜುಗಳನ್ನು ಸ್ಥಾಪಿಸಿ [requirements.txt](../../requirements.txt).
ವಿಶೇಷವಾಗಿ, ಕೆಳಗಿನ ಪಟ್ಟಿಯಲ್ಲಿರುವ ಹಳೆಯ `client.get_toolbox()` ಕರೆಯನ್ನು ಪೋರ್ಟ್ ಮಾಡಬೇಡಿ:
ಬದಲಿಗೆ ಬಳಸಿ [ಚಾಲಿಸಬಹುದಾದ Toolbox ಗ್ರಾಹಕ](../../lesson-6-toolbox/toolbox_agent.py).
ಸ್ಥಳೀಯ framework ಏಜೆಂಟ್‌ಗಳ ಬದಲಿಗೆ ಆವೃತ್ತಿ ಹೊಂದಿರುವ agent ಸಂಪನ್ಮೂಲಗಳಿಗಾಗಿ, ಹೋಲಿಸಿ
[ಉಳಿಸಿದ prompt ಮತ್ತು ನಿರ್ವಹಿತ harness ಉದಾಹರಣೆಗಳು](./lesson-2-agent-development/saved-agents/README.md)
ಜೊತೆಗೆ [ಹೋಸ್ಟ್ ಮಾಡಿದ runtime](./lesson-4-agentdeployment/README.md).

> **ಇದು ಏಕೆ ಮುಖ್ಯ:** ಇದಕ್ಕೆ ಮರುಬ್ರ್ಯಾಂಡಿಂಗ್ ಮಾಡಿದಾಗ **Microsoft Foundry**, ಕ್ಲೈಂಟ್ ಮೇಲ್ಮೈ ಬದಲಾಯಿತು
> ಇಂದ `agent_framework.azure` (ಹಳೆಯ `AzureAI*` ವರ್ಗಗಳಿಂದ) ಗೆ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ಹಳೆಯ ಉನ್ನತ-ಮಟ್ಟದ hosted-tool ವರ್ಗಗಳನ್ನು
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ತೆಗೆದುಹಾಕಲಾಗಿದೆ; hosted
> tools ಈಗ ರಚಿಸಲಾಗುತ್ತವೆ **ಕ್ಲೈಂಟ್‌ನಿಂದ** ಮೂಲಕ `get_*_tool(...)` ಫ್ಯಾಕ್ಟರಿ ವಿಧಾನಗಳು.

---

## 1. ಆಮದು ಮತ್ತು ಕ್ಲೈಂಟ್ ಮ್ಯಾಪಿಂಗ್

| ಹಳೆಯದು (ಕೋರ್ಸ್ ಮಾದರಿಗಳು) | ಹೊಸದು (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ಹಿಂತಿರುಗಿಸುತ್ತದೆ `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (ಕ್ಲೈಂಟ್-ಸೈಡ್ MCP) | ಬದಲಾಗಿಲ್ಲ — ಇನ್ನೂ `from agent_framework import MCPStreamableHTTPTool` |

**ರುಜುವಾತು ನಿಯತಾಂಕದ ಹೆಸರು ಬದಲಾಯಿಸಲಾಗಿದೆ:** ಹಳೆಯ ಕ್ಲೈಂಟ್‌ಗಳು ಸ್ವೀಕರಿಸುತ್ತಿದ್ದವು `async_credential=...`;
`FoundryChatClient` ಸ್ವೀಕರಿಸುತ್ತದೆ `credential=...`.

---

## ಪರಿಶೀಲಿಸಿದ ಸಿಗ್ನೇಚರ್‌ಗಳು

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

## ಮುಂಚೆ / ನಂತರ — hosted MCP tool ಹೊಂದಿರುವ ಒಂದೇ ಏಜೆಂಟ್

**ಮುಂಚೆ** (`azure-learning-agent.py`):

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

**ನಂತರ** (Microsoft Foundry):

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

## 4. ಮುಂಚೆ / ನಂತರ — ಹೋಸ್ಟ್ ಮಾಡಿದ file search (vector store)

**ಮುಂಚೆ** (`employee-search-agent.py`):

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

**ನಂತರ**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ಬಳಕೆಯಿಂದ ತೆಗೆದುಹಾಕಲಾದ async ಮಾದರಿ

**ಮುಂಚೆ** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ಬಳಕೆಯಿಂದ ತೆಗೆದುಹಾಕಲಾಗಿದೆ. ಹೋಸ್ಟ್ ಮಾಡಿದ `client.get_mcp_tool(...)`
(ಕೈಯಾರೆ ಸಂಪರ್ಕಿಸುವ ಅಗತ್ಯವಿಲ್ಲ), ಅಥವಾ ಕ್ಲೈಂಟ್-ಸೈಡ್ ಅನ್ನು ಬಳಸಲೇಬೇಕಾದರೆ `MCPStreamableHTTPTool`, ಅದನ್ನು ಸುತ್ತಿ
ಒಳಗೆ `asyncio.run(...)` ಅಥವಾ ಒಂದು `async with` context.

---

## ವಲಸೆಯ ಸಮಯದಲ್ಲಿನ ಮುಂದುವರಿದ ಮೇಲ್ಮೈಗಳು

| ಸಾಮರ್ಥ್ಯ | ಆಮದು |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ವೀಕ್ಷಣೀಯತೆ / ಮೌಲ್ಯಮಾಪನ** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ಟಿಪ್ಪಣಿ.** ಈ ತುಣುಕುಗಳನ್ನು ಮೇಲಿನ ಜುಲೈ 2026ರ ಪ್ಯಾಕೇಜುಗಳ ವಿರುದ್ಧ ಆಮದು ಮತ್ತು ಸಿಗ್ನೇಚರ್ ಪರಿಶೀಲನೆಗೆ ಒಳಪಡಿಸಲಾಗಿದೆ.
> ಕೊನೆಯಿಂದ ಕೊನೆಯವರೆಗಿನ ಕಾರ್ಯಗತಗೊಳಿಸುವಿಕೆಗೆ ಹೆಚ್ಚುವರಿಯಾಗಿ Microsoft Foundry project, ನಿಯೋಜಿಸಲಾದ chat
> model, ಮತ್ತು (file search ಗಾಗಿ) ದತ್ತಾಂಶ ತುಂಬಿಸಲಾದ vector store ಅಗತ್ಯವಿದೆ.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->