# 第 6 課：Microsoft Toolbox — 為代理程式提供受管治的工具

完成 [第 5 課](../lesson-5-hosted-agents-production/README.md) 時，您的已託管代理程式已在
正式環境中執行，並具備機構所需的儲存及管治設定。不過，回顧一下
第 4 課的代理程式：每個工具都是 <strong>硬編碼</strong> 在 `main.py` 其中——Microsoft Learn MCP URL、
檔案搜尋向量儲存區等等。這對單一代理程式有效，但 <strong>無法</strong> 擴展至
擁有數十個代理程式和團隊的機構。

本課將介紹 **Microsoft Toolbox**: 這是 Foundry 讓您定義一組精選
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, 並透過 **單一、
受管治的端點**. 的方式。 [Toolbox 服務現已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合的發佈狀態可能有所不同。

## 學習目標

完成本課後，您將能夠：

- 說明 Toolbox 所解決的工具氾濫問題。
- 描述如何建立、探索、使用和管治 toolbox 工具。
- **使用 Foundry SDK** 建立 toolbox 版本。
- **透過單一 MCP 端點，讓本機 Microsoft Agent Framework 代理程式** 使用 toolbox。
- 運用 <strong>版本控制</strong> 推出工具變更，而無須變更代理程式程式碼或重新部署。
- 套用 <strong>管治</strong>: RBAC、認證注入和防護機制 (RAI) 政策。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) 並最好也完成
   [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並具有建立及管理 toolbox 資源的權限。
3. **Azure CLI** 已驗證： `az login`。此範例會使用開發人員身分識別要求
   `https://ai.azure.com/.default` 存取權杖。
4. **Python 3.12+** 並已安裝課程相依項目 (`python -m pip install -r requirements.txt`
   在儲存庫根目錄).
5. 模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為您的專案端點，並設定 `FOUNDRY_MODEL` 為 <strong>部署名稱</strong>.

---

## 1. 問題：工具氾濫

單一代理程式可能依賴許多工具——REST API、MCP 伺服器、連接器和流程——而每個工具
都有自己的驗證模型和負責團隊。當您在機構內擴展規模時：

- 各團隊會 <strong>重複實作相同的工具</strong> ，各自為政。
- <strong>認證資料會在不同代理程式和儲存庫之間重複</strong> 使用。
- <strong>管治方式不一致</strong> ——每個代理程式都自行執行 (或忽略) 政策。
- 此外， <strong>對現有工具或其使用者的掌握度</strong> 也很低。

開發人員的工作停滯不前——並非模型能力不足，而是 **工具整合成為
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

企業早已具備相關基礎架構——閘道、認證資料保管庫、政策和可觀測性。
欠缺的是一種開發人員體驗，能將這些整合成 **可重用、
可探索且預設受管治的方案**. 這就是 Toolbox。

---

## 2. 甚麼是 Toolbox

一個 **Toolbox** 是 **由 Foundry 管理的資源**. 。您只需定義一組精選工具，便可在 Foundry 集中管理
，並透過 **單一、與 MCP 相容的端點** 供任何
代理程式使用。在執行階段，平台會處理 **認證注入、權杖重新整理及
企業政策強制執行**.

。由於 toolbox 是受管理資源，您可以新增、移除或重新設定工具， **而無須
變更代理程式中的程式碼** ——代理程式始終連接至同一端點。

此 [Toolbox 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
介紹了使用工具的四種方式：

| 支柱 | 功能 |
|--------|-----------------|
| <strong>建立</strong> | 選取工具、設定其連線，並發佈版本。 |
| <strong>探索</strong> | 使用工具搜尋尋找相關工具，無須在每個模型要求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連接至單一與 MCP 相容的端點，以探索及呼叫工具。 |
| <strong>管治</strong> | 集中管理存取權、政策和版本推廣。 |

使用介面是 <strong>開放的</strong>: 任何與 MCP 相容的執行階段或用戶端都可以使用 toolbox——
包括 Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可供不同類型的代理程式共用，並非只供已託管代理程式使用。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽版)** 可以呼叫 toolbox，但其本身的
執行個體身分識別需要在專案上獲指派 **Foundry User** 角色；這項指派與您的使用者角色分開。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分識別先決條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

網頁搜尋 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **代理程式對代理程式
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill 參考 (預覽版)，以及
**防護機制 (RAI) 政策** （在 toolbox 層套用）。

> **提示:** 請使用不同的名稱和清晰的描述，讓模型能分辨相似的工具。
> 請參閱 [toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 以了解各工具、地區、模型和用戶端的支援情況。

---

## 3. 建立 toolbox

使用課程的 `azure-ai-projects` 套件，並使用 `project.toolboxes.create_version` 及專用的 toolbox 工具類別。以下範例會發佈一個包含唯讀
Microsoft Learn 文件搜尋的版本。
執行此操作會寫入您的 Foundry 專案 **。如果您已經**. 有 toolbox，請略過此步驟，改用其使用者端點。
公用 Learn MCP 伺服器不需要下游認證。若是受保護的伺服器，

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
連線 <strong>並參照其</strong> ；不要將 API `project_connection_id`金鑰放入代理程式。您也可以使用 REST API、
或 Foundry Toolkit 管理 toolbox。 `azd`4. 從代理程式使用 toolbox

---

## Toolbox 會提供一個

MCP 端點 **。有兩種使用模式：**. 角色

| 端點 | 適用時機 | Toolbox 使用者 |
|------|----------|-------------|
| **連接代理程式。始終提供** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 預設版本 **。**. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在推廣前測試特定版本。 |

> **將代理程式連接至 <em>使用者</em> 端點.** 。由於它始終提供預設版本，您
> 可以推廣新版本 <strong>而無須變更代理程式程式碼或重新部署</strong>.

### 連接本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`，由
預先發行版 `agent-framework-foundry-hosting` 套件提供。與由模型服務叫用的已託管 MCP 工具不同，
此介接器會在您的代理程式程序中執行。它會驗證 <strong>工具探索和</strong> 工具呼叫
，並將每個工具的核准設定對應至 Agent Framework 核准要求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

請在根目錄的 `.env`中設定這些變數。請使用您自己的 toolbox 所提供的可信任 HTTPS 端點：
介接器會將 Foundry 持有人權杖傳送至該 URL。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用已驗證的 MCP 用戶端，並使用 <strong>特定版本的</strong> 端點及
> `tools/list` 檢查工具名稱。列出工具只能證明探索功能正常，不能證明下游存取正常：推廣版本前，請先測試
> 唯讀工具呼叫。

### 執行使用範例

在儲存庫根目錄中：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 所列印的本機 DevUI URL。如果系統提示，請使用
終端機中列印的 DevUI 權杖；該權杖只適用於此本機工作階段。以上述範例為例，請輸入「搜尋 Microsoft
Learn 中有關 Foundry toolbox 的先決條件」。核准搜尋前，請先檢查工具名稱和引數。如果探索或呼叫傳回
或 `401` ，請檢查哪個身分識別 `403`正在存取 toolbox，以及哪個連線正在存取其下游服務。
若要在沒有 Azure 的情況下

檢查範例設定 **，請執行**, 。 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
此範例使用迴路 MCP 伺服器和模擬權杖，而非 Foundry 專案。

---

## 5. 版本控制：安全地推出工具變更

Toolbox 版本控制讓您能明確控制變更生效的時機：

1. <strong>建立</strong> 包含更新工具集的新 toolbox 版本。
2. <strong>測試</strong> 該版本專用的 (開發人員) 端點。
3. <strong>推廣</strong> 至 `default_version` ，準備就緒後即可使用。

所有指向 <strong>使用者</strong> 端點的代理程式都會自動取得已推廣的版本—— **無須
變更程式碼，也無須重新部署**. (您建立的第一個版本會自動推廣為預設版本。)

這相當於工具管治領域的藍/綠部署：您先在隔離環境中驗證變更，
然後一次切換所有使用者的預設版本。

---

## 6. 管治：Toolbox 如何加強控制

Toolbox <strong>預設受管治</strong>. 。您應了解以下管治手段：

- **RBAC.** 將 **Foundry User** 角色指派給 toolbox 所屬專案中的 <strong>開發人員</strong> ，以便其
  管理版本；若使用 OAuth 流程，則亦須為每位 <strong>終端使用者</strong> 指派角色，其身分識別會被代理。
  提示代理程式亦需要在其本身的執行個體身分識別上獲指派角色。對於已託管代理程式，
  請確認呼叫身分識別和連線的驗證要求，不要假設
  開發人員權限會延伸至執行階段。
- **集中管理認證.** 工具認證資料會存放於 Foundry <strong>連線</strong>, 中，而非代理程式程式碼
  或 `.env` 檔案中。平台會在執行階段注入認證資料並重新整理權杖。
- **防護機制 (RAI 政策).** 透過
  `policies.rai_config.rai_policy_name`，將具名的負責任 AI 政策附加至 toolbox 版本。它會在 **toolbox 層**, 執行，獨立於任何
  模型層級的內容篩選器，並篩查工具輸入和輸出。
- **MCP 核准.** `tools/list` 會回報每個工具的政策。toolbox 端點 <strong>不會</strong>
  阻止 `tools/call` 呼叫 `require_approval="always"`： <strong>代理程式執行階段</strong> 必須暫停並等待
  使用者在每次呼叫前作出決定。不要以一律不需核准的設定覆寫介接器的中繼資料政策。請參閱
  強制執行工具核准 [。](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **私人網絡.** Toolbox 支援虛擬網絡設定，適用於需要
  讓流量留在其網絡內的企業。
- **可見度.** 由於工具會集中編入目錄，您終於可以掌握有哪些工具
  以及哪些人正在使用。

---

## 實作練習

1. **重構第 4 課.** 第 4 課的代理程式將 Microsoft Learn MCP 工具硬編碼。請構思如何
   將該工具移至 `agent-tools` toolbox，並將 `main.py` 改為指向 toolbox 使用者
   端點。 `main.py`中有哪些內容需要變更？有哪些內容不再需要保留在其中？
2. **設計版本升級.** 您需要在由五個代理程式使用的即時 toolbox 中新增 Web Search 工具。請描述建立 → 測試 → 推廣的流程，並解釋為何這五個代理程式都
   無須重新部署。
   選擇驗證身分識別
3. **對於透過 toolbox 呼叫 OAuth 型 MCP 工具的已託管代理程式，.** 請列出哪些身分識別需要獲指派
   Foundry User **角色，並說明原因。** 防護機制的放置位置
4. **說明模型層級內容篩選器與.** toolbox 防護機制之間的差異，並舉出一個特別需要 toolbox 防護機制的情境。
   相關內容：技能

---

## Toolbox 會共用

工具 <strong>即代理程式可呼叫的項目</strong> (。而)技能 <strong>會共用</strong> 指示 **，即代理程式會遵循的知識版本化套件** (。). [第 14 課](../lesson-14-memory-and-skills/README.md) (預覽版) 會比較兩者，並示範如何建立及版本化技能。

---

## 資源

- [在 Foundry 中建立、測試及部署 toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護機制概覽](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [在 VS Code 中開始使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及已託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [與 Foundry Agent Service 整合的 Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一頁:** [第 5 課 — 生產環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一頁:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->