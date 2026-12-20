# 第 6 課：Microsoft Toolbox — 受管治的代理程式工具

作者： [第 5 課](../lesson-5-hosted-agents-production/README.md) 中執行的託管代理程式
已在正式環境中運作，並具備貴組織所需的儲存及管治設定。不過，回顧一下
第 4 課的代理程式：每個工具都是 <strong>硬編碼</strong> 至 `main.py` — Microsoft Learn MCP URL、
檔案搜尋向量存放區等等。這適用於單一代理程式，但 <strong>無法</strong> 擴展至
擁有數十個代理程式和團隊的組織。

本課會介紹 **Microsoft Toolbox**: 這是 Foundry 讓你定義一組精選
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, 並透過 **單一
受管治的端點提供給任何代理程式使用的方式**. 「 [Toolbox 服務已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合項目可能有不同的發佈狀態。

## 學習目標

完成本課後，你將能夠：

- 解釋 Toolbox 解決的工具蔓延問題。
- 說明如何建置、探索、使用及管治 Toolbox 工具。
- **使用 Foundry SDK** 建置 Toolbox 版本。
- **透過單一 MCP 端點，從本機 Microsoft Agent Framework 代理程式** 使用 Toolbox。
- 運用 <strong>版本控制</strong> 發佈工具變更，而無須修改代理程式程式碼或重新部署。
- 套用 <strong>管治</strong>: RBAC、認證注入及防護措施 (RAI) 政策。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) 並最好已完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並具備建立和管理 Toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。範例會使用
   `https://ai.azure.com/.default` 你的開發者身分
4. **Python 3.12+** 並已安裝課程所需的依賴項 (`python -m pip install -r requirements.txt`
   （從儲存庫根目錄執行）).
5. 一個模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為你的專案端點，並設定 `FOUNDRY_MODEL` 為 <strong>部署名稱</strong>.

---

## 1. 問題：工具蔓延

單一代理程式可能會依賴許多工具——REST API、MCP 伺服器、連接器和流程——而每項工具
都有自己的驗證模式和負責團隊。當你將規模擴展至整個組織時：

- 各團隊會 <strong>重複實作相同的工具</strong> ，各自為政。
- <strong>認證資料會在不同代理程式和儲存庫中</strong> 重複出現。
- <strong>管治方式會變得不一致</strong> ——每個代理程式都自行執行 (或忽略) 政策。
- 而且 <strong>幾乎看不到</strong> 有哪些工具，或誰正在使用它們。

開發人員會停滯不前——原因不是模型能力不足，而是 **工具整合變成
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

企業已經具備所需的基礎設施——閘道、認證資料保存庫、政策和可觀測性。
缺少的是能將這些基礎設施封裝成 **可重用、
可探索，並預設受管治的開發人員體驗**. 這就是 Toolbox。

---

## 2. 什麼是 Toolbox

「 **Toolbox** 」是 **受管理的 Foundry 資源**. 你只需定義一次精選的工具集，便可在 Foundry 中集中管理
這些工具，並透過 **單一相容 MCP 的端點提供** 任何
代理程式使用。執行階段時，平台會處理 **認證注入、權杖更新及
企業政策強制執行**.

由於 Toolbox 是受管理的資源，你可以新增、移除或重新設定工具， **而無須
修改代理程式中的程式碼** ——代理程式一律連接至同一端點。

「 [Toolbox 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
介紹了使用工具的四種方式：

| 範疇 | 提供的功能 |
|--------|-----------------|
| <strong>建置</strong> | 選取工具、設定其連線，然後發佈版本。 |
| <strong>探索</strong> | 使用工具搜尋尋找相關工具，無須在每次模型要求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連接至單一相容 MCP 的端點，以探索及呼叫工具。 |
| <strong>管治</strong> | 集中管理存取權、政策和版本升級。 |

使用介面 <strong>開放</strong>: 任何相容 MCP 的執行階段或用戶端都可以使用 Toolbox——
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可供不同類型的代理程式共用，並非只限託管代理程式使用。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽版)** 可以呼叫 Toolbox，但其本身的
執行個體身分需要在專案中獲授予 **Foundry User** 角色，並且這項設定與你的使用者角色分開。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分先決條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

網絡搜尋 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **代理程式對代理程式
(A2A)** · Fabric IQ · 工具搜尋 · Work IQ · 瀏覽器自動化 · 技能參考 (預覽版)，以及
**防護措施 (RAI) 政策** （在 Toolbox 層套用）。

