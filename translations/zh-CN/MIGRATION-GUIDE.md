# Microsoft Foundry Agent Framework 迁移指南 (2026年7月)

本指南将课程示例最初针对的 SDK 接口映射
到迁移时使用的 Microsoft Agent Framework 包 **2026年7月迁移**. 当时已通过检查已安装的软件包验证了每项映射和
以下签名
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK 快照，而非当前 API 参考.** 根目录 `requirements.txt` 现在选择了更新的
> 软件包版本，而非此次记录的迁移版本。请将其用于课程环境，并查阅
> 当前的 [Foundry 集成参考](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> 以及 [模型提供商参考](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> 在更新 SDK 调用之前。以下迁移示例的迁移前/后代码片段是历史示例。

对于当前课程，请在 [requirements.txt](../../requirements.txt).
特别是，不要移植下表中的旧 `client.get_toolbox()` 调用：
请使用 [可运行的 Toolbox 使用方](../../lesson-6-toolbox/toolbox_agent.py).
对于版本化的代理资源，而非本地框架代理，请将
[已保存的提示和托管执行环境示例](./lesson-2-agent-development/saved-agents/README.md)
与 [托管运行时](./lesson-4-agentdeployment/README.md).

> **此事为何重要:** 随着品牌更名为 **Microsoft Foundry**, 客户端接口已从
> 旧版 `agent_framework.azure` (的 `AzureAI*` 类) 转变为 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。旧版顶层托管工具类
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 已被移除；托管
> 工具现在通过 <strong>客户端</strong> 的 `get_*_tool(...)` 工厂方法创建。

---

## 1. 导入与客户端映射

| 旧版 (课程示例) | 新版 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 返回 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (客户端 MCP) | 保持不变——仍然 `from agent_framework import MCPStreamableHTTPTool` |

**凭据参数已重命名:** 旧版客户端接受 `async_credential=...`;
`FoundryChatClient` 接受 `credential=...`.

---

## 2. 已验证的签名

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

## 3. 迁移前 / 后对比——带有托管 MCP 工具的单个代理

<strong>迁移前</strong> (`azure-learning-agent.py`):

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

<strong>迁移后</strong> (Microsoft Foundry):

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

## 4. 迁移前 / 后对比——托管文件搜索 (向量存储)

<strong>迁移前</strong> (`employee-search-agent.py`):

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

<strong>迁移后</strong>:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. 已弃用的异步模式

<strong>迁移前</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` 已弃用。建议使用托管的 `client.get_mcp_tool(...)`
(无需手动连接)；或者，如果必须使用客户端 `MCPStreamableHTTPTool`，请将其包装
在 `asyncio.run(...)` 或一个 `async with` 上下文中。

---

## 6. 迁移时的高级接口

| 功能 | 导入项 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可观测性 / 评估** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>托管代理运行时</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注意.** 以上代码片段已针对2026年7月的软件包验证了导入项和签名。
> 端到端执行还需要 Microsoft Foundry 项目、已部署的聊天
> 模型，以及 (用于文件搜索的) 已填充的向量存储。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->