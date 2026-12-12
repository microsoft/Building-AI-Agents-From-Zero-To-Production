# ਮਾਈਗ੍ਰੇਸ਼ਨ ਗਾਈਡ — Microsoft Foundry Agent Framework (ਜੁਲਾਈ 2026)

ਇਹ ਗਾਈਡ SDK ਦੀ ਉਸ ਸਤਹ ਨੂੰ ਮੌਜੂਦਾ ਪੈਕੇਜਾਂ ਨਾਲ ਮਿਲਾਉਂਦੀ ਹੈ ਜਿਸ ਦੇ ਆਧਾਰ 'ਤੇ ਕੋਰਸ ਦੇ ਨਮੂਨੇ ਮੂਲ ਰੂਪ ਵਿੱਚ ਲਿਖੇ ਗਏ ਸਨ
Microsoft Agent Framework ਪੈਕੇਜਾਂ ਵਿੱਚ **ਜੁਲਾਈ 2026 ਦੀ ਮਾਈਗ੍ਰੇਸ਼ਨ**. ਹਰ ਮੈਪਿੰਗ ਅਤੇ
ਹੇਠਾਂ ਦਿੱਤੇ ਸਿਗਨੇਚਰਾਂ ਦੀ ਉਸ ਸਮੇਂ ਇੰਸਟਾਲ ਕੀਤੇ ਪੈਕੇਜਾਂ ਦੀ ਜਾਂਚ ਕਰਕੇ ਪੁਸ਼ਟੀ ਕੀਤੀ ਗਈ ਸੀ
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK ਸਨੈਪਸ਼ਾਟ, ਮੌਜੂਦਾ API ਹਵਾਲਾ ਨਹੀਂ.** ਰੂਟ `requirements.txt` ਹੁਣ ਹੋਰ ਨਵੇਂ
> ਪੈਕੇਜ ਵਰਜਨ ਚੁਣਦਾ ਹੈ। ਇਸਨੂੰ ਕੋਰਸ ਦੇ ਵਾਤਾਵਰਣ ਲਈ ਵਰਤੋ, ਅਤੇ ਸਲਾਹ ਲਓ
> ਮੌਜੂਦਾ [Foundry ਏਕੀਕਰਨ ਦਾ ਹਵਾਲਾ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ਅਤੇ [ਮਾਡਲ-ਪ੍ਰਦਾਤਾ ਦਾ ਹਵਾਲਾ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> ਹੇਠਾਂ ਦਿੱਤੇ ਪਹਿਲਾਂ/ਬਾਅਦ ਵਾਲੇ ਕੋਡ ਨਮੂਨੇ ਇਤਿਹਾਸਕ ਮਾਈਗ੍ਰੇਸ਼ਨ ਉਦਾਹਰਨਾਂ ਹਨ।

ਮੌਜੂਦਾ ਕੋਰਸ ਲਈ, ਕੰਪੋਨੈਂਟ ਪੈਕੇਜ ਇੱਥੇ ਇੰਸਟਾਲ ਕਰੋ [requirements.txt](../../requirements.txt).
ਖ਼ਾਸ ਤੌਰ 'ਤੇ, ਪੁਰਾਣੀ `client.get_toolbox()` ਕਾਲ ਨੂੰ ਹੇਠਾਂ ਦਿੱਤੀ ਸਾਰਣੀ ਤੋਂ ਨਾ ਲਿਆਓ:
ਇਸਦੀ ਵਰਤੋਂ ਕਰੋ [ਚੱਲਣਯੋਗ Toolbox ਖਪਤਕਾਰ](../../lesson-6-toolbox/toolbox_agent.py).
ਸਥਾਨਕ ਫਰੇਮਵਰਕ ਏਜੰਟਾਂ ਦੀ ਬਜਾਏ ਵਰਜਨ ਵਾਲੇ ਏਜੰਟ ਸਰੋਤਾਂ ਲਈ, ਤੁਲਨਾ ਕਰੋ
[ਸੰਭਾਲੇ ਹੋਏ ਪ੍ਰੋਂਪਟ ਅਤੇ ਪ੍ਰਬੰਧਿਤ ਹਾਰਨੈੱਸ ਦੀਆਂ ਉਦਾਹਰਨਾਂ ਦੀ](./lesson-2-agent-development/saved-agents/README.md)
ਨਾਲ [ਹੋਸਟ ਕੀਤੇ ਰਨਟਾਈਮ](./lesson-4-agentdeployment/README.md).

> **ਇਹ ਕਿਉਂ ਮਹੱਤਵਪੂਰਨ ਹੈ:** ਨਵਾਂ ਬ੍ਰਾਂਡ ਨਾਮ **Microsoft Foundry**, ਦੇ ਨਾਲ, ਕਲਾਇੰਟ ਦੀ ਸਤਹ ਬਦਲ ਗਈ
> ਤੋਂ `agent_framework.azure` (ਪੁਰਾਣੀਆਂ `AzureAI*` ਕਲਾਸਾਂ) ਵੱਲ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ਪੁਰਾਣੀਆਂ ਉੱਚ-ਪੱਧਰੀ ਹੋਸਟ ਕੀਤੇ-ਟੂਲ ਕਲਾਸਾਂ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ਹਟਾ ਦਿੱਤੀਆਂ ਗਈਆਂ; ਹੋਸਟ ਕੀਤੇ
> ਟੂਲ ਹੁਣ ਬਣਾਏ ਜਾਂਦੇ ਹਨ **ਕਲਾਇੰਟ ਤੋਂ** ਫੈਕਟਰੀ `get_*_tool(...)` ਤਰੀਕਿਆਂ ਰਾਹੀਂ।

---

## 1. ਇੰਪੋਰਟ ਅਤੇ ਕਲਾਇੰਟ ਮੈਪਿੰਗ

| ਪੁਰਾਣੇ (ਕੋਰਸ ਦੇ ਨਮੂਨੇ) | ਨਵਾਂ (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ਵਾਪਸ ਕਰਦਾ ਹੈ `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (ਕਲਾਇੰਟ-ਸਾਈਡ MCP) | ਬਿਨਾਂ ਬਦਲਾਅ — ਅਜੇ ਵੀ `from agent_framework import MCPStreamableHTTPTool` |

**ਕ੍ਰੈਡੈਂਸ਼ਲ ਪੈਰਾਮੀਟਰ ਦਾ ਨਾਮ ਬਦਲਿਆ ਗਿਆ:** ਪੁਰਾਣੇ ਕਲਾਇੰਟਾਂ ਵਿੱਚ ਸੀ `async_credential=...`;
`FoundryChatClient` ਵਿੱਚ ਹੈ `credential=...`.

---

## 2. ਪੁਸ਼ਟੀ ਕੀਤੇ ਸਿਗਨੇਚਰ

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

## 3. ਪਹਿਲਾਂ / ਬਾਅਦ — ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਵਾਲਾ ਇੱਕ ਏਜੰਟ

**ਪਹਿਲਾਂ** (`azure-learning-agent.py`):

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

**ਬਾਅਦ** (Microsoft Foundry):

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

## 4. ਪਹਿਲਾਂ / ਬਾਅਦ — ਹੋਸਟ ਕੀਤੀ ਫ਼ਾਈਲ ਖੋਜ (ਵੈਕਟਰ ਸਟੋਰ)

**ਪਹਿਲਾਂ** (`employee-search-agent.py`):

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

**ਬਾਅਦ**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. ਅਸਮਕਾਲੀ ਪੈਟਰਨ, ਜਿਸਦੀ ਵਰਤੋਂ ਬੰਦ ਕੀਤੀ ਗਈ ਹੈ

**ਪਹਿਲਾਂ** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ਦੀ ਵਰਤੋਂ ਬੰਦ ਕੀਤੀ ਗਈ ਹੈ। ਹੋਸਟ ਕੀਤੇ `client.get_mcp_tool(...)`
(ਨੂੰ ਤਰਜੀਹ ਦਿਓ; ਹੱਥੀਂ ਕਨੈਕਟ ਕਰਨ ਦੀ ਲੋੜ ਨਹੀਂ)ਜਾਂ ਜੇ ਤੁਹਾਨੂੰ ਕਲਾਇੰਟ-ਸਾਈਡ ਵਰਤਣਾ ਹੀ ਪਵੇ `MCPStreamableHTTPTool`ਤਾਂ ਇਸਨੂੰ ਲਪੇਟੋ
ਵਿੱਚ `asyncio.run(...)` ਜਾਂ ਕਿਸੇ `async with` ਸੰਦਰਭ ਵਿੱਚ।

---

## 6. ਮਾਈਗ੍ਰੇਸ਼ਨ ਵੇਲੇ ਉੱਨਤ ਸਤਹਾਂ

| ਸਮਰੱਥਾ | ਇੰਪੋਰਟ |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ਨਿਰੀਖਣਯੋਗਤਾ / ਮੁਲਾਂਕਣ** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਰਨਟਾਈਮ** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ਨੋਟ.** ਇਨ੍ਹਾਂ ਕੋਡ ਨਮੂਨਿਆਂ ਦੀ ਉੱਪਰ ਦਿੱਤੇ ਜੁਲਾਈ 2026 ਦੇ ਪੈਕੇਜਾਂ ਦੇ ਮੁਕਾਬਲੇ ਇੰਪੋਰਟ ਅਤੇ ਸਿਗਨੇਚਰ ਪੱਧਰ 'ਤੇ ਪੁਸ਼ਟੀ ਕੀਤੀ ਗਈ ਸੀ।
> ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਚਲਾਉਣ ਲਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ, ਤੈਨਾਤ ਕੀਤਾ ਹੋਇਆ ਚੈਟ
> ਮਾਡਲ, ਅਤੇ (ਫ਼ਾਈਲ ਖੋਜ ਲਈ) ਭਰਿਆ ਹੋਇਆ ਵੈਕਟਰ ਸਟੋਰ ਲੋੜੀਂਦਾ ਹੈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->