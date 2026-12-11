# 遷移指南 — Microsoft Foundry Agent Framework (2026 年 7 月)

本指南列出課程範例最初所依據的 SDK 介面
至用於 **2026 年 7 月遷移的 Microsoft Agent Framework 套件**. 當時已核實以下每項對應關係及
簽章
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK 快照，並非目前的 API 參考文件.** 根目錄 `requirements.txt` 現在選取的套件版本較新
> 比本次記錄的遷移版本新。請在課程環境中使用本指南，並參閱
> 以下 [目前的 Foundry 整合參考文件](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> 及 [模型供應商參考文件](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> 更新 SDK 呼叫之前。以下遷移前/遷移後程式碼片段是歷史遷移範例。

如要進行目前的課程，請安裝以下檔案中的元件套件： [requirements.txt](../../requirements.txt).
尤其不要移植下表中的舊版 `client.get_toolbox()` 呼叫方式：
請改用 [可執行的 Toolbox 消費端範例](../../lesson-6-toolbox/toolbox_agent.py).
如要使用有版本管理的代理程式資源，而非本機框架代理程式，請對照
[已儲存提示和受管理的 harness 範例](./lesson-2-agent-development/saved-agents/README.md)
與 [託管執行階段範例](./lesson-4-agentdeployment/README.md).

> **為何這點重要:** 隨着品牌更名為 **Microsoft Foundry**, 用戶端介面亦有所變更
> 從 `agent_framework.azure` (舊有的 `AzureAI*` 類別) 變為 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。舊有的頂層託管工具類別
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 已移除；託管
> 工具現在會透過用戶端 <strong>建立</strong> 使用 `get_*_tool(...)` 工廠方法。

---

## 1. 匯入項目及用戶端對應

| 舊版 (課程範例) | 新版 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 回傳 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (用戶端 MCP) | 未變 — 仍然 `from agent_framework import MCPStreamableHTTPTool` |

**認證參數已重新命名:** 舊版用戶端使用 `async_credential=...`;
`FoundryChatClient` 使用 `credential=...`.

---

## 2. 已核實的簽章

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

## 3. 遷移前 / 遷移後 — 使用託管 MCP 工具的單一代理程式

<strong>遷移前</strong> (`azure-learning-agent.py`):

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

<strong>遷移後</strong> (Microsoft Foundry):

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

## 4. 遷移前 / 遷移後 — 託管檔案搜尋 (向量儲存區)

<strong>遷移前</strong> (`employee-search-agent.py`):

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

<strong>遷移後</strong>:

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

<strong>遷移前</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` 已棄用。請優先使用託管 `client.get_mcp_tool(...)`
(無須手動連線)；或者如必須使用用戶端 `MCPStreamableHTTPTool`，請將其包裝
在 `asyncio.run(...)` 或 `async with` 內容管理器中。

---

## 6. 遷移時的進階功能介面

| 功能 | 匯入項目 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可觀測性 / 評估** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>託管代理程式執行階段</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注意.** 以上程式碼片段已根據上文列出的 2026 年 7 月套件，核實其匯入項目和簽章。
> 端對端執行還需要 Microsoft Foundry 專案、已部署的聊天
> 模型，以及 (檔案搜尋所需的) 已填入資料的向量儲存區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->