# 第 6 課：Microsoft Toolbox — 受治理的代理工具

到了 [第 5 課](../lesson-5-hosted-agents-production/README.md) ，你的託管代理已在
生產環境中運行，具備組織所需的儲存及治理配置。但回顧一下
第 4 課的代理：每個工具都 <strong>硬編碼</strong> 在 `main.py` 中，包括 Microsoft Learn MCP URL、
檔案搜尋向量儲存區等等。這對單一代理可行，但 <strong>無法</strong> 擴展至
擁有數十個代理和團隊的組織。

本課介紹 **Microsoft Toolbox**: 這是 Foundry 讓你定義一組精選工具的方式：
工具只需定義 <strong>一次</strong>, 即可 <strong>集中管理</strong>, 並透過 **單一、
受治理的端點提供給任何代理**.

## 學習目標

完成本課後，你將能夠：

- 解釋 Toolbox 所解決的工具蔓延問題。
- 描述 <strong>建置</strong> 和 <strong>使用</strong> 兩大支柱，以及 toolbox 可包含的工具類型。
- <strong>建置</strong> 使用 Foundry SDK 建立 toolbox 版本。
- <strong>使用</strong> 透過單一 MCP 端點，從 Microsoft Agent Framework 託管代理使用 toolbox。
- 利用 <strong>版本管理</strong> 推出工具變更，無需修改代理程式碼或重新部署。
- 套用 <strong>治理</strong>: 政策，包括 RBAC、憑證注入及防護措施 (RAI) 。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) ，最好亦已完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並具備建立及管理 toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。Foundry toolbox API 需要
   `https://ai.azure.com/.default` 權杖範圍 (如下方程式碼所示).
4. **Python 3.12+** ，並已安裝課程所需的依賴項 (`pip install -r ../requirements.txt`).
5. 一個現行、未淘汰的模型部署 (例如 `gpt-5.1`)。避免使用已淘汰的 GPT-4o / GPT-4.1。

---

## 1. 問題：工具蔓延

單一代理可能依賴多種工具，例如 REST API、MCP 伺服器、連接器和流程，
各自擁有不同的驗證模式及負責團隊。當規模擴展至整個組織時：

- 各團隊 <strong>各自重新實作相同的工具</strong> 。
- <strong>憑證被重複儲存</strong> 在不同代理和程式碼庫中。
- <strong>治理變得不一致</strong> ，因為每個代理都要自行執行 (或忘記執行) 政策。
- 對現有工具及其使用者 <strong>缺乏可見度</strong> 。

開發人員進度受阻，不是因為模型能力不足，而是因為 **工具整合
成為瓶頸**.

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

企業已經擁有所需基礎設施：閘道、憑證保存庫、政策及可觀測性。
缺少的是一種開發人員體驗，將這些設施封裝成 **可重用、
可探索且預設受治理的資源**. 這就是 Toolbox。

---

## 2. 甚麼是 Toolbox

一個 **Toolbox** 是 **受管理的 Foundry 資源**. 。你只需定義一組精選工具一次，
便可在 Foundry 中集中管理，並透過 **單一 MCP 相容端點** 提供，讓任何
代理使用。在執行時，平台會處理 **憑證注入、權杖更新及
企業政策的執行**.

由於 toolbox 是受管理的資源，你可以新增、移除或重新設定工具， **無需
修改代理的程式碼** ，代理始終連接同一個端點。

Toolbox 透過四大支柱涵蓋工具生命週期； <strong>建置</strong> 和 <strong>使用</strong> 目前
已可用：

| 支柱 | 狀態 | 提供的功能 |
|--------|--------|-----------------|
| <strong>建置</strong> | 目前可用 | 選擇工具、集中設定驗證，並發佈可供任何團隊使用的可重用 toolbox。 |
| <strong>使用</strong> | 目前可用 | 將任何代理連接至單一 MCP 相容端點，動態探索及呼叫 toolbox 中的所有工具。 |

使用介面是 <strong>開放的</strong>: 任何 MCP 相容執行環境或用戶端都可使用 toolbox，包括
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio 或
自訂程式碼。

### toolbox 可包含的工具類型

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill 參照，另加一項
**防護措施 (RAI) 政策** ，在 toolbox 層級套用。

> **提示:** 為 `description` 加到 <strong>每個</strong> 工具，讓模型能選擇正確的工具。每個 toolbox
> 對每種工具類型最多只容許 <strong>一個未命名工具</strong> ；請為同類型的每個額外執行個體提供
> 獨一無二的 `name`，否則會出現 `invalid_payload` 錯誤。

---

## 3. 建置 toolbox

可使用 Foundry SDK (Python/.NET/JavaScript)、REST API、 `azd`，以及
**Microsoft Foundry Toolkit for VS Code**. 管理 toolbox。以下是 Python (`azure-ai-projects`) 的模式：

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

留意你 <strong>無需</strong> 做的事：代理中不含任何密鑰。憑證由 Foundry
<strong>連線</strong> (`project_connection_id`) 保存，並由平台在呼叫時注入。

> **預覽注意事項.** Toolbox <strong>管理</strong> (建立/更新版本) 是預覽功能。
> 上方所示的 `project.toolboxes.*` 操作包含在預覽版 SDK、REST API `azd`,
> 及 **Foundry Toolkit for VS Code** 中，但 <strong>不</strong> 包含在本課程其他部分使用的固定版本 `azure-ai-projects` 中。
> 請將上方程式碼片段視為建置步驟的示例；如需透過介面操作，請在
> 以下位置建立 toolbox： **Foundry 入口網站** 或 **Foundry Toolkit**. 。
> <strong>使用</strong> 步驟目前可配合本課程固定版本的 SDK 運作。

