# ਮਾਈਗ੍ਰੇਸ਼ਨ ਗਾਈਡ — Microsoft Foundry Agent Framework (ਜੁਲਾਈ 2026)

ਇਹ ਗਾਈਡ SDK ਦੀ ਉਸ ਸਤਹ ਨੂੰ ਮੈਪ ਕਰਦੀ ਹੈ ਜਿਸ ਦੇ ਮੁਤਾਬਕ ਕੋਰਸ ਦੇ ਨਮੂਨੇ ਮੂਲ ਰੂਪ ਵਿੱਚ ਲਿਖੇ ਗਏ ਸਨ
Microsoft Agent Framework ਪੈਕੇਜਾਂ ਵੱਲ **ਜੁਲਾਈ 2026 ਦੀ ਮਾਈਗ੍ਰੇਸ਼ਨ**. ਹਰ ਮੈਪਿੰਗ ਅਤੇ
ਹੇਠਾਂ ਦਿੱਤੇ ਸਿਗਨੇਚਰ ਉਸ ਸਮੇਂ ਇੰਸਟਾਲ ਕੀਤੇ ਪੈਕੇਜਾਂ ਦੀ ਜਾਂਚ ਕਰਕੇ ਤਸਦੀਕ ਕੀਤੇ ਗਏ ਸਨ
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK ਦਾ ਸਨੈਪਸ਼ਾਟ, ਮੌਜੂਦਾ API ਹਵਾਲਾ ਨਹੀਂ.** ਰੂਟ `requirements.txt` ਹੁਣ ਹੋਰ ਨਵੇਂ ਵਰਜਨਾਂ ਦੀ ਚੋਣ ਕਰਦਾ ਹੈ
> ਇਸ ਦਰਜ ਕੀਤੀ ਮਾਈਗ੍ਰੇਸ਼ਨ ਨਾਲੋਂ ਨਵੇਂ ਪੈਕੇਜ ਵਰਜਨਾਂ ਦੀ। ਇਸਨੂੰ ਕੋਰਸ ਦੇ ਵਾਤਾਵਰਨ ਲਈ ਵਰਤੋ, ਅਤੇ ਸਲਾਹ ਲਈ ਵੇਖੋ
> ਮੌਜੂਦਾ [Foundry ਇੰਟੀਗ੍ਰੇਸ਼ਨ ਹਵਾਲਾ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ਅਤੇ [ਮਾਡਲ-ਪ੍ਰਦਾਤਾ ਹਵਾਲਾ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK ਕਾਲਾਂ ਨੂੰ ਅੱਪਡੇਟ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ। ਹੇਠਾਂ ਦਿੱਤੇ ਪਹਿਲਾਂ ਵਾਲੇ/ਬਾਅਦ ਵਾਲੇ ਸਨਿੱਪਟ ਇਤਿਹਾਸਕ ਮਾਈਗ੍ਰੇਸ਼ਨ ਦੀਆਂ ਉਦਾਹਰਨਾਂ ਹਨ।

ਮੌਜੂਦਾ ਕੋਰਸ ਲਈ, ਕੰਪੋਨੈਂਟ ਪੈਕੇਜ ਇੱਥੇ ਇੰਸਟਾਲ ਕਰੋ [requirements.txt](../../requirements.txt).
ਖਾਸ ਤੌਰ 'ਤੇ, ਪੁਰਾਣੀ `client.get_toolbox()` ਕਾਲ ਨੂੰ ਹੇਠਾਂ ਦਿੱਤੀ ਸਾਰਣੀ ਤੋਂ ਨਾ ਲਿਆਓ:
ਵਰਤੋ [ਚੱਲਣਯੋਗ Toolbox ਖਪਤਕਾਰ](../../lesson-6-toolbox/toolbox_agent.py).
ਸਥਾਨਕ ਫਰੇਮਵਰਕ ਏਜੰਟਾਂ ਦੀ ਬਜਾਏ ਵਰਜਨ-ਨਿਯੰਤਰਿਤ ਏਜੰਟ ਸਰੋਤਾਂ ਲਈ, ਤੁਲਨਾ ਕਰੋ
[ਸੰਭਾਲੇ ਪ੍ਰੌਂਪਟ ਅਤੇ ਪ੍ਰਬੰਧਿਤ ਹਾਰਨੈੱਸ ਦੀਆਂ ਉਦਾਹਰਨਾਂ ਦੀ](./lesson-2-agent-development/saved-agents/README.md)
ਨਾਲ [ਹੋਸਟ ਕੀਤਾ ਰਨਟਾਈਮ](./lesson-4-agentdeployment/README.md).

> **ਇਹ ਕਿਉਂ ਮਹੱਤਵਪੂਰਨ ਹੈ:** ਨਾਂ ਬਦਲ ਕੇ **Microsoft Foundry**, ਕਲਾਇੰਟ ਦੀ ਸਤਹ ਬਦਲ ਗਈ
> ਤੋਂ `agent_framework.azure` (ਪੁਰਾਣੀਆਂ `AzureAI*` ਕਲਾਸਾਂ) ਵੱਲ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). ਪੁਰਾਣੀਆਂ ਉੱਚ-ਪੱਧਰੀ ਹੋਸਟ ਕੀਤੇ-ਟੂਲ ਕਲਾਸਾਂ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ਹਟਾ ਦਿੱਤੀਆਂ ਗਈਆਂ; ਹੋਸਟ ਕੀਤੇ
> ਟੂਲ ਹੁਣ ਬਣਾਏ ਜਾਂਦੇ ਹਨ **ਕਲਾਇੰਟ ਤੋਂ** ਰਾਹੀਂ `get_*_tool(...)` ਫੈਕਟਰੀ ਵਿਧੀਆਂ।

---

## 1. ਇੰਪੋਰਟ ਅਤੇ ਕਲਾਇੰਟ ਮੈਪਿੰਗ

| ਪੁਰਾਣੇ (ਕੋਰਸ ਦੇ ਨਮੂਨੇ) | ਨਵੇਂ (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ਵਾਪਸ ਕਰਦਾ ਹੈ `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (ਕਲਾਇੰਟ-ਪਾਸੇ ਦਾ MCP) | ਅਣਬਦਲਿਆ — ਹਾਲੇ ਵੀ `from agent_framework import MCPStreamableHTTPTool` |

**ਕ੍ਰੈਡੈਂਸ਼ਲ ਪੈਰਾਮੀਟਰ ਦਾ ਨਾਂ ਬਦਲਿਆ:** ਪੁਰਾਣੇ ਕਲਾਇੰਟ ਲੈਂਦੇ ਸਨ `async_credential=...`;
`FoundryChatClient` ਲੈਂਦਾ ਹੈ `credential=...`.

---

## 2. ਤਸਦੀਕ ਕੀਤੇ ਸਿਗਨੇਚਰ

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

## 3. ਪਹਿਲਾਂ / ਬਾਅਦ — ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਵਾਲਾ ਇੱਕੋ ਏਜੰਟ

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

## 4. ਪਹਿਲਾਂ / ਬਾਅਦ — ਹੋਸਟ ਕੀਤੀ ਫਾਈਲ ਖੋਜ (ਵੈਕਟਰ ਸਟੋਰ)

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

## 5. ਅਸਮਰਥਿਤ ਅਸਿੰਕ ਪੈਟਰਨ

**ਪਹਿਲਾਂ** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ਅਸਮਰਥਿਤ ਹੈ। ਹੋਸਟ ਕੀਤਾ `client.get_mcp_tool(...)`
(ਹੱਥੀਂ ਕਨੈਕਟ ਕਰਨ ਦੀ ਲੋੜ ਨਹੀਂ), ਜਾਂ ਜੇ ਤੁਹਾਨੂੰ ਕਲਾਇੰਟ-ਪਾਸੇ ਵਾਲਾ ਵਰਤਣਾ ਹੀ ਪਵੇ `MCPStreamableHTTPTool`, ਤਾਂ ਇਸਨੂੰ ਲਪੇਟੋ
ਵਿੱਚ `asyncio.run(...)` ਜਾਂ ਇੱਕ `async with` ਕਾਂਟੈਕਸਟ।

---

## 6. ਮਾਈਗ੍ਰੇਸ਼ਨ ਦੇ ਸਮੇਂ ਉੱਨਤ ਸਤਹਾਂ

| ਸਮਰੱਥਾ | ਇੰਪੋਰਟ |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ਨਿਰੀਖਣਯੋਗਤਾ / eval** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਰਨਟਾਈਮ** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ਨੋਟ.** ਇਨ੍ਹਾਂ ਸਨਿੱਪਟਾਂ ਦੇ ਇੰਪੋਰਟ ਅਤੇ ਸਿਗਨੇਚਰ ਉੱਪਰ ਦਿੱਤੇ ਜੁਲਾਈ 2026 ਦੇ ਪੈਕੇਜਾਂ ਨਾਲ ਤਸਦੀਕ ਕੀਤੇ ਗਏ ਸਨ।
> ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਚਲਾਉਣ ਲਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਅਤੇ ਤੈਨਾਤ ਕੀਤਾ ਚੈਟ
> ਮਾਡਲ, ਅਤੇ (ਫਾਈਲ ਖੋਜ ਲਈ) ਭਰਿਆ ਹੋਇਆ ਵੈਕਟਰ ਸਟੋਰ ਲੋੜੀਂਦਾ ਹੈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->