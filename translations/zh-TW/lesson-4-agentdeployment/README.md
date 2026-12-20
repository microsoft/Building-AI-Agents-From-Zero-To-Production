# 課程 4：使用 Microsoft Foundry Hosted Agents + ChatKit 部署代理程式

本課程示範如何將會使用工具的代理程式部署至 Microsoft Foundry，作為託管代理程式，並建立以 ChatKit 為基礎的前端與其互動。

## 架構

託管代理程式是 **單一 `DevOnboardingAgent`** (執行於 `gpt-5.1`) ，並使用兩個託管工具回答開發人員到職相關問題： **File Search** 工具，搜尋員工目錄向量儲存區，以及 **Microsoft Learn MCP** 工具。ChatKit React 前端會與 FastAPI 後端通訊，後端則透過 Foundry **Responses API**.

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

## 必要條件

1. **Microsoft Foundry 專案** 位於支援託管代理程式及所用工具的區域
   (課程範例使用 North Central US；請確認 [目前是否支援](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已驗證 (`az login`)
3. **Azure Developer CLI** (`azd`) 並安裝 Microsoft Foundry 擴充功能（建議部署方式會用到）
4. **Python 3.13** 供託管執行階段使用 (ChatKit 也支援 Python 3.12)，以及 **Node.js 22.12+** 供 Vite 使用
5. 一個 `gpt-5.1` 部署項目及員工目錄向量儲存區 <strong>位於同一個專案中</strong>. 必要時請使用 [課程向量儲存區設定指令碼](../../../setup_vector_store.py) 。
6. 具備 **Foundry Project Manager** 角色以進行部署，且代理程式身分須具備適當的模型和工具存取權。請參閱 [託管代理程式權限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入門

> **為何使用託管代理程式?** 提示代理程式可讓 Foundry 執行由模型、指示
> 及支援的工具組成的設定；託管代理程式則會執行您自己的程式碼和架構。
> 本課程保留 Microsoft Agent Framework 協調流程、相依性及未來
> 交接流程的控制權，同時由 Foundry 管理託管作業。
> 以下部署從單一會使用工具的到職代理程式開始，而非課程 2–3 中的完整多代理程式
> 工作流程。
> 請參閱 [課程 1 的代理程式類型選擇指南](../lesson-1-agent-design/README.md#choosing-an-agent-type)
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
擴充功能時，非互動式 Python 範本預設會使用程式碼部署。此處的範本
已預先選取此方式： `codeConfiguration` 指定 Python 3.13，並 `main.py`. `azd deploy` 上傳
來源以進行遠端建置；不會 <strong>建置</strong> 旁邊的 Dockerfile。服務的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 會將虛擬環境、 `.env` 檔案和
其他本機成品排除在上傳內容之外。部署和叫用可能會產生費用。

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

請使用新的目標目錄來執行 `init`；後續 `azd` 指令以及代理程式變更都在該
初始化的副本中進行。請使用專案的 **資源 ID** 作為 `--project-id`，不要使用其 HTTPS API 端點。
部署會讀取 `azd` 環境， <strong>而非</strong> 您的課程 `.env`。Foundry 會注入 `FOUNDRY_PROJECT_ENDPOINT`;
資訊清單提供模型和向量儲存區值。請等候您的版本顯示
<strong>作用中</strong>, ，然後在課程的 `HOSTED_AGENT_NAME` 中設定 `.env` 為 <strong>已部署的代理程式名稱</strong>
（來自 `show`）。重複使用他人的代理程式名稱會建立該代理程式的版本。
若要檢查端點、工作階段檔案和記錄，請參閱 [操作已部署的託管
代理程式](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
請參閱 [使用 Agent Framework 進行託管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**選項 B：註冊自己的 Linux 容器.** 請使用現有登錄。您需要推送存取權
而 Foundry 專案的受控識別需要具備 **AcrPull** (或 **Container Registry Repository
Reader** （適用於啟用 ABAC 的登錄）)。請參閱 [容器需求和權限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
在課程的 `IMAGE_URI` 中設定 `.env` 為登錄登入伺服器、存放庫和唯一標籤。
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

Foundry 會自動佈建每個已註冊的版本。選用的 [登錄 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
只會建立 ACR 和資源群組；不會設定 Foundry 或指派登錄角色。

### 3. 啟動 ChatKit 後端

在 <strong>存放庫根目錄開啟新的終端機</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

伺服器會載入 `../.env`。前往 `http://127.0.0.1:8001/health` 檢查本機就緒狀態
而不呼叫 Foundry。傳送訊息時，伺服器會使用您的開發人員身分和指定代理程式的預設版本。
ChatKit 會在本機使用自己的 SQLite 對話記錄，並在每輪對話中傳送近期訊息。
。

### 4. 啟動 ChatKit 前端

在另一個 <strong>存放庫根目錄開啟新的終端機</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

開啟 `http://localhost:3000`。Vite 會將 `/chatkit` 代理至 `127.0.0.1:8001`；若您變更
後端連接埠，請在啟動 Vite 時設定 `BACKEND_URL` 。兩個伺服器都是 <strong>單一使用者的本機示範</strong>.
後端只接受 `/chatkit` 來自完全相符瀏覽器來源的請求
`http://localhost:3000` 且需帶有 `application/json` 內容類型。缺少、
`null`或 Origin 不同的請求都會遭拒，包括沒有來源的命令列 API 呼叫。
這些瀏覽器請求檢查並非驗證機制。
請勿將 Proxy 或後端公開給其他使用者。正式環境需要驗證、使用者專屬的
儲存區內容、同源 `/chatkit` 路由，以及在前端建置時註冊的公開 `VITE_CHATKIT_API_DOMAIN_KEY`
。瀏覽器也必須能存取 OpenAI ChatKit CDN。

### 5. 測試應用程式

在瀏覽器中開啟 `http://localhost:3000` 並嘗試以下查詢：

**員工搜尋:**
- 「我是新來的! 有人曾在 Microsoft 工作過嗎？」
- 「誰有 Azure Functions 的經驗？」

**學習資源:**
- 「請為我建立一份 Kubernetes 學習路徑」
- 「我應該考取哪些雲端架構認證？」

**程式碼協助:**
- 「請協助我撰寫連線至 CosmosDB 的 Python 程式碼」
- 「示範如何建立 Azure Function」

**涵蓋兩種工具的問題:**
- 「我即將擔任雲端工程師。該與誰聯繫，又該學習什麼？」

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

託管代理程式是 <strong>單一代理程式</strong> (`DevOnboardingAgent`，定義於 `hosted-agent/main.py`) ，負責處理三個到職領域。它不會協調個別子代理程式，而是將各項功能公開為工具 (或直接依賴模型):

| 功能 | 處理方式 | 工具 |
|-----------|------------------|------|
| <strong>員工搜尋與聯繫</strong> | Foundry 託管的 File Search，搜尋員工目錄向量儲存區 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>學習與訓練</strong> | Microsoft Learn MCP 伺服器 (託管 MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>程式碼協助</strong> | 由 `gpt-5.1` 模型直接處理 — 不使用外部工具 | — |

代理程式會以 `Agent(client=client, ...)` 建立，並透過連接埠 8088 提供服務，使用
`ResponsesHostServer(agent).run()`。主機介接器會處理 Responses 歷程記錄；內部模型
用戶端不會再儲存一份重複的對話記錄。

> **設計說明.** 本課程較早的草稿使用了 `HandoffBuilder` 多代理程式工作流程 (分流 → 專家代理程式)。正式提供的代理程式是單一會使用工具的代理程式，對於到職問答情境而言，部署和理解都較簡單。如需多代理程式協調流程和交接的範例，請參閱課程 2 和課程 3。

## 託管代理程式冒煙測試 (CI 閘道)

託管代理程式部署「成功」只代表控制平面接受了
定義，並不 <strong>代表</strong> 代理程式確實能回答問題。相依性遺漏、
模型路由錯誤或連線過期，都可能讓代理程式呈現綠燈但毫無回應。

本課程提供輕量級的 <strong>冒煙測試</strong> 作為快速、低成本的部署後
閘道。它會使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action，將提示 POST 至代理程式的 Foundry **Responses** 端點
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
並對傳回文字進行斷言。它能在幾秒內找出部署故障、驗證回歸、
系統提示偏移及執行緒處理問題。

> 冒煙測試 <strong>並非</strong> 課程 3 完整評估的替代方案
> [課程 3](../lesson-3-agent-evals/README.md) — 而是互補方式。冒煙測試會
> 回答 *"代理程式是否可連線、有回應，並遵循基本提示要求?"*;
> 評估則回答 *"回應品質如何?"*. 每次部署都執行這個低成本閘道。

### 測試項目

測試目錄位於 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
並涵蓋代理程式的三個領域，以及提示遵循度和多輪對話執行緒：

| 測試 | 驗證內容 |
|------|------------------|
| `reachability` | 代理程式會回應非空且符合主題的文字 |
| `employee-search` | 檔案搜尋領域會傳回正常的 `200` (回覆，且內容取決於資料) |
| `learning-path` | 學習領域會呼應主題並產生路徑式回答 |
| `coding-assistance` | 程式碼領域會傳回格式類似程式碼的 Python 回答 |
| `prompt-adherence-offtopic` | 回覆不會使用特定蛋糕食譜詞彙；這只是替代指標，並非品質評估 |
| `threading-turn-1/2` | 對話狀態會透過 `previous_response_id` |

### 在 CI 中執行

此 [Foundry 課程驗證工作流程](../../../.github/workflows/smoke-test-hosted-agent.yml)
會檢查 Python 行為、前端建置、部署封裝和文件，不需要 Azure
帳戶。請參閱 [驗證範例](../README.md#validate-the-samples) 以查看本機指令。
連線至 Azure 的冒煙測試為獨立項目：在 Actions 中選擇 **Foundry 課程驗證 → Run
工作流程** 於 `main`，選擇 `hosted` 並指定現有代理程式。測試會傳送計費提示；
不會部署資源。

請為冒煙測試作業設定以下存放庫 <strong>變數</strong> 和 <strong>密碼</strong> ：

| 類型 | 名稱 | 值 |
|------|------|-------|
| 變數 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 變數 | `HOSTED_AGENT_NAME` | 已部署的代理程式名稱 (例如 `dev-onboarding` — 必須符合您的部署) |
| 密碼 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC 聯合身分識別，用於 `azure/login` |

執行器身分識別必須在 **Foundry User** 角色，範圍為 **Foundry 專案** ，以執行此
範例的 Responses 和對話作業。此角色先前稱為 **Azure AI User**;
其角色 ID 未變更。在重新命名推行期間，請使用角色 ID：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本機執行

推送前可先執行相同的測試目錄。取得範圍限定為
`https://ai.azure.com/` 的資料平面權杖，並將執行器指向您的部署：

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

結束代碼： `0` 全部通過， `1` 有斷言失敗， `2` 執行器錯誤 (目錄錯誤 / 權杖).

## 驗證內容

已於 2026 年 12 月 10 日，使用一次性 Microsoft Foundry 專案搭配 `gpt-5.1` 部署進行檢查。

| 步驟 | 結果 |
|------|--------|
| `setup_vector_store.py` 等待索引完成，接著代理程式回答員工目錄問題 | 即時執行 |
| 在本機執行託管代理程式：根據目錄內容回答問題，並提供程式碼回答 | 即時執行 |
| 選項 A 來源部署， `show`, `doctor`，在同一工作階段中進行兩次叫用，並回想第一輪內容 | 使用較早版本的 `azure.ai.agents` 擴充功能 (beta.22) ，以及再使用 `azd` 1.40.2 進行即時執行 `azure.ai.agents` 1.3.1 |
| 中的冒煙測試案例 `hosted-agent/tests/smoke-tests.json` 針對已部署的代理程式 | 第一次執行有 7 項中通過 6 項，因為代理程式回答了離題的請求。已收緊 `main.py` 中的範圍指示，之後重播時在兩種工具鏈上均通過 7 項中的 7 項 |
| 使用已部署代理程式測試 ChatKit 後端：串流回覆，以及重新啟動後重播對話 | 僅使用先前建置的擴充功能版本進行即時執行。前端已建置，但未透過瀏覽器操作 |
| `azd ai agent delete --force` | 即時執行；代理程式及其版本已移除 |
| 離線測試 (`hosted-agent` 2, `chatkit-server` 4)、容器建置和 `/readiness` 探測 | 測試和容器建置在本機皆通過； `/readiness` 會傳回 HTTP 200，且 Docker 健康狀態檢查通過。這些已設為提取要求的 CI 檢查；重寫後的工作流程尚未在 GitHub 上執行 |

**未執行:** 選項 B (`deploy.py` 推送至您自己的登錄檔並註冊映像)，以及
手動 GitHub Actions 冒煙測試工作，以及由 GitHub 託管的 CI 容器建置。

## 疑難排解

### 代理程式沒有回應
- 確認託管代理程式已部署，並在 Microsoft Foundry 中執行
- 確認 `HOSTED_AGENT_NAME` 符合您的部署設定，且某個版本已 <strong>啟用</strong>

### 向量儲存區錯誤
- 確認 `VECTOR_STORE_ID` 設定正確
- 確認向量儲存區包含員工資料

### 驗證錯誤
- 執行 `az login` 以重新整理認證
- 確認您有權存取 Microsoft Foundry 專案

## 資源

- [Microsoft Foundry 託管代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自行託管範例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 對 Microsoft Foundry 代理程式進行冒煙測試 (部落格)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 後續步驟

若要使用 <strong>專用測試代理程式</strong>, 請在 `azd ai agent show --output json` 已初始化的複本中執行
並在執行前確認名稱 `azd ai agent delete --force`。這會刪除 <strong>所有版本</strong>
並終止代理程式的工作階段。移除任何測試對話、員工目錄的
向量儲存區 <strong>及其另外上傳的來源檔案</strong> 僅限這些項目是您為本練習建立的情況。
移除您建立的任何映像。刪除專用實驗室
資源群組前，請先確認其中沒有共用的專案、模型或資料。停止
本機伺服器，並刪除 `chatkit-server/chatkit_onboarding.db` 如果您不再需要其文字記錄。

您的代理程式會在 Microsoft 管理的基礎結構上執行。若要將其投入企業級正式環境——
控制資料的存放位置 (資料主權、私人網路、自備 Azure
Cosmos DB / Storage / AI Search) 並管理其工具——請繼續閱讀
**[第 5 課：正式環境中的託管代理程式](../lesson-5-hosted-agents-production/README.md)**, 其中
說明 <strong>託管代理程式</strong> 與 <strong>功能主機</strong>.

部署代理程式後，您也可以 [使用例行程序排程執行](../lesson-10-routines/README.md)
(預覽) 並 [監控其在正式環境中的運作](../lesson-12-production-monitoring/README.md).
若要透過冒煙測試和評估來控管變更，接著推廣已測試的版本，請參閱
[第 13 課：CI/CD（代理程式）](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->