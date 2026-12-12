# 第 6 課：Microsoft Toolbox — 為代理程式提供受管治的工具

作者 [第 5 課](../lesson-5-hosted-agents-production/README.md) 你託管的代理程式會在
生產環境中執行，並具備組織所需的儲存及管治設定。不過，回顧一下
第 4 課的代理程式：每項工具都 <strong>硬編碼</strong> 到 `main.py` — Microsoft Learn MCP URL、
檔案搜尋向量儲存區等等。這對單一代理程式可行，但 <strong>無法</strong> 擴展至一個有數十個代理程式和團隊的
組織。

本課會介紹 **Microsoft Toolbox**: 這是 Foundry 讓你定義一組精選
工具 <strong>一次</strong>, 管理它們 <strong>集中</strong>, 並透過 **單一、
受管治的端點**. 「 [Toolbox 服務已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合的發布狀態可能有所不同。

## 學習目標

完成本課後，你將能夠：

- 解釋 Toolbox 要解決的工具氾濫問題。
- 說明如何建置、探索、使用及管治 toolbox 工具。
- **使用 Foundry SDK** 建置 toolbox 版本。
- **透過單一 MCP 端點** 讓本機 Microsoft Agent Framework 代理程式使用 toolbox。
- 運用 <strong>版本管理</strong> 推出工具變更，而無需修改代理程式程式碼或重新部署。
- 套用 <strong>管治</strong>: RBAC、認證注入及防護措施 (RAI) 政策。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) 並建議亦已完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並具有建立和管理 toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。範例會要求取得
   `https://ai.azure.com/.default` 使用你的開發人員身分。
4. **Python 3.12+** 並已安裝課程相依套件 (`python -m pip install -r requirements.txt`
   （在儲存庫根目錄執行）).
5. 一個模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為你的專案端點，並將 `FOUNDRY_MODEL` 設定為 <strong>部署名稱</strong>.

---

## 1. 問題：工具氾濫

單一代理程式可能會依賴許多工具——REST API、MCP 伺服器、連接器和流程——而每項工具
都有自己的驗證模式和負責團隊。當你在組織中擴展規模時：

- 各團隊會 <strong>各自重新實作相同工具</strong> 。
- <strong>認證會在不同代理程式和程式碼儲存庫</strong> 之間重複。
- <strong>管治方式會變得不一致</strong> ——每個代理程式各自執行 (或忽略) 政策。
- 而且 <strong>幾乎看不到</strong> 有哪些工具，或誰正在使用它們。

開發人員的工作會停滯——不是因為模型能力不足，而是因為 **工具整合成為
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

企業早已具備相關基礎架構——閘道、認證保管庫、政策及可觀察性。
欠缺的是一種開發人員體驗，能將這些整合成 **可重用、
可探索，並預設受管治的方案**. 這就是 Toolbox。

---

## 2. 甚麼是 Toolbox

「 **Toolbox** 是 **受管治的 Foundry 資源**. 。你只需定義一組精選工具，便可集中管理
它們，並透過 **單一相容 MCP 的端點** 供任何
代理程式使用。平台會在執行階段處理 **認證注入、權杖更新，以及
企業政策執行**.

由於 toolbox 是受管治的資源，你可以新增、移除或重新設定工具， **而無需
修改代理程式中的程式碼** ——代理程式始終連線至同一端點。

「 [Toolbox 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
說明了使用工具的四種方式：

| 範疇 | 功能 |
|--------|-----------------|
| <strong>建置</strong> | 選取工具、設定其連線，並發布版本。 |
| <strong>探索</strong> | 使用工具搜尋來尋找相關工具，無需在每個模型要求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連線至單一相容 MCP 的端點，以探索和呼叫工具。 |
| <strong>管治</strong> | 集中管理存取權、政策和版本推廣。 |

使用介面 <strong>開放</strong>: 任何相容 MCP 的執行階段或用戶端都可以使用 toolbox——
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可供不同類型的代理程式共用，並非只供託管代理程式使用。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽版)** 可以呼叫 toolbox，但其本身的
執行個體身分識別需要在專案中獲指派 **Foundry User** 角色，這項指派與你的使用者角色分開。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分識別先決條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

網頁搜尋 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **代理程式對代理程式
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill 參照 (預覽版)，以及
**防護措施 (RAI) 政策** （套用於 toolbox 層級）。

