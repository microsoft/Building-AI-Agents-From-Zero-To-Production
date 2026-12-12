# 課程 6：Microsoft Toolbox — 為代理程式提供受治理的工具

作者： [課程 5](../lesson-5-hosted-agents-production/README.md) 中執行的託管代理程式
已進入正式環境，並具備組織所需的儲存與治理狀態。不過回顧一下
課程 4 的代理程式：每個工具都 <strong>硬編碼</strong> 在 `main.py` 之中——Microsoft Learn MCP URL、
檔案搜尋向量存放區等等。這對單一代理程式來說行得通，但 <strong>無法</strong> 擴展至
擁有數十個代理程式和團隊的組織。

本課程將介紹 **Microsoft Toolbox**: 這是 Foundry 讓您定義一組精選
工具 <strong>一次</strong>, 集中 **管理，**, 並透過 **單一、
受治理的端點**. Toolbox 服務 [已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合的發行狀態可能不同。

## 學習目標

完成本課程後，您將能夠：

- 說明 Toolbox 解決的工具散亂問題。
- 描述如何建置、探索、使用和治理 Toolbox 工具。
- <strong>建置</strong> 使用 Foundry SDK 建立 Toolbox 版本。
- <strong>使用</strong> 本機 Microsoft Agent Framework 代理程式透過單一 MCP 端點連線至 Toolbox。
- 運用 <strong>版本管理</strong> 推出工具變更，無須修改代理程式程式碼或重新部署。
- 套用 <strong>治理</strong>: RBAC、認證插入和防護機制 (RAI) 原則。

---

## 必要條件

1. 已完成 [課程 4](../lesson-4-agentdeployment/README.md) 並建議已完成
   [課程 5](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，且具有建立和管理 Toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`。範例會要求取得以下項目的權杖：
   `https://ai.azure.com/.default` 並使用您的開發者身分。
4. **Python 3.12+** 並已安裝課程所需的相依項目 (`python -m pip install -r requirements.txt`
   （從存放庫根目錄執行）).
5. 模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為您的專案端點，並將 `FOUNDRY_MODEL` 設為 <strong>部署名稱</strong>.

---

## 1. 問題：工具散亂

單一代理程式可能依賴許多工具——REST API、MCP 伺服器、連接器和流程——而且每個工具
都有自己的驗證模式和負責團隊。當您在組織中擴展規模時：

- 各團隊會 <strong>重複實作相同的工具</strong> ，彼此各自為政。
- <strong>認證在</strong> 不同代理程式和存放庫之間重複出現。
- <strong>治理方式不一致</strong> ——每個代理程式都自行 (執行或忽略) 原則。
- 此外， <strong>幾乎沒有可見性</strong> 能看出有哪些工具，或誰正在使用它們。

開發人員的進度停滯——問題不在於模型能力不足，而是 **工具整合成了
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

企業已經具備所需的基礎架構——閘道、認證保存庫、原則和可觀測性。
缺少的是能將這些整合成某種 **可重複使用、
可探索且預設受治理的開發人員體驗**. 這就是 Toolbox。

---

## 2. 什麼是 Toolbox

「 **Toolbox** 」是 **受管理的 Foundry 資源**. 您只需定義一次精選工具集，就能在 Foundry 中集中管理
這些工具，並透過 **單一相容 MCP 的端點** 供任何
代理程式使用。平台會在執行階段處理 **認證插入、權杖重新整理和
企業原則強制執行**.

由於 Toolbox 是受管理的資源，您可以新增、移除或重新設定工具， **而無須
變更代理程式中的程式碼** ——代理程式永遠連線至同一個端點。

「 [Toolbox 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
」說明使用工具的四種方式：

| 面向 | 提供的功能 |
|--------|-----------------|
| <strong>建置</strong> | 選取工具、設定其連線，並發佈版本。 |
| <strong>探索</strong> | 使用工具搜尋找出相關工具，無須在每個模型要求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連線至單一相容 MCP 的端點，以探索和呼叫工具。 |
| <strong>治理</strong> | 集中管理存取權、原則和版本升級。 |

使用介面是 <strong>開放的</strong>: 任何相容 MCP 的執行階段或用戶端都能使用 Toolbox——
例如 Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可由不同類型的代理程式共用，不限於託管代理程式。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽)** 也可以呼叫 Toolbox，但其本身的
執行個體身分需要具備專案上的 **Foundry User** 角色，且此角色與您的使用者角色分開指派。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分必要條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

網頁搜尋 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **代理程式對代理程式
(A2A)** · Fabric IQ · 工具搜尋 · Work IQ · 瀏覽器自動化 · 技能參照 (預覽)，以及
**防護機制 (RAI) 原則** （套用於 Toolbox 層級）。

> **提示:** 請使用不同的名稱和清楚的描述，讓模型能區分相似的工具。
> 請參閱 [Toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 以了解各工具、區域、模型和用戶端的支援情況。

---

## 3. 建置 Toolbox

使用課程的 `azure-ai-projects` 套件，搭配 `project.toolboxes.create_version` 和
專用的 Toolbox 工具類別。以下範例會發佈一個包含唯讀
Microsoft Learn 文件搜尋功能的版本。 **執行此範例會寫入您的 Foundry 專案**. 如果您已經
有 Toolbox，請略過此步驟並使用其取用者端點。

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

公開的 Learn MCP 伺服器不需要下游認證。若是受保護的伺服器，請
設定 Foundry <strong>連線</strong> 並參照其 `project_connection_id`；不要將 API
金鑰放入代理程式中。您也可以使用 REST API 管理 Toolbox， `azd`或使用 Foundry Toolkit。

---

## 4. 從代理程式使用 Toolbox

Toolbox 會公開一個 **MCP 端點**. 有兩種模式：

| 角色 | 端點 | 使用時機 |
|------|----------|-------------|
| **Toolbox 取用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連線代理程式。永遠提供 <strong>預設版本</strong>. |
| **Toolbox 開發者** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 升級前先測試特定版本。 |

> **將代理程式連線至 <em>取用者</em> 端點.** 由於此端點永遠提供預設版本，您
> 可以升級至新版本 <strong>而無須變更代理程式程式碼或重新部署</strong>.

### 連線本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 會使用 `FoundryToolbox`（由
預先發行 `agent-framework-foundry-hosting` 套件提供）。不同於由模型服務呼叫的託管 MCP 工具，
此介面卡會在您的代理程式程序中執行。它會驗證 <strong>工具</strong> 探索和工具呼叫
並將 Toolbox 各工具的核准設定對應至 Agent Framework 核准要求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

請在根目錄的 `.env`中設定這些變數。請使用您自己 Toolbox 的受信任 HTTPS 端點：
介面卡會將 Foundry 持有人權杖傳送至該 URL。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用已驗證的 MCP 用戶端搭配 <strong>特定版本的</strong> 端點，並
> `tools/list` 檢查工具名稱。列出工具只代表探索成功，並不代表能存取下游服務：升級版本前，請先測試
> 唯讀工具呼叫。

### 執行取用範例

從存放庫根目錄執行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 列印出的本機 DevUI URL。如果系統提示，請使用
終端機中列印的 DevUI 權杖；此權杖僅適用於目前的本機工作階段。以上述範例為例，請詢問「在 Microsoft Learn 中搜尋 Foundry toolbox 的必要條件。」在
核准搜尋前，請先檢查工具名稱和引數。如果探索或呼叫傳回
或 `401` ，請確認是哪個身分 `403`存取 Toolbox，以及哪個身分透過其連線存取下游服務；兩者要分別確認。
若要檢查範例設定

且不連線 Azure **，請執行**, 。 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
此範例使用迴路 MCP 伺服器和合成權杖，而非 Foundry 專案。

---

## 5. 版本管理：安全地推出工具變更

Toolbox 版本管理可讓您明確控制變更生效的時機：

1. <strong>建立</strong> 包含更新後工具集的新 Toolbox 版本。
2. <strong>使用</strong> 特定版本的 (開發者) 端點進行測試。
3. **準備就緒後，** 將其升級至 `default_version` 。

所有指向 <strong>取用者</strong> 端點的代理程式都會自動取得升級後的版本—— **無須
變更程式碼，也無須重新部署**. (您建立的第一個版本會自動升級為預設版本。)

這相當於工具治理中的藍/綠部署：您可以隔離驗證變更，
然後一次切換所有取用者所使用的預設版本。

---

## 6. 治理：Toolbox 如何提升控管能力

Toolbox <strong>預設即受治理</strong>. 以下是您應了解的治理措施：

- **RBAC.** 將 Toolbox 所屬專案的 **Foundry User** 角色授予負責 <strong>管理</strong> 版本的
  開發者；若使用 OAuth 流程，也要授予每位 <strong>最終使用者</strong> （其身分會被代理）。
  提示代理程式也需要在自己的執行個體身分上指派此角色。若使用託管代理程式，
  請確認呼叫身分和連線的驗證需求，不要假設
  開發者權限會沿用至執行階段。
- **集中式認證.** 工具認證儲存在 Foundry <strong>連線</strong>, 中，而非代理程式程式碼
  或 `.env` 檔案中。平台會在執行階段插入認證並重新整理權杖。
- **防護機制 (RAI 原則).** 透過
  `policies.rai_config.rai_policy_name`將具名的負責任 AI 原則附加至 Toolbox 版本。此原則會在 **Toolbox 層級**, 獨立於任何
  模型層級內容篩選器執行，並篩選工具輸入和輸出。
- **MCP 核准.** `tools/list` 會回報各工具的原則。Toolbox 端點 <strong>不會</strong>
  為 `tools/call` 封鎖呼叫 `require_approval="always"`： <strong>代理程式執行階段</strong> 必須暫停並等待
  使用者在每次呼叫前做出決定。請勿以一律不要求核准的設定覆寫介面卡的中繼資料原則。請參閱
  「 [強制執行工具核准](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **私人網路.** Toolbox 支援虛擬網路組態，適用於需要
  讓流量留在自身網路內的企業。
- **可見性.** 由於工具集中編入目錄，您終於能掌握有哪些工具
  以及哪些人正在使用。

---

## 實作練習

1. **重構課程 4.** 課程 4 的代理程式將 Microsoft Learn MCP 工具寫死在程式碼中。構想一下，您會如何
   將該工具移至 `agent-tools` 工具箱，並將 `main.py` 改為指向 Toolbox 取用者
   端點。 `main.py`會有哪些變更？哪些內容不再需要放在其中？
2. **規劃版本升級.** 您需要在一個由五個代理程式使用的線上 Toolbox 中新增網頁搜尋工具。請描述建立 → 測試 → 升級的流程，並說明為什麼這五個代理程式都
   不需要重新部署。
   選擇驗證身分
3. **針對透過 Toolbox 呼叫 OAuth 型 MCP 工具的.** 託管代理程式，列出哪些身分需要
   Foundry User **角色，並說明原因。** 防護機制的配置位置
4. **說明模型層級內容篩選器和.** Toolbox 防護機制
   有何不同，並舉出一個特別需要 Toolbox 防護機制的情境。

---

## 相關內容：技能

Toolbox 分享 <strong>工具</strong> (（代理程式可以呼叫的項目）)；而 <strong>技能</strong> 分享 <strong>指示</strong> (（代理程式遵循的知識套件，並採用版本管理）). [課程 14](../lesson-14-memory-and-skills/README.md) (預覽) 會比較兩者，並示範如何建立及管理技能版本。

---

## 資源

- [在 Foundry 中建立、測試和部署 Toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目錄 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供者 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [防護機制概觀](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [開始在 VS Code 中使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [模型內容通訊協定](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一頁:** [第 5 課 — 生產環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一頁:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->