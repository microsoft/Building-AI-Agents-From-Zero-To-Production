# 課程 4：使用 Microsoft Foundry Hosted Agents 部署代理程式 + ChatKit

本課程示範如何將可使用工具的代理程式部署至 Microsoft Foundry，作為託管代理程式，並建立以 ChatKit 為基礎的前端與其互動。

## 架構

託管代理程式是一個 **單一 `DevOnboardingAgent`** (執行於 `gpt-5.1`) 的代理程式，使用兩個託管工具回答開發人員入職問題： **File Search** 工具（搜尋員工目錄向量儲存庫），以及 **Microsoft Learn MCP** 工具。ChatKit React 前端會連接 FastAPI 後端，而後端透過 Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## 先決條件

1. **Microsoft Foundry 專案** 位於支援託管代理程式及你所用工具的區域
   (課程範例使用 North Central US；請查看 [目前的可用情況](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已完成驗證 (`az login`)
3. **Azure Developer CLI** (`azd`) 以及 Microsoft Foundry 擴充功能（建議部署方式會用到）
4. **Python 3.13** 供託管執行階段使用 (ChatKit 亦支援 Python 3.12)，以及 **Node.js 22.12+** 供 Vite 使用
5. 一個 `gpt-5.1` 部署項目及員工目錄向量儲存庫 <strong>位於同一個專案中</strong>. 如有需要，請使用 [課程向量儲存庫設定指令碼](../../../setup_vector_store.py) 。
6. 具備 **Foundry Project Manager** 角色以進行部署，並為代理程式身分提供適當的模型及工具存取權。請參閱 [託管代理程式權限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入門

> **為何使用託管代理程式?** 提示代理程式可讓 Foundry 執行一組模型、指示
> 及支援工具的設定；託管代理程式則會執行你自己的程式碼和架構。
> 本課程讓你繼續掌控 Microsoft Agent Framework 的協調、相依性及日後
> 的交接，同時由 Foundry 負責託管。
> 以下部署會從一個可使用工具的入職代理程式開始，而非課程 2 至 3 中的完整多代理程式
> 工作流程。
> 請先重溫 [課程 1 中的選擇代理程式類型](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 再為自己的情境選擇執行階段。

### 1. 設定環境變數

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署託管代理程式

**選項 A：部署來源程式碼，使用 `azd` (建議方式；不需要 Docker 或登錄).** 請從
`lesson-4-agentdeployment`開始。資訊清單會使用現有專案和模型；請勿只為執行此範例而佈建
新專案。使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1
擴充功能時，非互動式 Python 樣板預設會採用程式碼部署。此處的範本
已預先選取此方式： `codeConfiguration` 指定 Python 3.13，並 `main.py`. `azd deploy` 上載
來源以進行遠端建置；它 <strong>不會</strong> 建置旁邊的 Dockerfile。服務的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 會從上載內容排除虛擬環境、 `.env` 檔案及
其他本機成品。部署和叫用可能會產生費用。

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

請使用全新的目標目錄來 `init`；之後執行的 `azd` 指令及代理程式變更，均在該
已初始化的副本中進行。專案請使用 **資源 ID** 作為 `--project-id`，而非其 HTTPS API 端點。
部署會讀取 `azd` 環境； <strong>而非</strong> 你的課程 `.env`。Foundry 會注入 `FOUNDRY_PROJECT_ENDPOINT`;
資訊清單則會提供模型和向量儲存庫值。請等待你的版本顯示
<strong>使用中</strong>, 然後在課程中設定 `HOSTED_AGENT_NAME` 為 `.env` 已部署的代理程式名稱 **。此名稱請從**
取得 `show`。重用他人的代理程式名稱會建立該代理程式的一個版本。
如要檢查端點、工作階段檔案和記錄，請參閱 [操作已部署的託管代理
程式](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
另請參閱 [使用 Agent Framework 進行託管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**選項 B：註冊自己的 Linux 容器.** 使用現有的登錄。你需要推送存取權
而 Foundry 專案的受控身分需要具備 **AcrPull** (或 **Container Registry Repository
Reader** （適用於啟用 ABAC 的登錄）)。請參閱 [容器需求和權限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
在課程中設定 `IMAGE_URI` 為 `.env` 登錄登入伺服器、存放庫及唯一標籤。
從 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

開始。Foundry 會自動佈建每個已註冊的版本。選用的 [登錄 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
只會建立 ACR 和資源群組；不會設定 Foundry 或指派登錄角色。

### 3. 啟動 ChatKit 後端

在 <strong>存放庫根目錄的新終端機中</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

伺服器會載入 `../.env`。前往 `http://127.0.0.1:8001/health` 檢查本機就緒狀態
而不會呼叫 Foundry。傳送訊息時，它會使用你的開發人員身分，以及指定代理程式的預設版本
。ChatKit 會在本機使用自己的 SQLite 對話記錄，並在每一輪對話
傳送最近的訊息。

### 4. 啟動 ChatKit 前端

在另一個 <strong>存放庫根目錄的新終端機中</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

開啟 `http://localhost:3000`。Vite 會將 `/chatkit` 代理至 `127.0.0.1:8001`；如果你更改
後端連接埠，請在啟動 Vite 時設定 `BACKEND_URL` 。兩個伺服器都是 <strong>供單一使用者使用的本機示範</strong>.
請勿將代理或後端公開給其他使用者。正式環境需要驗證、使用者專屬的
儲存內容、同源的 `/chatkit` 路由，以及在前端建置時註冊的公開 `VITE_CHATKIT_API_DOMAIN_KEY`
。瀏覽器亦需要能存取 OpenAI ChatKit CDN。

### 5. 測試應用程式

在瀏覽器中開啟 `http://localhost:3000` 並試用以下查詢：

**員工搜尋:**
- 「我剛加入公司! 有人曾在 Microsoft 工作嗎？」
- 「誰有使用 Azure Functions 的經驗？」

**學習資源:**
- 「為我制定一個 Kubernetes 學習路徑」
- 「我應該考取哪些雲端架構認證？」

**程式編寫協助:**
- 「幫我撰寫連接 CosmosDB 的 Python 程式碼」
- 「示範如何建立 Azure Function」

**跨越兩個工具的問題:**
- 「我即將擔任雲端工程師。應該聯絡誰，又應該學習甚麼？」

## 專案結構

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## 代理程式及其工具

託管代理程式是一個 <strong>單一代理程式</strong> (`DevOnboardingAgent`，定義於 `hosted-agent/main.py`) ，負責處理三個入職範疇。它不會協調多個子代理程式，而是將每項功能作為工具提供 (，或直接依靠模型處理):

| 功能 | 處理方式 | 工具 |
|-----------|------------------|------|
| <strong>員工搜尋及聯繫</strong> | Foundry 託管的 File Search，搜尋員工目錄向量儲存庫 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>學習及培訓</strong> | Microsoft Learn MCP 伺服器 (託管 MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>程式編寫協助</strong> | 由 `gpt-5.1` 模型直接處理 — 不使用外部工具 | — |

代理程式使用 `Agent(client=client, ...)` 建立，並在連接埠 8088 上提供服務，使用
`ResponsesHostServer(agent).run()`。主機介接器會處理 Responses 歷程；內部模型
用戶端不會再儲存重複的對話記錄。

> **設計說明.** 本課程較早期的草稿使用了 `HandoffBuilder` 多代理程式工作流程 (（分流 → 專責代理程式）)。正式推出的代理程式是單一可使用工具的代理程式，對於入職問答而言，部署和推理都更簡單。如需多代理程式協調和交接的範例，請參閱課程 2 和課程 3。

## 對託管代理程式進行冒煙測試 (CI 閘門)

成功部署託管代理程式，只能證明控制平面已接受其
定義，並 <strong>不能</strong> 證明代理程式確實能回答問題。相依性缺失、
模型路由錯誤或連線過期，都可能令代理程式看似正常、實際上卻毫無回應。

本課程提供一個輕量級的 <strong>冒煙測試</strong> 作為快速、低成本的部署後
檢查。它會使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action，向代理程式的 Foundry **Responses** 端點發送 POST 提示
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
並檢查傳回的文字。它能在數秒內找出部署故障、驗證回歸問題、
系統提示偏移，以及執行緒處理故障。

> 冒煙測試 <strong>並非</strong> 用來取代課程 3 中的完整評估
> [；](../lesson-3-agent-evals/README.md) 兩者互為補充。冒煙測試會
> 回答 *"代理程式是否可連線、有回應，並遵循基本提示要求?"*;
> ；評估則會回答 *"回應質素如何?"*. 。每次部署都執行這個低成本檢查。

### 測試內容

測試目錄位於 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
會涵蓋代理程式的三個範疇、提示遵循情況及多輪對話執行緒：

| 測試 | 驗證內容 |
|------|------------------|
| `reachability` | 代理程式會傳回非空且切合範圍的文字 |
| `employee-search` | 檔案搜尋範疇會傳回正常的 `200` (回覆（內容取決於資料）) |
| `learning-path` | 學習範疇會重述主題，並提供路徑式答案 |
| `coding-assistance` | 程式編寫範疇會傳回格式類似程式碼的 Python 答案 |
| `prompt-adherence-offtopic` | 回覆不會提及特定蛋糕食譜用語；這只是代理指標，並非質素評估 |
| `threading-turn-1/2` | 透過以下方式在不同輪次間保留對話狀態： `previous_response_id` |

### 在 CI 中執行

此 [Foundry 課程驗證工作流程](../../../.github/workflows/smoke-test-hosted-agent.yml)
會檢查 Python 行為、前端建置、部署封裝及文件，不需要 Azure
帳戶。請參閱 [驗證範例](../README.md#validate-the-samples) 以取得本機指令。
連接 Azure 的冒煙測試則獨立執行：在 Actions 中選擇 **Foundry 課程驗證 → Run
workflow** ，使用 `main`，選取 `hosted` 並指定現有代理程式。測試會傳送須付費的提示；
不會部署資源。

為冒煙測試工作設定這些存放庫 <strong>變數</strong> 及 <strong>密碼</strong> ：

| 類型 | 名稱 | 值 |
|------|------|-------|
| 變數 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 變數 | `HOSTED_AGENT_NAME` | 已部署的代理程式名稱 (例如 `dev-onboarding` — 必須與你的部署相符) |
| 密碼 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | 用於 `azure/login` |

的 OIDC 聯合身分 <strong>執行器身分需要在</strong> 指派 **Foundry User** 角色，其範圍為
Foundry 專案 **，供此**;
範例執行 Responses 和對話操作。此角色以前稱為

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Azure AI User

，其角色 ID 不變。重新命名推行期間請使用角色 ID：
`https://ai.azure.com/` 在本機執行

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

推送前，你可以先執行相同的測試目錄。取得範圍為 `0` 的資料平面權杖，並將執行器指向你的部署： `1` 結束代碼： `2` 全部通過， (有斷言失敗， / 執行器錯誤).

## （測試目錄或權杖有誤）

驗證內容 `gpt-5.1` 於 2026 年 12 月 10 日，使用臨時 Microsoft Foundry 專案及一個

| 部署進行檢查。 | 步驟 |
|------|--------|
| `setup_vector_store.py` 結果 | 等待索引完成，然後代理程式回答員工目錄問題 |
| 即時執行 | 託管代理程式在本機執行：以資料為依據的目錄答案及程式編寫答案 |
| 即時執行 `show`, `doctor`選項 A 來源部署， | 在同一個工作階段中呼叫兩次，並回想第一輪對話 `azure.ai.agents` 使用較早版本的 (擴充功能即時執行) beta.22 `azd` ，並再次使用 `azure.ai.agents` 1.3.1 |
| 1.40.2 和 `hosted-agent/tests/smoke-tests.json` 部署後代理程式的冒煙測試案例 | 第一輪執行有 6 項通過（共 7 項），因為代理程式回答了一個離題請求。之後收緊了 `main.py` 中的範圍指示，再次執行便有 7 項全部通過，兩種工具鏈皆然 |
| ChatKit 後端連接已部署的代理程式：串流回覆，以及重新啟動後重播對話 | 只使用較早版本的擴充功能建置進行即時執行。前端已完成建置，但未透過瀏覽器操作 |
| `azd ai agent delete --force` | 即時執行；代理程式及其版本已移除 |
| 離線測試 (`hosted-agent` 2, `chatkit-server` 4)、容器建置及 `/readiness` 探測 | 測試和容器建置在本機均成功； `/readiness` 會傳回 HTTP 200，且 Docker 健康狀態檢查亦會通過。這些項目已設定為提取要求的 CI 檢查；改寫後的工作流程尚未在 GitHub 上執行 |

**未執行:** 選項 B (`deploy.py` 推送至你自己的登錄檔並註冊映像)，以及
手動 GitHub Actions 冒煙測試工作和 GitHub 託管的 CI 容器建置。

## 疑難排解

### 代理程式沒有回應
- 確認託管代理程式已在 Microsoft Foundry 中部署並執行
- 檢查 `HOSTED_AGENT_NAME` 是否符合你的部署設定，以及發行版本是否 <strong>啟用中</strong>

### 向量儲存庫錯誤
- 確保 `VECTOR_STORE_ID` 設定正確
- 確認向量儲存庫內有員工資料

### 驗證錯誤
- 執行 `az login` 以重新整理認證
- 確認你有權存取 Microsoft Foundry 專案

## 資源

- [Microsoft Foundry 託管代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自行託管範例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 冒煙測試 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 對 Microsoft Foundry 代理程式進行冒煙測試 (網誌)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式的復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 後續步驟

如要使用專用的 <strong>測試代理程式</strong>, 請在已初始化的副本中 `azd ai agent show --output json` 執行
並在執行前確認名稱 `azd ai agent delete --force`。這會刪除 <strong>所有版本</strong>
並終止代理程式的工作階段。移除任何測試對話、員工目錄
向量儲存庫 <strong>及其個別上載的來源檔案</strong> 但前提是這些項目是你為本練習建立的。
移除你建立的任何映像。只有在確認專用的實驗室
資源群組內沒有共用專案、模型或資料後，才將其刪除。停止
本機伺服器並刪除 `chatkit-server/chatkit_onboarding.db` 如果你不再需要其逐字稿。

你的代理程式會在由 Microsoft 管理的基礎結構上執行。如要將其用於企業正式環境，並
控制資料的儲存位置 (資料主權、私人網絡、自備 Azure
Cosmos DB / Storage / AI Search) 以及管治其工具，請繼續閱讀
**[課程 5：正式環境中的託管代理程式](../lesson-5-hosted-agents-production/README.md)**, ，當中
會說明 <strong>託管代理程式</strong> 與 <strong>功能主機</strong>.

部署代理程式後，你亦可以 [透過例行程序按排程執行代理程式](../lesson-10-routines/README.md)
(預覽版) 並 [在正式環境中監控代理程式](../lesson-12-production-monitoring/README.md).
如要透過冒煙測試和評估來把關變更，然後推廣已測試的版本，請參閱
[課程 13：代理程式的 CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->