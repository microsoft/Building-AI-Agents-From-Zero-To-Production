# 課程 6：Microsoft Toolbox — 為代理程式提供受治理的工具

作者： [課程 5](../lesson-5-hosted-agents-production/README.md) 讓您託管的代理程式在
正式環境中執行，並具備組織所需的儲存與治理狀態。不過，回顧一下
課程 4 的代理程式：每個工具都 <strong>硬式編碼</strong> 到 `main.py` Microsoft Learn MCP URL、
檔案搜尋向量儲存區等等。這對單一代理程式可行，但 <strong>無法</strong> 擴展至
擁有數十個代理程式和團隊的組織。

本課程將介紹 **Microsoft Toolbox**: 這是 Foundry 讓您定義一組精選
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, 並透過 **單一、
受治理的端點**. 的方式。 [Toolbox 服務已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合可能有不同的發行狀態。

## 學習目標

完成本課程後，您將能夠：

- 說明 Toolbox 解決的工具擴散問題。
- 說明如何建置、探索、使用及治理 Toolbox 工具。
- **使用 Foundry SDK** 建置 Toolbox 版本。
- **透過單一 MCP 端點，從本機 Microsoft Agent Framework 代理程式** 使用 Toolbox。
- 運用 <strong>版本管理</strong> 推出工具變更，而不必變更代理程式程式碼或重新部署。
- 套用 <strong>治理</strong>: RBAC、認證插入和防護措施 (RAI) 原則。

---

## 先決條件

1. 已完成 [課程 4](../lesson-4-agentdeployment/README.md) 並建議也完成
   [課程 5](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，且具有建立及管理 Toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。範例會要求取得權杖，以便
   `https://ai.azure.com/.default` 使用您的開發人員身分。
4. **Python 3.12+** 並已安裝課程相依套件 (`python -m pip install -r requirements.txt`
   （從存放庫根目錄執行）).
5. 模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為您的專案端點，並設定 `FOUNDRY_MODEL` 為 <strong>部署名稱</strong>.

---

## 1. 問題：工具擴散

單一代理程式可能依賴許多工具，例如 REST API、MCP 伺服器、連接器和流程，而每種工具
都有自己的驗證模型和負責團隊。當您在組織中擴展規模時：

- 各團隊會 <strong>重複實作相同的工具</strong> ，彼此各自為政。
- <strong>認證會在不同代理程式和存放庫之間重複</strong> 。
- <strong>治理方式變得不一致</strong> ——每個代理程式都自行執行 (或忽略) 原則。
- 而且 <strong>幾乎看不到</strong> 有哪些工具，或誰正在使用這些工具。

開發人員因此受阻——不是因為模型能力不足，而是因為 **工具整合成了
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

企業早已有相關基礎架構——閘道、認證保存庫、原則、可觀測性。
欠缺的是一種開發人員體驗，能將這些整合成 **可重複使用、
可探索且預設受治理的項目**. 這就是 Toolbox。

---

## 2. 什麼是 Toolbox

「 **Toolbox** 」是 **受管理的 Foundry 資源**. 。您只需定義一次精選工具集，便可在 Foundry 中集中管理
，並透過 **單一相容 MCP 的端點** 讓任何
代理程式使用。執行階段的平台會處理 **認證插入、權杖更新，以及
企業原則強制執行**.

。由於 Toolbox 是受管理的資源，您可以新增、移除或重新設定工具， **而不必
變更代理程式中的程式碼** ——代理程式一律連線至相同端點。

此 [Toolbox 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
說明使用工具的四種方式：

| 面向 | 提供的功能 |
|--------|-----------------|
| <strong>建置</strong> | 選取工具、設定其連線，並發佈版本。 |
| <strong>探索</strong> | 使用工具搜尋功能尋找相關工具，不必在每個模型要求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連線至單一相容 MCP 的端點，以探索和呼叫工具。 |
| <strong>治理</strong> | 集中管理存取權、原則和版本升級。 |

使用介面是 <strong>開放的</strong>: 任何相容 MCP 的執行階段或用戶端都能使用 Toolbox——
例如 Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可供不同類型的代理程式共用，並非託管代理程式專用。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽)** 可以呼叫 Toolbox，但它本身的
執行個體身分需要具備專案上的 **Foundry User** 角色，且此角色與您的使用者角色分開指派。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分先決條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · 技能參考 (預覽)，以及可
**套用於 Toolbox 層的 (RAI) 原則** 。

> **提示:** 使用不同的名稱和清楚的描述，讓模型能分辨相似的工具。
> 請參閱 [Toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 以瞭解各工具、區域、模型和用戶端的支援情況。

---

## 3. 建置 Toolbox

使用課程的 `azure-ai-projects` 套件，使用 `project.toolboxes.create_version` 以及 Toolbox 專用的工具類別。以下範例會發佈一個包含唯讀
Microsoft Learn 文件搜尋工具的版本。
執行此範例會寫入您的 Foundry 專案 **。**. 如果您已經
有 Toolbox，請略過此步驟並使用其消費者端點。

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

公用 Learn MCP 伺服器不需要下游認證。若要使用受保護的伺服器，
請設定 Foundry <strong>連線</strong> 並參照其 `project_connection_id`；請勿將 API
金鑰放入代理程式中。您也可以使用 REST API 管理 Toolbox， `azd`或使用 Foundry Toolkit。

---

## 4. 在代理程式中使用 Toolbox

Toolbox 會公開一個 **MCP 端點**. 。有兩種模式：

| 角色 | 端點 | 適用時機 |
|------|----------|-------------|
| **Toolbox 消費者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連線代理程式。一律提供 <strong>預設版本</strong>. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在升級前測試特定版本。 |

> **將代理程式連線至 <em>消費者</em> 端點.** 。由於此端點一律提供預設版本，因此您
> 可以升級新版本 <strong>而不必變更代理程式程式碼或重新部署</strong>.

### 連線本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`，由
預先發行 `agent-framework-foundry-hosting` 套件提供。與由模型服務呼叫的託管 MCP 工具不同，
此介接器會在您的代理程式處理程序中執行。它會驗證 <strong>工具探索和</strong> 工具呼叫
兩者，並將 Toolbox 各工具的核准設定對應至 Agent Framework 核准要求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

請在根目錄的 `.env`中設定這些變數。請使用您自己的 Toolbox 所提供、受信任的 HTTPS 端點：
介接器會將 Foundry 持有人權杖傳送至該 URL。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用已驗證的 MCP 用戶端，並搭配 <strong>特定版本的</strong> 端點，
> `tools/list` 以檢查工具名稱。列出工具只能證明探索功能正常，並不代表下游存取正常：請在升級版本前測試
> 唯讀工具呼叫。

### 執行使用範例

在存放庫根目錄執行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 列印出的本機 DevUI URL。
如果系統提示，請使用終端機中列印的 DevUI 權杖；此權杖僅適用於目前的本機工作階段。以上述範例為例，請詢問：「在 Microsoft
Learn 中搜尋 Foundry Toolbox 的先決條件。」核准搜尋前，請先檢查工具名稱和引數。如果探索或呼叫傳回
或 `401` ，請確認是哪個身分 `403`用來存取 Toolbox，以及另外是哪個連線用來存取其下游服務。
。

若要檢查範例的連線設定 **而不連線至 Azure**, ，請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
它會使用迴路 MCP 伺服器和合成權杖，而非 Foundry 專案。

---

## 5. 版本管理：安全地推出工具變更

Toolbox 版本管理可讓您明確控制變更何時生效：

1. <strong>建立</strong> 包含更新後工具集的新 Toolbox 版本。
2. <strong>使用</strong> 特定版本的 (開發人員) 端點測試該版本。
3. **準備好後，將其** 升級至 `default_version` 。

所有指向 <strong>消費者</strong> 端點的代理程式都會自動採用升級後的版本—— **不需
變更程式碼，也不需重新部署**. (您建立的第一個版本會自動升級為預設版本。)

這相當於工具治理中的藍/綠部署：您先在隔離環境中驗證變更，
然後一次切換所有消費者的預設版本。

---

## 6. 治理：Toolbox 如何強化控管

Toolbox <strong>預設即受治理</strong>. 以下是您應瞭解的治理控制項：

- **RBAC.** 將 **Foundry User** 角色指派給 Toolbox 所屬專案中的 **開發人員，讓其** 可以
  管理版本；對於 OAuth 流程，也要指派給每位 <strong>最終使用者</strong> （其身分會透過代理方式使用）。
  提示代理程式也需要在其本身的執行個體身分上獲得此角色指派。對於託管代理程式，
  請確認呼叫身分和連線的驗證需求，不要假設
  您的開發人員權限會沿用至執行階段。
- **集中管理認證.** 工具認證儲存在 Foundry <strong>連線</strong>, 中，而非代理程式程式碼
  或 `.env` 檔案中。平台會在執行階段插入認證並更新權杖。
- **防護措施 (RAI 原則).** 透過
  `policies.rai_config.rai_policy_name`，將具名的負責任 AI 原則附加至 Toolbox 版本。此原則會在 **Toolbox 層**, 獨立於任何
  模型層級內容篩選器之外執行，並篩檢工具輸入和輸出。
- **MCP 核准.** `tools/list` 會回報各工具的原則。Toolbox 端點 <strong>不會</strong>
  封鎖 `tools/call` RAI 原則 `require_approval="always"`： <strong>代理程式執行階段</strong> 必須暫停並等待
  使用者在每次呼叫前做出決定。請勿將介接器的中繼資料原則覆寫為一律不需要核准。請參閱
  。 [強制執行工具核准](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **私人網路.** Toolbox 支援虛擬網路設定，適用於需要
  讓流量留在自身網路內的企業。
- **可見度.** 由於工具會集中編入目錄，您終於能掌握有哪些工具
  以及誰在使用這些工具。

---

## 實作練習

1. **重構課程 4.** 課程 4 的代理程式將 Microsoft Learn MCP 工具寫死在程式碼中。請構思如何
   將該工具移至 `agent-tools` Toolbox，並讓 `main.py` 連線至 Toolbox 消費者
   端點。哪些內容會在 `main.py`中變更？哪些內容不再由它負責？
2. **規劃版本升級.** 您需要為五個代理程式共用的線上 Toolbox 新增 Web Search 工具。請說明建立 → 測試 → 升級的流程，並解釋為何這五個代理程式
   都不需要
   重新部署。
3. **選擇驗證身分.** 對於透過 Toolbox 呼叫以 OAuth 為基礎之 MCP 工具的託管代理程式，請列出哪些身分需要具備
   Foundry User <strong>角色</strong> ，並說明原因。
4. **防護措施的部署位置.** 說明模型層級內容篩選器與
   Toolbox 防護措施的差異，並舉出一個特別需要 Toolbox 防護措施的情境。

---

## 相關主題：技能

Toolbox 共用 <strong>工具</strong> (（代理程式可呼叫的項目）。)而 <strong>技能</strong> 共用的是 <strong>指示</strong> (（代理程式遵循的具版本管理之知識套件）。). [課程 14](../lesson-14-memory-and-skills/README.md) (預覽) 將比較兩者，並示範如何建立及管理技能版本。

---

## 資源

- [在 Foundry 中建立、測試及部署 Toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護措施概觀](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [在 VS Code 中開始使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [模型內容通訊協定](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一頁:** [第 5 課 — 正式環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一頁:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->