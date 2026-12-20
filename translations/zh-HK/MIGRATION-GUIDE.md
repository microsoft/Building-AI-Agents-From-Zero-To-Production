# 遷移指南 — Microsoft Foundry Agent Framework (2026年7月)

本指南將課程範例原本依據的 SDK 介面對應至
Microsoft Agent Framework 套件，用於 **2026年7月遷移**. 當時已核實每項對應及
以下簽章均透過檢視已安裝套件確認
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK 快照，而非目前的 API 參考文件.** 根套件 `requirements.txt` 現在會選取較新的
> 套件版本，而非這次記錄的遷移版本。請將其用於課程環境，並在更新 SDK 呼叫前參閱
> 請參閱 [目前的 Foundry 整合參考文件](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> 及 [模型供應商參考文件](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> 再更新 SDK 呼叫。以下遷移前/遷移後程式碼片段是歷史遷移範例。

目前課程請安裝元件套件，列於 [requirements.txt](../../requirements.txt).
特別是，請勿移植下表中的舊版 `client.get_toolbox()` 呼叫：
請使用 [可執行的 Toolbox 消費端](../../lesson-6-toolbox/toolbox_agent.py).
若要使用有版本控制的代理程式資源，而非本機 framework 代理程式，請比較
[已儲存提示與受管理 harness 範例](./lesson-2-agent-development/saved-agents/README.md)
與 [託管執行階段](./lesson-4-agentdeployment/README.md).

> **為何這很重要:** 隨着品牌重塑為 **Microsoft Foundry**, 用戶端介面已從
> 轉變 `agent_framework.azure` (舊版 `AzureAI*` 類別) 改為 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。舊有的頂層託管工具類別
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 已被移除；託管
> 工具現在會透過用戶端 <strong>建立</strong> 使用 `get_*_tool(...)` 工廠方法。

---

## 1. 匯入項目與用戶端對應

| 舊版 (課程範例) | 新版 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 傳回 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (用戶端端 MCP) | 維持不變 — 仍然 `from agent_framework import MCPStreamableHTTPTool` |

**認證參數已重新命名:** 舊版用戶端接受 `async_credential=...`;
`FoundryChatClient` 則接受 `credential=...`.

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

`asyncio.get_event_loop()` 已棄用。建議改用託管 `client.get_mcp_tool(...)`
(無需手動連線)，或者若必須使用用戶端端的 `MCPStreamableHTTPTool`，請將其包裝在
在 `asyncio.run(...)` 或一個 `async with` 上下文。

---

## 6. 遷移時的進階介面

| 功能 | 匯入項目 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可觀測性 / 評估** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>託管代理程式執行階段</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注意.** 上述程式碼片段已根據 2026 年 7 月的套件核實匯入項目及簽章。
> 端對端執行亦需要 Microsoft Foundry 專案、已部署的聊天
> 模型，以及 (用於檔案搜尋的) 已填入資料的向量儲存區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->