> **提示:** 使用獨特名稱和清晰描述，讓模型能分辨相似的工具。
> 請參閱 [Toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 了解各工具、地區、模型和用戶端的支援情況。

---

## 3. 建置 Toolbox

使用課程的 `azure-ai-projects` 套件，並使用 `project.toolboxes.create_version` 和 Toolbox 專用的工具類別。以下範例會發佈一個包含唯讀
Microsoft Learn 文件搜尋功能的版本。
Microsoft Learn 文件搜尋。 **執行此操作會寫入你的 Foundry 專案**. 如果你已經
有 Toolbox，請略過此步驟，改用其使用者端點。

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

公開的 Learn MCP 伺服器不需要下游認證。若要使用受保護的伺服器，請
設定 Foundry <strong>連線</strong> 並參照其 `project_connection_id`；不要在代理程式中放入 API
金鑰。你亦可使用 REST API 管理 Toolbox， `azd`或使用 Foundry Toolkit。

---

## 4. 在代理程式中使用 Toolbox

Toolbox 會提供一個 **MCP 端點**. 有兩種模式：

| 角色 | 端點 | 適用情況 |
|------|----------|-------------|
| **Toolbox 使用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連接代理程式。一律提供 <strong>預設版本</strong>. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在升級前測試特定版本。 |

> **將代理程式連接至 <em>使用者</em> 端點.** 由於它一律提供預設版本，因此你
> 可以升級至新版本 <strong>而無須修改代理程式程式碼或重新部署</strong>.

### 連接本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`（由
預發行版 `agent-framework-foundry-hosting` 套件提供）。與由模型服務呼叫的託管 MCP 工具不同，
此配接器會在你的代理程式程序中執行。它會驗證 <strong>工具探索和</strong> 工具呼叫
並將 Toolbox 各工具的核准設定對應至 Agent Framework 核准要求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

請在根目錄的 `.env`中設定這些變數。請使用你自己的 Toolbox 所提供的可信 HTTPS 端點：
配接器會將 Foundry 持有人權杖傳送至該 URL。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用已驗證的 MCP 用戶端，配合 <strong>特定版本的</strong> 端點以及
> `tools/list` 檢查工具名稱。列出工具只證明探索功能正常，並不代表可存取下游服務：升級版本前，請先測試一個
> 唯讀工具呼叫。

### 執行使用範例

在儲存庫根目錄執行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 列印出的本機 DevUI URL。
如有提示，請使用
終端機中列印的 DevUI 權杖；它只適用於目前的本機工作階段。以上述範例為例，請輸入：「搜尋 Microsoft
Learn，找出 Foundry Toolbox 的先決條件。」核准搜尋前，請先檢查工具名稱和引數。如果探索或呼叫傳回 `401` 或 `403`，請檢查哪個身分
正在存取 Toolbox，以及哪個連線正在存取其下游服務；兩者要分開檢查。

如要檢查範例的設定 **而不連接 Azure**, 請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
它使用迴送 MCP 伺服器和合成權杖，而非 Foundry 專案。

---

## 5. 版本控制：安全地發佈工具變更

Toolbox 版本控制讓你明確控制變更何時生效：

1. <strong>建立</strong> 包含更新後工具集的新 Toolbox 版本。
2. <strong>測試</strong> 該版本，使用其專屬的 (開發人員) 端點。
3. <strong>升級</strong> 至 `default_version` 準備就緒時。

每個指向 <strong>使用者</strong> 端點的代理程式都會自動使用已升級的版本—— **無須
修改程式碼，亦無須重新部署**. (你建立的第一個版本會自動升級為預設版本。)

這相當於工具管治方面的藍/綠部署：你先在隔離環境中驗證變更，
然後一次過為所有使用者切換預設版本。

---

## 6. 管治：Toolbox 如何加強控制

Toolbox <strong>預設受管治</strong>. 以下是你應了解的管治措施：

- **RBAC.** 在 Toolbox 所屬專案中，向負責 <strong>管理版本的</strong> 開發人員 **授予 Foundry User 角色；對於 OAuth 流程，亦要向** 其
  身分會被代理的每位 <strong>最終使用者</strong> 授予此角色。
  提示代理程式的執行個體身分亦需要獲得角色指派。至於託管代理程式，
  請確認呼叫身分和連線的驗證要求，不要假設
  開發人員權限會延伸至執行階段。
- **集中管理認證.** 工具認證資料會存放在 Foundry <strong>連線</strong>, 中，而非代理程式程式碼
  或 `.env` 檔案中。平台會在執行階段注入認證資料並更新權杖。
- **防護措施 (RAI 政策).** 透過
  `policies.rai_config.rai_policy_name`將具名的負責任 AI 政策附加至 Toolbox 版本。政策會在 **Toolbox 層**, 獨立於任何
  模型層內容篩選器，檢查工具輸入和輸出。
- **MCP 核准.** `tools/list` 會回報各工具的政策。Toolbox 端點 <strong>不會</strong>
  阻止 `tools/call` 任何 `require_approval="always"`項目： <strong>代理程式執行階段</strong> 必須暫停並等候
  使用者在每次呼叫前作出決定。不要以一律毋須核准的設定，覆寫配接器的中繼資料政策。請參閱
  「 [強制執行工具核准](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **私人網絡.** Toolbox 支援虛擬網絡設定，適用於需要
  將流量限制在內部網絡的企業。
- **可見度.** 由於工具會集中編入目錄，你終於可以掌握有哪些工具
  以及誰在使用它們。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理程式將 Microsoft Learn MCP 工具硬編碼。構思如何
   將該工具移至 `agent-tools` Toolbox，並將 `main.py` 重新指向 Toolbox 使用者端點。哪些內容會在
   中改變？哪些內容將不再需要？ `main.py`？哪些內容不再存放於其中？
2. **設計版本升級.** 你需要在一個由五個代理程式使用的即時 Toolbox 中新增 Web Search 工具。請描述建立 → 測試 → 升級的流程，並解釋為何這五個代理程式都
   無須重新部署。
   選擇驗證身分
3. **請列出透過 Toolbox 呼叫 OAuth 型 MCP 工具的託管代理程式，哪些身分需要獲授予.** Foundry User
   角色，並說明原因。 **Foundry User** 角色及其原因。
4. **防護措施的套用位置.** 解釋模型層內容篩選器與
   Toolbox 防護措施的差異，並舉出一個特別需要 Toolbox 防護措施的情境。

---

## 相關主題：技能

Toolbox 共用 <strong>工具</strong> (代理程式可以呼叫的項目)；而 <strong>技能</strong> 共用 <strong>指示</strong> (代理程式會遵循的版本化知識套件). [第 14 課](../lesson-14-memory-and-skills/README.md) (預覽版) 會比較兩者，並示範如何建立和管理技能版本。

---

## 資源

- [在 Foundry 中建立、測試及部署 Toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概覽](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [在 VS Code 中開始使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一頁:** [第 5 課 — 生產環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一頁:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->