---

## 4. 從代理使用 toolbox

toolbox 提供一個 **MCP 端點**. 。有兩種模式：

| 角色 | 端點 | 使用時機 |
|------|----------|-------------|
| **Toolbox 使用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連接代理。始終提供 <strong>預設版本</strong>. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在提升特定版本為預設版本之前進行測試。 |

> **將代理連接至 <em>使用者</em> 端點.** 。由於該端點始終提供預設版本，你可以提升新版本，
> 而 <strong>無需修改代理程式碼或重新部署</strong>.

### 與 Microsoft Agent Framework 託管代理整合

回想第 4 課的代理使用以下程式碼新增了一個硬編碼 MCP 工具： `client.get_mcp_tool(...)`。使用
Toolbox 時，你改為將 <strong>一個</strong> `MCPStreamableHTTPTool` 指向 toolbox 端點，代理
便可取得 toolbox 中 <strong>所有</strong> 受集中治理的工具：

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

對應的 `.env` (注意：請使用 <strong>現行</strong> 模型，例如 `gpt-5.1`, <strong>而非</strong> 已淘汰的
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **先驗證.** 在接線完整代理之前，先將 MCP 用戶端 SDK (`pip install mcp`) 連接至
> 該 <strong>特定版本的</strong> 端點，並列出工具，確認它們按預期載入。

### 執行使用端範例

本課提供一個可執行的使用端範例 [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)。它使用
你在第 2 課學過的相同 `FoundryChatClient.get_mcp_tool(...)` 模式，但將唯一的
MCP 工具指向你的 **toolbox** 端點，讓代理取得 toolbox 中所有受治理的工具：

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

開啟輸出的 `http://localhost:8096` URL，然後提出一個會用到
toolbox 工具的問題。新增或升級 toolbox 中的工具後，再次提問， **無需修改這段
程式碼** ，即可看到集中治理及版本管理如何運作。

---

## 5. 版本管理：安全地推出工具變更

Toolbox 版本管理讓你明確控制變更何時生效：

1. <strong>建立</strong> 包含更新後工具集的新 toolbox 版本。
2. <strong>測試</strong> 該版本，使用其特定版本的 (開發人員) 端點。
3. <strong>提升</strong> 該版本至 `default_version` ，在準備就緒時進行。

所有指向 <strong>使用者</strong> 端點的代理都會自動取得提升後的版本， **無需
修改程式碼或重新部署**. (你建立的第一個版本會自動提升為預設版本。)

這相當於工具治理中的藍/綠部署：先獨立驗證變更，
然後一次過為所有使用者切換預設版本。

---

## 6. 治理：Toolbox 如何加強控制

Toolbox <strong>預設受治理</strong>. 。你應該了解以下治理機制：

- **RBAC.** 向每個身分授予專案的 **Foundry User** 角色：管理 toolbox 版本的 <strong>開發人員</strong> 、
  代理的 <strong>受控身分</strong> (供託管代理在
  執行時呼叫工具)，以及在 OAuth 流程中， <strong>終端使用者</strong> 的身分，即被代理傳遞的身分。
- **集中管理憑證.** 工具憑證儲存在 Foundry <strong>連線</strong>, 中，而非代理程式碼
  或 `.env` 檔案中。平台會在執行時注入憑證並更新權杖。
- **防護措施 (RAI 政策).** 透過以下方式將具名的負責任 AI 政策附加至 toolbox 版本：
  `policies.rai_config.rai_policy_name`。政策在 **toolbox 層級**, 運行，獨立於任何
  模型層級的內容篩選器，並檢查工具輸入和輸出。
- **MCP 批准.** 每個工具的 `require_approval` 控制項決定 MCP 工具呼叫是否需要批准，
  概念與你在以下章節看到的批准工作流程相同： [第 5 課第 7 節](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **私人網絡.** Toolbox 支援虛擬網絡設定，適用於
  將流量保留在內部網絡的企業。
- **可見度.** 由於工具集中編目，你終於可以取得現有工具及其
  使用者的清單。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理將 Microsoft Learn MCP 工具硬編碼。概述你會如何
   將該工具移至 `agent-tools` toolbox，並將 `main.py` 重新指向 toolbox 使用者
   端點。 `main.py`中有甚麼改變？甚麼內容不再保留在那裏？
2. **設計版本升級.** 你需要為一個由五個代理使用、正在運行的 toolbox 新增 Web Search 工具。
   描述建立 → 測試 → 提升的步驟，並解釋為何五個代理
   都無需重新部署。
3. **選擇驗證身分.** 對於透過 toolbox 呼叫基於 OAuth 的 MCP 工具的託管代理，
   列出哪些身分需要 **Foundry User** 角色，並解釋原因。
4. **防護措施的位置.** 解釋模型層級內容篩選器與
   toolbox 防護措施的分別，並舉出一個特別需要 toolbox 防護措施的情境。

---

## 資源

- [在 Foundry 中建立、測試及部署 toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概覽](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [開始在 VS Code 中使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**上一課:** [第 5 課 — 生產環境中的託管代理](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一課:** [第 7 課 — 多代理與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->