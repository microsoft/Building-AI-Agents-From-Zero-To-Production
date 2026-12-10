# 第 6 課：Microsoft Toolbox——受治理的代理工具

到了 [第 5 課](../lesson-5-hosted-agents-production/README.md) 時，你的託管代理已在
正式環境中執行，並具備組織所需的儲存與治理配置。但回頭看看
第 4 課的代理：每個工具都是 <strong>硬式編碼</strong> 在 `main.py` 中，包括 Microsoft Learn MCP URL、
檔案搜尋向量儲存區等。這對單一代理可行，卻 <strong>無法</strong> 擴展至擁有
數十個代理和團隊的組織。

本課介紹 **Microsoft Toolbox**: Foundry 可讓你藉此定義一組精選的
工具， <strong>只需定義一次</strong>, 即可 <strong>集中管理</strong>, 並透過 **單一、
受治理的端點提供給任何代理使用**.

## 學習目標

完成本課後，你將能夠：

- 說明 Toolbox 解決的工具氾濫問題。
- 描述 <strong>建置</strong> 與 <strong>使用</strong> 兩大支柱，以及工具箱可包含的工具類型。
- <strong>建置</strong> 使用 Foundry SDK 建立工具箱版本。
- <strong>使用</strong> 透過單一 MCP 端點，從 Microsoft Agent Framework 託管代理使用工具箱。
- 利用 <strong>版本管理</strong> 推出工具變更，無須修改代理程式碼或重新部署。
- 套用 <strong>治理</strong>: 包括 RBAC、認證插入及防護措施 (RAI) 原則。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) 最好也已完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 具備建立及管理工具箱資源權限的 **Microsoft Foundry** 專案。
3. **Azure CLI** 已完成驗證： `az login`。Foundry 工具箱 API 需要
   `https://ai.azure.com/.default` 權杖範圍 (如下方程式碼所示).
4. **Python 3.12+** 並已安裝課程相依套件 (`pip install -r ../requirements.txt`).
5. 目前可用且尚未淘汰的模型部署 (例如 `gpt-5.1`)。請避免使用已淘汰的 GPT-4o / GPT-4.1。

---

## 1. 問題：工具氾濫

單一代理可能依賴許多工具，例如 REST API、MCP 伺服器、連接器和流程，
每個工具都有自己的驗證模式和負責團隊。當規模擴展至整個組織時：

- 各團隊會 <strong>重複實作相同的工具</strong> 而且各自獨立進行。
- <strong>認證會在不同代理和儲存庫之間重複存在</strong> 。
- <strong>治理變得不一致</strong> ——每個代理都自行執行 (或忘記執行) 原則。
- 對於有哪些工具或誰在使用工具， <strong>幾乎缺乏可見性</strong> 。

開發人員的進度受阻，不是因為模型能力不足，而是因為 **工具整合成為
瓶頸**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

企業已有基礎設施：閘道、認證保存庫、原則及可觀測性。
缺少的是一種開發體驗，能將這些設施封裝為 **可重複使用、
可探索且預設受治理的內容**. 這就是 Toolbox。

---

## 2. 什麼是 Toolbox

一個 **Toolbox** 是 **受管理的 Foundry 資源**. 你只需定義一次精選工具組合，
即可在 Foundry 中集中管理，並透過 **單一 MCP 相容端點** 提供給
任何代理使用。在執行階段，平台會處理 **認證插入、權杖重新整理及
企業原則強制執行**.

由於工具箱是受管理的資源，你可以新增、移除或重新設定工具， **無須
變更代理程式碼** ——代理始終連線至相同端點。

Toolbox 透過四大支柱涵蓋工具生命週期； <strong>建置</strong> 與 <strong>使用</strong> 目前已
可用：

| 支柱 | 狀態 | 提供的功能 |
|--------|--------|-----------------|
| <strong>建置</strong> | 目前可用 | 選取工具、集中設定驗證，並發佈任何團隊都能使用的可重複使用工具箱。 |
| <strong>使用</strong> | 目前可用 | 將任何代理連線至單一 MCP 相容端點，動態探索並叫用工具箱中的所有工具。 |

使用介面是 <strong>開放的</strong>: 任何 MCP 相容的執行階段或用戶端都能使用工具箱，包括
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio 或
自訂程式碼。

### 工具箱可包含的工具類型

網頁搜尋 · MCP · Azure AI Search · 程式碼解譯器 · 檔案搜尋 · OpenAPI · **代理對代理
(A2A)** · Fabric IQ · 工具搜尋 · Work IQ · 瀏覽器自動化 · 技能參照，另可套用
**防護措施 (RAI) 原則** 於工具箱層。

> **提示:** 為 `description` 加入至 <strong>每個</strong> 工具，讓模型能選擇正確的工具。工具箱
> 每種類型最多允許 <strong>一個未命名的工具</strong> ——請為相同類型的每個額外執行個體指定
> 唯一的 `name`，否則會收到 `invalid_payload` 錯誤。

---

## 3. 建置工具箱

工具箱可透過 Foundry SDK (Python/.NET/JavaScript)、REST API、 `azd`及
**Microsoft Foundry Toolkit for VS Code**. 管理。以下是 Python (`azure-ai-projects`) 的做法：

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

請注意你 <strong>沒有</strong> 做的事：代理中沒有任何祕密。認證由 Foundry
<strong>連線</strong> (`project_connection_id`) 保存，並由平台在呼叫時插入。

