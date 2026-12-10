# 第 6 課：Microsoft Toolbox — 受治理的代理工具

到了 [第 5 課](../lesson-5-hosted-agents-production/README.md) ，你的託管代理已在
生產環境中運行，並具備組織所需的儲存和治理配置。但回看
第 4 課的代理：每個工具都 <strong>硬編碼</strong> 在 `main.py` 中——包括 Microsoft Learn MCP URL、
檔案搜尋向量存放區等等。這對單一代理可行，但 <strong>無法</strong> 擴展至
擁有數十個代理和團隊的組織。

本課介紹 **Microsoft Toolbox**: 這是 Foundry 讓你定義一組精選
工具的方法：只需 <strong>定義一次</strong>, 、進行 <strong>集中管理</strong>, ，並透過 **單一、
受治理的端點向任何代理提供這些工具**.

## 學習目標

完成本課後，你將能夠：

- 解釋 Toolbox 所解決的工具散亂問題。
- 描述 <strong>建置</strong> 和 <strong>使用</strong> 兩大支柱，以及工具箱可包含的工具類型。
- <strong>建置</strong> 使用 Foundry SDK 建置工具箱版本。
- <strong>使用</strong> 從 Microsoft Agent Framework 託管代理透過單一 MCP 端點使用工具箱。
- 利用 <strong>版本管理</strong> 發佈工具變更，無須修改代理程式碼或重新部署。
- 實施 <strong>治理</strong>: RBAC、憑證注入和防護 (RAI) 政策。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) ，最好也完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並擁有建立及管理工具箱資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。Foundry 工具箱 API 需要
   `https://ai.azure.com/.default` 權杖範圍 (見下方程式碼).
4. **Python 3.12+** 並已安裝課程所需的依賴套件 (`pip install -r ../requirements.txt`).
5. 目前可用且未退役的模型部署 (例如 `gpt-5.1`)。避免使用已退役的 GPT-4o / GPT-4.1。

---

## 1. 問題：工具散亂

單一代理可能依賴多個工具——REST API、MCP 伺服器、連接器和流程——各自
有不同的驗證模式和負責團隊。當你在組織內擴展時：

- 各團隊 <strong>重複實作相同工具</strong> ，各自為政。
- <strong>憑證被重複存放</strong> 在不同代理和儲存庫中。
- <strong>治理變得不一致</strong> ——每個代理都自行執行 (或忘記執行) 政策。
- 你對現有工具及其使用者 <strong>幾乎沒有可見性</strong> 。

開發人員進度受阻——不是因為模型能力不足，而是因為 **工具整合成為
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

企業已有相關基礎設施——閘道、憑證保存庫、政策和可觀察性。
缺少的是一種開發體驗，能將這些資源封裝成 **可重用、
可探索且預設受治理的資源**. 這就是 Toolbox。

---

## 2. 甚麼是 Toolbox

一個 **Toolbox** 是 **受管理的 Foundry 資源**. 你只需定義一次精選工具集，
在 Foundry 中集中管理，並透過 **單一 MCP 相容端點** 提供，讓任何
代理都能使用。在執行時，平台會處理 **憑證注入、權杖重新整理及
企業政策執行**.

由於工具箱是受管理的資源，你可以新增、移除或重新設定工具， **無須
修改代理中的程式碼** ——代理始終連接至同一端點。

Toolbox 透過四大支柱涵蓋工具生命週期； <strong>建置</strong> 和 <strong>使用</strong> 目前
已可用：

| 支柱 | 狀態 | 提供的功能 |
|--------|--------|-----------------|
| <strong>建置</strong> | 目前可用 | 選取工具、集中設定驗證，並發佈任何團隊都可使用的可重用工具箱。 |
| <strong>使用</strong> | 目前可用 | 將任何代理連接至單一 MCP 相容端點，動態探索及呼叫工具箱中的所有工具。 |

使用介面是 <strong>開放的</strong>: 任何 MCP 相容執行環境或用戶端都可使用工具箱——
包括 Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio 或
自訂程式碼。

### 工具箱可包含的工具類型

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill 參照，另有
**防護 (RAI) 政策** 套用於工具箱層級。

> **提示:** 為 `description` 加入 <strong>每個</strong> 工具，讓模型能選擇正確的工具。工具箱
> 每種類型最多允許 <strong>一個未命名的工具</strong> ——為同類型的每個額外執行個體指定
> 唯一的 `name`，否則會出現 `invalid_payload` 錯誤。

---

## 3. 建置工具箱

工具箱可透過 Foundry SDK (Python/.NET/JavaScript)、REST API、 `azd`及
**Microsoft Foundry Toolkit for VS Code**. 管理。以下是 Python (`azure-ai-projects`) 的使用模式：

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

留意你 <strong>無須</strong> 做的事：代理中沒有秘密。憑證由 Foundry
<strong>連線</strong> (`project_connection_id`) 持有，並在呼叫時由平台注入。

> **預覽注意事項.** Toolbox 的 <strong>管理</strong> (建立/更新版本) 是一項預覽功能。
> 上方所示的 `project.toolboxes.*` 操作可在預覽版 SDK、REST API `azd`,
> 及 **Foundry Toolkit for VS Code** 中使用——它們 <strong>不包含</strong> 在本課程其他部分使用的固定版本 `azure-ai-projects` 中。
> 請將上述程式碼片段視為建置步驟的示例；如需透過介面操作，請在
> Foundry 入口網站 <strong>或</strong> Foundry Toolkit <strong>中建立工具箱</strong>. 。下方的
> <strong>使用</strong> 步驟目前可搭配課程固定版本的 SDK 運作。

