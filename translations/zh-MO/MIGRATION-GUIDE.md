# 遷移指南 — Microsoft Foundry Agent Framework (2026 年 7 月)

本指南將課程範例最初所依據的 SDK 介面對應
至 <strong>目前已發佈的</strong> Microsoft Agent Framework 套件。每項對應及
以下簽章均已透過檢查已安裝的套件驗證
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **這一點為何重要:** 隨着品牌更名為 **Microsoft Foundry**, 用戶端介面已從
> 舊有的 `agent_framework.azure` (舊版 `AzureAI*` 類別) 改為 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。舊有的頂層託管工具類別已被移除；託管
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 已移除；託管
> 工具現時會透過用戶端 <strong>用戶端</strong> 透過 `get_*_tool(...)` 工廠方法建立。

---

## 1. 匯入項目及用戶端對應

| 舊版 (課程範例) | 新版 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 返回 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (用戶端 MCP) | 維持不變 — 仍然 `from agent_framework import MCPStreamableHTTPTool` |

**憑證參數已重新命名:** 舊版用戶端接受 `async_credential=...`;
`FoundryChatClient` 接受 `credential=...`.

---

## 2. 已驗證的簽章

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

## 3. 之前 / 之後 — 使用託管 MCP 工具的單一代理

<strong>之前</strong> (`azure-learning-agent.py`):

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

<strong>之後</strong> (Microsoft Foundry):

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

## 4. 之前 / 之後 — 託管檔案搜尋 (向量儲存區)

<strong>之前</strong> (`employee-search-agent.py`):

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

<strong>之後</strong>:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. 已棄用的非同步模式

<strong>之前</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` 已棄用。建議使用託管的 `client.get_mcp_tool(...)`
(無需手動連線)；或者，如果必須使用用戶端端的 `MCPStreamableHTTPTool`，請將其包裝
在 `asyncio.run(...)` 或一個 `async with` 內容中。

---

## 6. 本課程現時使用的進階介面

| 功能 | 匯入項目 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可觀測性 / 評估** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>託管代理執行環境</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注意.** 這些程式碼片段的匯入項目及簽章均已根據現行套件驗證。
> 要端到端執行，還需要 Microsoft Foundry 專案、已部署的聊天
> 模型，以及 (用於檔案搜尋的) 已填入資料的向量儲存區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->