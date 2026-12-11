# 課堂 6：Microsoft Toolbox — 為代理程式提供受管控工具箱

由 [課堂 5](../lesson-5-hosted-agents-production/README.md) 中執行您的託管代理程式
正式環境，並具備機構所需的儲存及管治配置。不過，回顧一下
課堂 4 的代理程式：每項工具都 <strong>硬編碼</strong> 在 `main.py` 之中——Microsoft Learn MCP URL、
檔案搜尋向量儲存區等等。這對單一代理程式可行，但 <strong>無法</strong> 擴展至
擁有數十個代理程式和團隊的機構。

本課堂介紹 **Microsoft Toolbox**: ，這是 Foundry 讓您定義一組精選
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, ，並透過 **單一
受管控端點**. 的方式。 [Toolbox 服務已正式推出](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
個別工具和用戶端整合的發佈狀態可能不同。

## 學習目標

完成本課堂後，您將能夠：

- 解釋 Toolbox 所解決的工具氾濫問題。
- 說明如何建立、探索、使用及管治 toolbox 工具。
- <strong>建立</strong> 使用 Foundry SDK 建立 toolbox 版本。
- <strong>使用</strong> 透過單一 MCP 端點，讓本機 Microsoft Agent Framework 代理程式使用 toolbox。
- 運用 <strong>版本管理</strong> 發佈工具變更，而無需變更代理程式程式碼或重新部署。
- 套用 <strong>管治</strong>: RBAC、憑證注入及防護機制 (RAI) 政策。

---

## 先決條件

1. 已完成 [課堂 4](../lesson-4-agentdeployment/README.md) 並最好已完成
   [課堂 5](../lesson-5-hosted-agents-production/README.md).
2. 一個 **Microsoft Foundry** 專案，並具有建立及管理 toolbox 資源的權限。
3. **Azure CLI** 已完成驗證： `az login`使用您的開發人員身分。
   `https://ai.azure.com/.default` 使用您的開發人員身分。
4. **Python 3.12+** 並已安裝課程所需的相依套件 (`python -m pip install -r requirements.txt`
   從儲存庫根目錄開始).
5. 一個模型部署 (例如 `gpt-5.1`)。在根目錄的 `.env`中，設定 `FOUNDRY_PROJECT_ENDPOINT`
   為您的專案端點，並設定 `FOUNDRY_MODEL` 為 <strong>部署名稱</strong>.

---

## 1. 問題：工具氾濫

單一代理程式可能依賴許多工具——REST API、MCP 伺服器、連接器及流程——而每項工具都
有自己的驗證模式及負責團隊。當您在機構內擴展時：

- 各團隊 <strong>各自重複實作相同的工具</strong> 。
- <strong>憑證在不同代理程式和儲存庫之間重複出現</strong> 。
- <strong>管治方式變得不一致</strong> ——每個代理程式都自行執行 (或忽略) 政策。
- 而且 <strong>幾乎看不到</strong> 有哪些工具，或誰正在使用它們。

開發人員的工作停滯——並非模型能力不足，而是因為 **工具整合成為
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

企業早已具備基礎設施——閘道、憑證保管庫、政策及可觀測性。
欠缺的是一種開發人員體驗，能將這些基礎設施封裝成 **可重用、
可探索，並預設受管治的形式**. 這就是 Toolbox。

---

## 2. 甚麼是 Toolbox

一個 **Toolbox** 是 **受管理的 Foundry 資源**. 您只需定義一次精選工具組合，並在 Foundry 集中管理
這些工具，再透過 **單一相容 MCP 的端點** 讓任何
代理程式使用。平台會在執行階段處理 **憑證注入、權杖更新及
企業政策執行**.

由於 toolbox 是受管理資源，您可以新增、移除或重新設定工具， **而無需
變更代理程式中的程式碼** ——代理程式始終連接至同一端點。

該 [Toolbox 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
說明了使用工具的四種方式：

| 範疇 | 提供的功能 |
|--------|-----------------|
| <strong>建立</strong> | 選取工具、設定其連線，並發佈版本。 |
| <strong>探索</strong> | 使用工具搜尋尋找相關工具，而無需在每次模型請求中列出所有定義。 |
| <strong>使用</strong> | 將代理程式連接至單一相容 MCP 的端點，以探索及呼叫工具。 |
| <strong>管治</strong> | 集中管理存取權、政策及版本推廣。 |

使用介面 <strong>開放</strong>: 任何相容 MCP 的執行環境或用戶端都可以使用 toolbox——
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自訂程式碼。

Toolbox 可供不同類型的代理程式共用，並非僅供託管代理程式使用。
使用 Microsoft Copilot harness 的提示代理程式 **(預覽版)** 可以呼叫 toolbox，但其本身的
執行個體身分需要在專案中獲指派 **Foundry User** 角色，且這項指派與您的使用者角色分開。
只有在代理程式建立後才指派該角色；請參閱
[harness 身分先決條件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具類型

網頁搜尋 · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **代理程式對代理程式
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · 技能參照 (預覽版)，以及
**防護機制 (RAI) 政策** （套用於 toolbox 層級）。

> **提示:** 使用不同名稱及清晰描述，讓模型能區分相似工具。
> 請查閱 [toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 了解各工具、地區、模型及用戶端的支援情況。

---

## 3. 建立 toolbox

使用本課程的 `azure-ai-projects` 套件，並使用 `project.toolboxes.create_version` 及專用的
toolbox 工具類別。以下範例會發佈一個包含唯讀
Microsoft Learn 文件搜尋功能的版本。 **執行此操作會寫入您的 Foundry 專案**. 如果您已經
有 toolbox，請略過此步驟，並使用其消費者端點。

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

公開的 Learn MCP 伺服器不需要下游憑證。若要連接受保護的伺服器，
請設定 Foundry <strong>連線</strong> 並參照其 `project_connection_id`；請勿將 API
金鑰放入代理程式。您亦可使用 REST API 管理 toolbox， `azd`或使用 Foundry Toolkit。

---

## 4. 從代理程式使用 toolbox

Toolbox 會提供一個 **MCP 端點**. 有兩種使用模式：

| 角色 | 端點 | 適用情況 |
|------|----------|-------------|
| **Toolbox 消費者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 連接代理程式。始終提供 <strong>預設版本</strong>. |
| **Toolbox 開發人員** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在推廣前測試特定版本。 |

> **將代理程式連接至 <em>消費者</em> 端點.** 由於該端點始終提供預設版本，您
> 可以推廣新版本 <strong>而無需變更代理程式程式碼或重新部署</strong>.

### 連接本機代理程式

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`（由
預發佈 `agent-framework-foundry-hosting` 套件提供）。與由模型服務呼叫的託管 MCP 工具不同，
此轉接器會在您的代理程式程序中執行。它會驗證 <strong>工具探索和</strong> 工具呼叫
並將 toolbox 各工具的核准設定對應至 Agent Framework 核准請求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

在根目錄的 `.env`中設定這些變數。請使用您自己的 toolbox 所提供的可信 HTTPS 端點：
轉接器會向該 URL 傳送 Foundry bearer 權杖。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先行驗證.** 使用經驗證的 MCP 用戶端，透過 <strong>指定版本的</strong> 端點以及
> `tools/list` 檢視工具名稱。列出工具只能證明已成功探索，並不代表可存取下游服務：請在推廣版本前測試
> 唯讀工具呼叫。

### 執行使用範例

在儲存庫根目錄中：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

開啟為連接埠 **8096**. 所列印的本機 DevUI URL。如果系統提示，請使用
終端機列印的 DevUI 權杖；該權杖只適用於這個本機工作階段。以上述範例為例，請輸入「在 Microsoft
Learn 中搜尋 Foundry toolbox 的先決條件。」核准搜尋前，請先檢視工具名稱及引數。如果探索或呼叫傳回
或 `401` ，請檢查是哪個身分 `403`正在存取 toolbox，並另外確認哪個連線正在存取其下游服務。
若要檢查範例的設定

而不連接 Azure <strong>請執行</strong>, 它使用的是本機迴路 MCP 伺服器和模擬權杖，而非 Foundry 專案。 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. 版本管理：安全地發佈工具變更

---

## Toolbox 版本管理讓您明確控制變更何時生效：

建立

1. **包含更新後工具組合的新 toolbox 版本。** 測試
2. <strong>使用該版本專用的</strong> 開發人員 (端點進行測試。) 推廣
3. **在準備就緒時，將其推廣至** 。 `default_version` 每個連接至

消費者 **端點的代理程式都會自動取得已推廣的版本——** 無需 **變更程式碼，亦無需重新部署
您建立的第一個版本會自動推廣為預設版本。**. (這相當於工具管治中的藍)

綠部署：您可在隔離環境中驗證變更，/然後一次過為所有消費者切換預設版本。
6. 管治：Toolbox 如何改善控制

---

## Toolbox

預設受管治 **以下是您應了解的管治手段：**. RBAC

- **向 toolbox 所屬專案中的.** Foundry User <strong>角色授權予負責</strong> 管理版本的開發人員，以及在 OAuth 流程中 <strong>其身分會被代理的每位</strong> 終端使用者。
  提示代理程式亦需要在其本身的執行個體身分上獲指派角色。對於託管代理程式， **請確認呼叫身分及連線的驗證要求，不要假設您的開發人員權限會沿用至執行階段。** 集中管理憑證
  工具憑證存放在 Foundry
  連線
  中，而非代理程式程式碼
- **或.** 檔案中。平台會在執行階段注入憑證並更新權杖。 <strong>防護機制</strong>, RAI 政策
  透過 `.env` 將具名的負責任 AI 政策附加至 toolbox 版本。該政策會在
- **toolbox 層級 (執行).** ，獨立於任何
  `policies.rai_config.rai_policy_name`模型層級內容篩選器，並篩查工具輸入及輸出。 **MCP 核准**, 會回報各工具的政策。toolbox 端點
  不會
- **封鎖.** `tools/list` ：因此 <strong>代理程式執行環境</strong>
  必須在每次呼叫前暫停並等待 `tools/call` 使用者作出決定。請勿以一律「不需要」的設定覆寫轉接器的中繼資料政策。請參閱 `require_approval="always"`強制執行工具核准 <strong>私人網絡</strong> Toolbox 支援虛擬網絡設定，適用於需要
  讓流量保持在其網絡內的企業。
  可觀測性 [由於工具集中編目，您終於可以掌握有哪些工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **以及誰在使用它們。.** 實作練習
  重構課堂 4
- **課堂 4 的代理程式將 Microsoft Learn MCP 工具硬編碼。構思一下您會如何.** 將該工具移至
  toolbox，並將

---

## 重新指向 toolbox 消費者

1. **端點。.** 會有哪些變更？
   哪些內容不再需要放在其中？ `agent-tools` 設計版本升級 `main.py` 您需要在一個由五個代理程式使用的線上 toolbox 中新增 Web Search 工具。請描述建立 → 測試 → 推廣的流程，並解釋為何五個代理程式都
   無需重新部署。 `main.py`選擇驗證身分
2. **對於透過.** toolbox 呼叫以 OAuth 為基礎的 MCP 工具的託管代理程式，請列出哪些身分需要獲指派
   Foundry User
   角色，以及原因。
3. **防護機制的配置位置.** 解釋模型層級內容篩選器與
   toolbox 防護機制之間的差異，並舉出一個必須特別使用 toolbox 防護機制的情況。 **相關內容：技能** Toolbox 共用的是
4. **工具.** （代理程式可以呼叫的項目）。而
   技能

---

## 共用的是

指示 **（代理程式遵循的版本化知識套件）** (課堂 14)預覽版 **會比較兩者，並示範如何建立及管理技能版本。** 資源 **在 Foundry 中建立、測試及部署 toolbox** (工具目錄 — Foundry Agent Service). [Microsoft Agent Framework — Microsoft Foundry 提供者](../lesson-14-memory-and-skills/README.md) (工具) 防護機制概覽

---

## 在 VS Code 中開始使用 Foundry

- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Agent Service 概覽 (Foundry Agent Service 中的提示代理程式)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [在提示代理程式中使用 Microsoft Copilot harness](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [預覽版 (Microsoft Copilot harness 公告及託管代理程式韌性)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [在 Copilot Studio 中使用 Microsoft Copilot harness 的代理程式](https://modelcontextprotocol.io/)
- [Microsoft Copilot harness 驅動的代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Microsoft Copilot harness 公告及託管代理程式韌性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在 Copilot Studio 中使用 Microsoft Copilot harness 的代理程式 (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [在 Copilot Studio 中使用 Microsoft Copilot harness 的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一課:** [第 5 課 — 生產環境託管代理程式](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一課:** [第 7 課 — 多代理程式與 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->