> **預覽版注意事項.** Toolbox <strong>管理</strong> (建立/更新版本) 是一項預覽功能。
> 上方顯示的 `project.toolboxes.*` 作業包含在預覽版 SDK 組建、REST API `azd`,
> 及 **Foundry Toolkit for VS Code** 中，但 <strong>不</strong> 包含在本課程其他部分使用的固定版本 `azure-ai-projects` 中。
> 請將上方程式碼片段視為建置步驟的示意；若要透過
> 圖形介面操作，請在 **Foundry 入口網站** 或 **Foundry Toolkit**. 中建立工具箱。下方的
> <strong>使用</strong> 步驟目前可搭配課程固定版本的 SDK 運作。

---

## 4. 從代理使用工具箱

工具箱會提供一個 **MCP 端點**. 有兩種使用方式：

| 角色 | 端點 | 使用時機 |
|------|----------|-------------|
| <strong>工具箱使用者</strong> | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連線代理。始終提供 <strong>預設版本</strong>. |
| <strong>工具箱開發人員</strong> | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 升級特定版本前先進行測試。 |

> **將代理連線至 <em>使用者</em> 端點.** 由於該端點始終提供預設版本，你可以
> 升級新版本， <strong>無須變更代理程式碼或重新部署</strong>.

### 與 Microsoft Agent Framework 託管代理整合

回想第 4 課的代理使用 `client.get_mcp_tool(...)`新增了一個硬式編碼的 MCP 工具。使用
Toolbox 時，你改為將 <strong>一個</strong> `MCPStreamableHTTPTool` 指向工具箱端點，代理就能
取得工具箱中 <strong>所有</strong> 集中治理的工具：

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

對應的 `.env` (注意：請使用 <strong>目前可用的</strong> 模型，例如 `gpt-5.1`, <strong>而非</strong> 已淘汰的
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **先行驗證.** 連接完整代理之前，請先將 MCP 用戶端 SDK (`pip install mcp`) 連線至
> 該 <strong>特定版本的</strong> 端點，並列出工具以確認它們如預期載入。

### 執行使用端範例

本課提供可執行的使用端範例 [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)。它使用
你在第 2 課學過的相同 `FoundryChatClient.get_mcp_tool(...)` 模式，但將該單一
MCP 工具指向你的 <strong>工具箱</strong> 端點，讓代理取得工具箱中的所有受治理工具：

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

開啟輸出顯示的 `http://localhost:8096` URL，並提出會用到
工具箱中某個工具的問題。在工具箱中新增或升級工具後再次提問， **無須變更此
程式碼** 即可實際觀察集中治理與版本管理的運作。

---

## 5. 版本管理：安全地推出工具變更

Toolbox 版本管理讓你明確控制變更何時生效：

1. <strong>建立</strong> 包含更新後工具組合的新工具箱版本。
2. <strong>測試</strong> 針對特定版本的 (開發人員) 端點進行測試。
3. <strong>升級</strong> 準備就緒後，將其升級為 `default_version` 。

每個指向 <strong>使用者</strong> 端點的代理都會自動取得升級後的版本—— **無須
變更程式碼，也無須重新部署**. (你建立的第一個版本會自動升級為預設版本。)

這相當於工具治理中的藍/綠部署：先獨立驗證變更，
再一次為所有使用者切換預設版本。

---

## 6. 治理：Toolbox 如何提升控制能力

Toolbox <strong>預設受治理</strong>. 你應了解以下治理機制：

- **RBAC.** 在專案中為每個身分授與 **Foundry User** 角色：包括管理工具箱版本的 <strong>開發人員</strong> 、
  代理的受控識別 <strong>身分</strong> (供託管代理在
  執行階段呼叫工具)，以及在 OAuth 流程中，其身分受代理的 <strong>最終使用者</strong> 。
- **集中式認證.** 工具認證存放在 Foundry <strong>連線</strong>, 中，而非代理程式碼
  或 `.env` 檔案。平台會在執行階段插入認證並重新整理權杖。
- **防護措施 (RAI 原則).** 透過
  `policies.rai_config.rai_policy_name`將具名的負責任 AI 原則附加至工具箱版本。該原則在 <strong>工具箱層</strong>, 執行，獨立於任何
  模型層級的內容篩選器，並篩查工具輸入與輸出。
- **MCP 核准.** 每個工具的 `require_approval` 控制 MCP 工具呼叫是否需要核准——
  這與你在 [第 5 課第 7 節](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **私人網路.** Toolbox 支援虛擬網路組態，供企業
  將流量保持在其網路內。
- **可見性.** 由於工具已集中編目，你終於可以盤點
  現有工具及其使用者。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理將 Microsoft Learn MCP 工具硬式編碼。概述你會如何
   將該工具移至 `agent-tools` 工具箱，並將 `main.py` 重新指向工具箱使用者
   端點。 `main.py`中會有哪些變更？哪些內容不再存放於其中？
2. **設計版本升級.** 你需要將網頁搜尋工具新增至五個
   代理使用中的工具箱。請描述建立 → 測試 → 升級的順序，並說明為何這五個代理
   都不需要重新部署。
3. **選擇驗證身分.** 對於透過
   工具箱呼叫 OAuth 型 MCP 工具的託管代理，列出哪些身分需要 **Foundry User** 角色及其原因。
4. **防護措施的放置位置.** 說明模型層級內容篩選器與
   工具箱防護措施的差異，並舉出一個特別需要工具箱防護措施的情境。

---

## 資源

- [在 Foundry 中建立、測試及部署工具箱](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄——Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework——Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概觀](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [開始在 VS Code 中使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**上一課:** [第 5 課——正式環境託管代理](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一課:** [第 7 課——多代理與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->