> **提示:** 使用各有特色的名稱和清晰描述，讓模型能區分相似的工具。
> 請參閱 [toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 以了解各工具、區域、模型和用戶端的支援情況。

---

## 3. 建置 toolbox

使用課程的 `azure-ai-projects` 套件，以及 `project.toolboxes.create_version` 專屬的 toolbox 工具類別。以下範例會發布一個包含唯讀
Microsoft Learn 文件搜尋的版本。
執行此範例會寫入你的 Foundry 專案。 <strong>如果你已經</strong>. 有 toolbox，請略過此步驟，並使用其使用者端點。
公開的 Learn MCP 伺服器不需要下游認證。若使用受保護的伺服器，

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

請設定 Foundry
連線 <strong>並參照其</strong> ；不要將 API `project_connection_id`金鑰放入代理程式。你也可以使用 REST API 管理 toolboxes，
，或使用 Foundry Toolkit。 `azd`4. 從代理程式使用 toolbox

---

## Toolbox 會公開一個

MCP 端點 **有兩種使用模式：**. 角色

| 端點 | 適用情況 | Toolbox 使用者 |
|------|----------|-------------|
| **連接代理程式。永遠提供** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 預設版本 **。**. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在推廣前測試特定版本。 |

> **將代理程式連接至 <em>使用者</em> 端點.** 由於此端點永遠提供預設版本，你
> 可以推廣新版本 <strong>而無需修改代理程式程式碼或重新部署</strong>.

### 連接本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 會使用 `FoundryToolbox`（由
預覽版 `agent-framework-foundry-hosting` 套件提供）。有別於由模型服務呼叫的託管 MCP 工具，
此介接器會在你的代理程式程序中執行。它會驗證 <strong>工具探索和工具呼叫</strong> 兩者，
並將 toolbox 各工具的核准設定對應至 Agent Framework 核准要求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

在根目錄的 `.env`中設定這些變數。請使用你自己的 toolbox 所提供的可信 HTTPS 端點：
介接器會向該 URL 傳送 Foundry bearer 權杖。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用已完成驗證的 MCP 用戶端，並透過 <strong>特定版本的</strong> 端點和
> `tools/list` 檢查工具名稱。列出工具只能證明探索功能正常，不能證明下游存取正常：在推廣版本前，請測試一項
> 唯讀工具呼叫。

### 執行使用範例

在儲存庫根目錄執行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 所列印的本機 DevUI URL。
如有提示，請使用
終端機中列印的 DevUI 權杖；它只適用於此本機工作階段。以上述範例為例，請輸入「搜尋 Microsoft
Learn，查找 Foundry toolbox 的先決條件」。核准搜尋前，請先檢查工具名稱和引數。如果探索或呼叫傳回 `401` 或 `403`，請檢查是哪個身分識別
存取 toolbox，以及哪個連線存取其下游服務；兩者須分開檢查。

若要檢查範例設定 **而不連線至 Azure**, ，請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
它使用迴送 MCP 伺服器和合成權杖，而非 Foundry 專案。

---

## 5. 版本管理：安全地推出工具變更

Toolbox 版本管理讓你能明確控制變更何時生效：

1. <strong>建立</strong> 包含更新工具集的新 toolbox 版本。
2. <strong>使用</strong> 該版本專屬的 (開發人員) 端點進行測試。
3. **準備就緒後，** 將它推廣至 `default_version` 。

每個指向 <strong>使用者</strong> 端點的代理程式都會自動取得已推廣的版本—— **無需
修改程式碼，亦無需重新部署**. (你建立的第一個版本會自動推廣為預設版本。)

這相當於工具管治中的藍/綠部署：你可獨立驗證變更，
然後一次過為所有使用者切換預設版本。

---

## 6. 管治：Toolbox 如何加強控制

Toolbox <strong>預設受管治</strong>. 以下是你應了解的管治措施：

- **RBAC.** 將 **Foundry User** 角色指派給 toolbox 所屬專案中的 <strong>開發人員</strong> ，由他們
  管理版本；對於 OAuth 流程，亦要指派給每位 <strong>最終使用者</strong> （其身分識別會被代理）。
  提示代理程式亦需要在其本身的執行個體身分識別上獲指派此角色。至於託管代理程式，
  請確認呼叫身分識別和連線的驗證要求，不要假設
  你的開發人員權限會沿用至執行階段。
- **集中管理認證.** 工具認證存放於 Foundry <strong>連線</strong>, 中，而非代理程式程式碼
  或 `.env` 檔案。平台會在執行階段注入認證並更新權杖。
- **防護措施 (RAI 政策).** 透過
  `policies.rai_config.rai_policy_name`將具名的負責任 AI 政策附加至 toolbox 版本。它會在 **toolbox 層級**, 執行，並獨立於任何
  模型層級的內容篩選器，篩查工具輸入和輸出。
- **MCP 核准.** `tools/list` 會回報各工具的政策。toolbox 端點 <strong>不會</strong>
  阻止 `tools/call` 執行 `require_approval="always"`： <strong>代理程式執行階段</strong> 必須暫停並等待
  使用者在每次呼叫前作出決定。不要以一概而論的「永不要求核准」覆寫介接器的中繼資料政策。請參閱
  強制執行工具核准 [。](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **私人網絡.** Toolbox 支援企業使用的虛擬網絡設定，讓企業可以
  讓流量維持在其網絡內。
- **可視性.** 由於工具集中編目，你終於可以取得清單，了解有哪些工具
  以及誰在使用它們。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理程式將 Microsoft Learn MCP 工具硬編碼。構思一下你會如何
   將該工具移入 `agent-tools` toolbox，並將 `main.py` 改為指向 toolbox 使用者
   端點。 `main.py`會有哪些改動？哪些內容不再需要放在其中？
2. **設計版本升級流程.** 你需要在一個有五個代理程式使用的正式 toolbox 中新增 Web Search 工具。
   說明建立 → 測試 → 推廣的步驟，並解釋為何五個代理程式都
   無需重新部署。
3. **選擇驗證身分識別.** 對於透過
   toolbox 呼叫以 OAuth 為基礎的 MCP 工具的託管代理程式，請列出哪些身分識別需要 **Foundry User** 角色，以及原因。
4. **防護措施應設於哪一層.** 解釋模型層級內容篩選器與
   toolbox 防護措施的分別，並舉出一個必須特別使用 toolbox 防護措施的情境。

---

## 相關內容：技能

Toolbox 會共用 <strong>工具</strong> (即代理程式可以呼叫的項目)。而 <strong>技能</strong> 會共用 <strong>指示</strong> (即代理程式會遵循的版本化知識套件). [第 14 課](../lesson-14-memory-and-skills/README.md) (預覽版) 會比較兩者，並示範如何建立和管理技能版本。

---

## 資源

- [在 Foundry 中建立、測試和部署 toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概覽](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [開始在 VS Code 中使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式的復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一頁:** [第 5 課 — 正式環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一頁:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->