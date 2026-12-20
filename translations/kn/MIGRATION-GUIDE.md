# ವಲಸೆ ಮಾರ್ಗದರ್ಶಿ — Microsoft Foundry Agent Framework (ಜುಲೈ 2026)

ಈ ಮಾರ್ಗದರ್ಶಿ, ಕೋರ್ಸ್‌ನ ಮಾದರಿಗಳು ಮೂಲತಃ ಅವಲಂಬಿಸಿದ್ದ SDK ಮೇಲ್ಮೈಯನ್ನು
ಇದರಲ್ಲಿ ಬಳಸಲಾದ Microsoft Agent Framework ಪ್ಯಾಕೇಜ್‌ಗಳಿಗೆ **ಜುಲೈ 2026ರ ವಲಸೆಗೆ**. ಪ್ರತಿಯೊಂದು ಹೊಂದಾಣಿಕೆ ಮತ್ತು
ಕೆಳಗಿನ ಸಹಿಯನ್ನು ಆ ಸಮಯದಲ್ಲಿ ಸ್ಥಾಪಿಸಲಾದ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸುವ ಮೂಲಕ ದೃಢೀಕರಿಸಲಾಗಿದೆ
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK ಸ್ನ್ಯಾಪ್‌ಶಾಟ್, ಪ್ರಸ್ತುತ API ಉಲ್ಲೇಖವಲ್ಲ.** ರೂಟ್ `requirements.txt` ಈಗ ಹೊಸ
> ಪ್ಯಾಕೇಜ್ ಆವೃತ್ತಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡುತ್ತದೆ. ಕೋರ್ಸ್ ಪರಿಸರಕ್ಕಾಗಿ ಇದನ್ನೇ ಬಳಸಿ, ಮತ್ತು
> ಹಾಗೂ [ಪ್ರಸ್ತುತ Foundry ಏಕೀಕರಣ ಉಲ್ಲೇಖವನ್ನು](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ಮತ್ತು [ಮಾದರಿ-ಒದಗಿಸುವವರ ಉಲ್ಲೇಖವನ್ನು](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK ಕರೆಗಳನ್ನು ನವೀಕರಿಸುವ ಮೊದಲು ನೋಡಿ. ಕೆಳಗಿನ ಹಿಂದಿನ/ನಂತರದ ತುಣುಕುಗಳು ಐತಿಹಾಸಿಕ ವಲಸೆ ಉದಾಹರಣೆಗಳಾಗಿವೆ.

ಪ್ರಸ್ತುತ ಕೋರ್ಸ್‌ಗಾಗಿ, ಘಟಕ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಇಲ್ಲಿ ಸ್ಥಾಪಿಸಿ [requirements.txt](../../requirements.txt).
ವಿಶೇಷವಾಗಿ, ಕೆಳಗಿನ ಪಟ್ಟಿಯಲ್ಲಿರುವ ಹಳೆಯ `client.get_toolbox()` ಕರೆ ಅನ್ನು ಪೋರ್ಟ್ ಮಾಡಬೇಡಿ:
ಬಳಸಿ [ಚಲಾಯಿಸಬಹುದಾದ Toolbox ಗ್ರಾಹಕವನ್ನು](../../lesson-6-toolbox/toolbox_agent.py).
ಸ್ಥಳೀಯ ಫ್ರೇಮ್‌ವರ್ಕ್ ಏಜೆಂಟ್‌ಗಳ ಬದಲಿಗೆ ಆವೃತ್ತಿ ಹೊಂದಿದ ಏಜೆಂಟ್ ಸಂಪನ್ಮೂಲಗಳಿಗಾಗಿ, ಇವುಗಳನ್ನು ಹೋಲಿಸಿ
[ಉಳಿಸಿದ ಪ್ರಾಂಪ್ಟ್ ಮತ್ತು ನಿರ್ವಹಿತ ಹಾರ್ನೆಸ್ ಉದಾಹರಣೆಗಳನ್ನು](./lesson-2-agent-development/saved-agents/README.md)
ಇದರೊಂದಿಗೆ [ಹೋಸ್ಟ್ ಮಾಡಿದ ರನ್‌ಟೈಮ್ ಅನ್ನು](./lesson-4-agentdeployment/README.md).

> **ಇದು ಏಕೆ ಮುಖ್ಯ:** ಮರುಬ್ರ್ಯಾಂಡಿಂಗ್‌ನೊಂದಿಗೆ **Microsoft Foundry ಗೆ**, ಕ್ಲೈಂಟ್ ಮೇಲ್ಮೈ ಬದಲಾಯಿತು
> ಇಂದ `agent_framework.azure` (ಹಳೆಯ `AzureAI*` ಕ್ಲಾಸ್‌ಗಳಿಂದ) ಗೆ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ಹಳೆಯ ಉನ್ನತ-ಮಟ್ಟದ ಹೋಸ್ಟ್ ಮಾಡಿದ-ಟೂಲ್ ಕ್ಲಾಸ್‌ಗಳನ್ನು ತೆಗೆದುಹಾಕಲಾಗಿದೆ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ತೆಗೆದುಹಾಕಲಾಯಿತು; ಹೋಸ್ಟ್ ಮಾಡಿದ
> ಟೂಲ್‌ಗಳನ್ನು ಈಗ ರಚಿಸಲಾಗುತ್ತದೆ **ಕ್ಲೈಂಟ್‌ನಿಂದ** ಇವುಗಳ ಮೂಲಕ `get_*_tool(...)` ಫ್ಯಾಕ್ಟರಿ ವಿಧಾನಗಳನ್ನು.

---

## 1. ಆಮದು ಮತ್ತು ಕ್ಲೈಂಟ್ ಹೊಂದಾಣಿಕೆ

| ಹಳೆಯದು (ಕೋರ್ಸ್ ಮಾದರಿಗಳು) | ಹೊಸದು (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ಹಿಂತಿರುಗಿಸುತ್ತದೆ `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` ((ಕ್ಲೈಂಟ್-ಬದಿಯ MCP)) | ಬದಲಾವಣೆಯಿಲ್ಲ — ಇನ್ನೂ `from agent_framework import MCPStreamableHTTPTool` |

**ಪ್ರಮಾಣಪತ್ರ ಪ್ಯಾರಾಮೀಟರ್‌ಗೆ ಮರುಹೆಸರಿಸಲಾಗಿದೆ:** ಹಳೆಯ ಕ್ಲೈಂಟ್‌ಗಳು ಸ್ವೀಕರಿಸುತ್ತಿದ್ದವು `async_credential=...`;
`FoundryChatClient` ಸ್ವೀಕರಿಸುತ್ತದೆ `credential=...`.

---

## 2. ದೃಢೀಕರಿಸಿದ ಸಹಿಗಳು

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

## 3. ಹಿಂದಿನದು / ನಂತರದದು — ಹೋಸ್ಟ್ ಮಾಡಿದ MCP ಟೂಲ್‌ನೊಂದಿಗಿನ ಒಂದೇ ಏಜೆಂಟ್

**ಹಿಂದಿನದು** (`azure-learning-agent.py`):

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

**ನಂತರದದು** (Microsoft Foundry):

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

## 4. ಹಿಂದಿನದು / ನಂತರದದು — ಹೋಸ್ಟ್ ಮಾಡಿದ ಫೈಲ್ ಹುಡುಕಾಟ (ವೆಕ್ಟರ್ ಸ್ಟೋರ್)

**ಹಿಂದಿನದು** (`employee-search-agent.py`):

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

**ನಂತರದದು**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. ಅಸಮ್ಮತಿಗೊಳಿಸಲಾದ ಅಸಮಕಾಲಿಕ ಮಾದರಿ

**ಹಿಂದಿನದು** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ಅಸಮ್ಮತಿಗೊಳಿಸಲಾಗಿದೆ. ಹೋಸ್ಟ್ ಮಾಡಿದುದನ್ನು ಬಳಸುವುದು ಉತ್ತಮ `client.get_mcp_tool(...)`
((ಹಸ್ತಚಾಲಿತ ಸಂಪರ್ಕ ಅಗತ್ಯವಿಲ್ಲ)), ಅಥವಾ ಕ್ಲೈಂಟ್-ಬದಿಯುದನ್ನು ಬಳಸಲೇಬೇಕಾದರೆ `MCPStreamableHTTPTool`, ಅದನ್ನು ಸುತ್ತಿ
ಇದರಲ್ಲಿ `asyncio.run(...)` ಅಥವಾ ಒಂದು `async with` ಸಂದರ್ಭದಲ್ಲಿ.

---

## 6. ವಲಸೆಯ ಸಮಯದಲ್ಲಿನ ಸುಧಾರಿತ ಮೇಲ್ಮೈಗಳು

| ಸಾಮರ್ಥ್ಯ | ಆಮದು |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ಗಮನಿಸಬಹುದಾದಿಕೆ / ಮೌಲ್ಯಮಾಪನ** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ರನ್‌ಟೈಮ್** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ಟಿಪ್ಪಣಿ.** ಮೇಲಿನ ಜುಲೈ 2026ರ ಪ್ಯಾಕೇಜ್‌ಗಳ ವಿರುದ್ಧ ಈ ತುಣುಕುಗಳ ಆಮದು ಮತ್ತು ಸಹಿಗಳನ್ನು ದೃಢೀಕರಿಸಲಾಗಿದೆ.
> ಎಂಡ್-ಟು-ಎಂಡ್ ಕಾರ್ಯಗತಗೊಳಿಸುವಿಕೆಗೆ ಹೆಚ್ಚುವರಿಯಾಗಿ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್, ನಿಯೋಜಿಸಲಾದ ಚಾಟ್
> ಮಾದರಿ ಮತ್ತು (ಫೈಲ್ ಹುಡುಕಾಟಕ್ಕಾಗಿ) ಡೇಟಾ ತುಂಬಿದ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ಅಗತ್ಯವಿದೆ.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->