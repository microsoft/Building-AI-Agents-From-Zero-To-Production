# 移轉指南 — Microsoft Foundry Agent Framework (2026 年 7 月)

本指南將課程範例最初撰寫時所依據的 SDK 介面對應
至用於 **2026 年 7 月移轉**. 每項對應與
下方的簽章均已在當時透過檢視已安裝的套件加以驗證
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK 快照，而非目前的 API 參考資料.** 根目錄中的 `requirements.txt` 現在選取了較新的
> 套件版本。請將其用於課程環境，並在更新 SDK 呼叫前參閱
> 目前的 [Foundry 整合參考資料](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> 以及 [模型提供者參考資料](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> 再更新 SDK 呼叫。以下前/後程式碼片段是歷史移轉範例。

目前的課程請安裝 [requirements.txt](../../requirements.txt).
特別是，不要移植下表中的舊版 `client.get_toolbox()` 呼叫：
請改用 [可執行的 Toolbox 使用者端](../../lesson-6-toolbox/toolbox_agent.py).
若要使用版本化的代理程式資源，而非本機架構代理程式，請比較
[已儲存的提示與受管理的協調器範例](./lesson-2-agent-development/saved-agents/README.md)
與 [託管執行階段](./lesson-4-agentdeployment/README.md).

> **原因:** 隨著重新品牌為 **Microsoft Foundry**, 用戶端介面已從
> 從 `agent_framework.azure` (舊版 `AzureAI*` 類別) 改為 **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)。舊版頂層託管工具類別
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) 已移除；託管
> 工具現在會 <strong>透過用戶端</strong> 使用 `get_*_tool(...)` 工廠方法建立。

---

## 1. 匯入與用戶端對應

| 舊版 (課程範例) | 新版 (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → 回傳 `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (用戶端 MCP) | 未變更 — 仍然 `from agent_framework import MCPStreamableHTTPTool` |

**認證參數已重新命名:** 舊版用戶端接受 `async_credential=...`;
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

## 3. 前 / 後 — 使用託管 MCP 工具的單一代理程式

<strong>移轉前</strong> (`azure-learning-agent.py`):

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

<strong>移轉後</strong> (Microsoft Foundry):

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

## 4. 前 / 後 — 託管檔案搜尋 (向量存放區)

<strong>移轉前</strong> (`employee-search-agent.py`):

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

<strong>移轉後</strong>:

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

<strong>移轉前</strong> (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` 已棄用。請優先使用託管式 `client.get_mcp_tool(...)`
(無須手動連線)；若必須使用用戶端端的 `MCPStreamableHTTPTool`，請將其包裝在
中 `asyncio.run(...)` 或 `async with` 內容中。

---

## 6. 移轉當時的進階介面

| 功能 | 匯入項目 |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry 記憶體** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **可觀測性 / 評估** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| <strong>託管代理程式執行階段</strong> | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **注意.** 以上程式碼片段已針對 2026 年 7 月的套件驗證匯入項目與簽章。
> 端對端執行還需要 Microsoft Foundry 專案、已部署的聊天
> 模型，以及 (用於檔案搜尋的) 已填入資料的向量存放區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->