---

## 4. 從代理使用工具箱

工具箱會提供一個 **MCP 端點**. 。有兩種使用模式：

| 角色 | 端點 | 使用時機 |
|------|----------|-------------|
| <strong>工具箱使用者</strong> | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連接代理。始終提供 <strong>預設版本</strong>. |
| <strong>工具箱開發人員</strong> | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在升級特定版本前先進行測試。 |

> **將代理連接至 <em>使用者</em> 端點.** 由於該端點始終提供預設版本，你
> 可以升級至新版本， <strong>而無須修改代理程式碼或重新部署</strong>.

### 與 Microsoft Agent Framework 託管代理整合

回想第 4 課的代理使用 `client.get_mcp_tool(...)`加入了一個硬編碼的 MCP 工具。使用
Toolbox 時，你改為將 <strong>一個</strong> `MCPStreamableHTTPTool` 指向工具箱端點——代理
便可取得工具箱中的 <strong>所有</strong> 工具，並由中央統一治理：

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

相應的 `.env` (注意：請使用 <strong>目前可用的</strong> 模型，例如 `gpt-5.1`, <strong>而不是</strong> 已退役的
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **先驗證.** 在接入完整代理前，先將 MCP 用戶端 SDK (`pip install mcp`) 連接至
> 該 <strong>版本專屬</strong> 端點，並列出工具以確認它們如預期般載入。

### 執行使用端範例

本課附有可執行的使用端範例 [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)。它使用
你在第 2 課學過的相同 `FoundryChatClient.get_mcp_tool(...)` 模式，但將單一
MCP 工具指向你的 <strong>工具箱</strong> 端點——讓代理取得工具箱中所有受治理的工具：

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

開啟輸出顯示的 `http://localhost:8096` URL，然後提出一個會用到
工具箱中某個工具的問題。在工具箱中新增或升級工具後再次提問—— **無須修改這段
程式碼** ——即可看到集中治理和版本管理的實際運作。

---

## 5. 版本管理：安全發佈工具變更

Toolbox 版本管理讓你明確控制變更何時生效：

1. <strong>建立</strong> 包含更新後工具集的新工具箱版本。
2. <strong>測試</strong> 該版本，使用版本專屬的 (開發人員) 端點。
3. <strong>升級</strong> 準備好後，將該版本升級至 `default_version` 。

所有指向 <strong>使用者</strong> 端點的代理都會自動使用升級後的版本—— **無須
修改程式碼，也無須重新部署**. (你建立的第一個版本會自動升級為預設版本。)

這相當於工具治理中的藍/綠部署：你先獨立驗證變更，
然後一次過為所有使用者切換預設版本。

---

## 6. 治理：Toolbox 如何改善管控

Toolbox <strong>預設受治理</strong>. 。你應了解以下治理控制措施：

- **RBAC.** 在專案中向每個身分授予 **Foundry User** 角色：包括管理工具箱版本的 <strong>開發人員</strong> 、
  代理的受管理身分 **、** (供託管代理在
  執行時呼叫工具)以及在 OAuth 流程中，身分被代理的 <strong>最終使用者</strong> 。
- **集中管理憑證.** 工具憑證儲存在 Foundry <strong>連線</strong>, 中，而非代理程式碼
  或 `.env` 檔案中。平台會在執行時注入憑證並重新整理權杖。
- **防護措施 (RAI 政策).** 透過
  `policies.rai_config.rai_policy_name`將具名的負責任 AI 政策附加至工具箱版本。該政策在 <strong>工具箱層級</strong>, 運行，獨立於任何
  模型層級內容篩選器，負責篩查工具的輸入和輸出。
- **MCP 核准.** 每個工具的 `require_approval` 控制項決定 MCP 工具呼叫是否需要核准——
  這與你在 [第 5 課第 7 節](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **私人網絡.** Toolbox 支援企業使用虛擬網絡設定，
  將流量保留在其網絡內。
- **可見性.** 由於工具會集中編目，你終於可以掌握
  現有工具及其使用者的清單。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理硬編碼了 Microsoft Learn MCP 工具。概述你
   會如何將該工具移至 `agent-tools` 工具箱，並將 `main.py` 重新指向工具箱使用者
   端點。 `main.py`中會有甚麼變化？哪些內容不再放在那裏？
2. **設計版本升級.** 你需要將 Web Search 工具加入一個供五個代理使用的正式工具箱。
   描述建立 → 測試 → 升級的流程，並解釋為何這五個代理都
   無須重新部署。
3. **選擇驗證身分.** 對於透過工具箱呼叫基於 OAuth 的 MCP 工具的託管代理，
   列出哪些身分需要 **Foundry User** 角色，以及原因。
4. **防護措施的位置.** 解釋模型層級內容篩選器與
   工具箱防護措施的分別，並舉出一個特別需要工具箱防護措施的情境。

---

## 資源

- [在 Foundry 中建立、測試及部署工具箱](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概覽](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [在 VS Code 中開始使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**上一課:** [第 5 課 — 生產環境託管代理](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一課:** [第 7 課 — 多代理與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->