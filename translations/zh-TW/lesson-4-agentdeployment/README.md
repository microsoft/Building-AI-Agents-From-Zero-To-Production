# 課程 4：使用 Microsoft Foundry Hosted Agents + ChatKit 部署代理程式

本課程示範如何將可使用工具的代理程式部署至 Microsoft Foundry 作為託管代理程式，並建立以 ChatKit 為基礎的前端與其互動。

## 架構

託管代理程式是 **單一 `DevOnboardingAgent`** (執行於 `gpt-5.1`) ，使用兩項託管工具回答開發人員入職問題： <strong>檔案搜尋</strong> 工具（搜尋員工目錄向量存放區），以及 **Microsoft Learn MCP** 工具。ChatKit React 前端會與 FastAPI 後端通訊，後端透過 Foundry **Responses API**.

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

1. **Microsoft Foundry 專案** 位於支援託管代理程式及所用工具的區域
   (本課程以美國中北部為例；請查看 [目前的可用性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已驗證 (`az login`)
3. **Azure Developer CLI** (`azd`) 並安裝 Microsoft Foundry 擴充功能（建議用於部署）
4. **Python 3.13** （託管執行階段） (ChatKit 也支援 Python 3.12)，以及 **Node.js 22.12+** （Vite 需要）
5. 一個 `gpt-5.1` 部署及員工目錄向量存放區 <strong>位於同一專案中</strong>. 如有需要，請使用 [課程向量存放區設定指令碼](../../../setup_vector_store.py) 。
6. 具有 **Foundry Project Manager** 角色以進行部署，並為代理程式的身分提供適當的模型與工具存取權。請參閱 [託管代理程式權限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入門

> **為何使用託管代理程式?** 提示代理程式可讓 Foundry 執行一組模型、指示
> 及支援工具的設定；託管代理程式則會執行您自己的程式碼與架構。
> 本課程保留 Microsoft Agent Framework 協調流程、相依性及未來交接的控制權，
> 同時由 Foundry 管理託管作業。
> 以下部署從單一使用工具的入職代理程式開始，而非課程 2–3 的完整多代理程式
> 工作流程。
> 請參閱 [課程 1：選擇代理程式類型](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 再為您自己的情境選擇執行階段。

### 1. 設定環境變數

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署託管代理程式

**選項 A：使用以下方式部署原始碼： `azd` (建議使用；不需要 Docker 或登錄).** 請從
`lesson-4-agentdeployment`開始。資訊清單會使用現有的專案和模型；請勿只為了執行此範例而佈建
新專案。使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1
擴充功能時，非互動式 Python 樣板預設會採用程式碼部署。此處的範本
已選取該方式： `codeConfiguration` 指定 Python 3.13，並 `main.py`. `azd deploy` 上傳
原始碼以進行遠端建置；它 <strong>不會</strong> 建置旁邊的 Dockerfile。服務的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 會排除虛擬環境、 `.env` 檔案及
其他本機成品，不會將其上傳。部署及呼叫可能會產生費用。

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

請為 `init`使用全新的目標目錄；之後執行 `azd` 的命令並在該
初始化的副本中變更代理程式。請使用專案 **資源 ID** 作為 `--project-id`，而非其 HTTPS API 端點。
部署會讀取 `azd` 環境， <strong>而非</strong> 您的課程 `.env`。Foundry 會注入相關值；資訊清單會提供模型及向量存放區值。請等候您的版本顯示 `FOUNDRY_PROJECT_ENDPOINT`;
狀態。
<strong>作用中</strong>, 然後在課程中將 `HOSTED_AGENT_NAME` 設定為 `.env` 已部署的 <strong>代理程式名稱</strong>
（取自 `show`）。重複使用其他人的代理程式名稱會建立其代理程式的一個版本。
如需檢視端點、工作階段檔案及記錄，請參閱 [操作已部署的託管
代理程式](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
另請參閱 [使用 Agent Framework 託管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**選項 B：註冊自己的 Linux 容器.** 使用現有的登錄。您需要推送權限
而 Foundry 專案的受控識別需要具備 **AcrPull** (或 **Container Registry Repository
Reader** 角色（適用於啟用 ABAC 的登錄）)。請參閱 [容器需求與權限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
將課程中的 `IMAGE_URI` 設定為登錄登入伺服器、存放庫及唯一標籤。 `.env` 從
開始。Foundry 會自動佈建每個已註冊的版本。選用的 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

登錄 Bicep [僅會建立 ACR 與資源群組；不會設定 Foundry 或指派登錄角色。](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. 啟動 ChatKit 後端

### 在

存放庫根目錄的新終端機中 **執行。伺服器會載入**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

。前往 `../.env`檢查本機就緒狀態 `http://127.0.0.1:8001/health` 而不呼叫 Foundry。傳送訊息時，它會使用您的開發人員身分及指定代理程式的預設版本。
ChatKit 會保留自己的本機 SQLite 對話記錄，並在每一輪傳送近期訊息。
4. 啟動 ChatKit 前端
在另一個

### 存放庫根目錄的新終端機中

執行。開啟 **。Vite 會將**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

代理至 `http://localhost:3000`；如果您變更 `/chatkit` 後端連接埠，請在啟動 Vite 時設定 `127.0.0.1:8001`。兩個伺服器都是
僅供單一使用者使用的本機示範 `BACKEND_URL` 請勿將 Proxy 或後端公開給其他使用者。正式環境需要驗證、使用者專屬的 **存放區內容、同源**.
路由，以及在前端建置時註冊的公開
。瀏覽器也需要能存取 OpenAI ChatKit CDN。 `/chatkit` 5. 測試應用程式 `VITE_CHATKIT_API_DOMAIN_KEY`
在瀏覽器中開啟

### 並嘗試以下查詢：

員工搜尋 `http://localhost:3000` 「我剛加入這裡

**有人曾在 Microsoft 工作過嗎？」:**
- 「誰有使用 Azure Functions 的經驗？」! 學習資源
- 「請為我建立 Kubernetes 學習路徑」

**「雲端架構方面我應該考取哪些認證？」:**
- 程式設計協助
- 「請幫我撰寫連線至 CosmosDB 的 Python 程式碼」

**「示範如何建立 Azure Function」:**
- 涵蓋兩項工具的問題
- 「我即將擔任雲端工程師。我應該和誰聯繫，又該學習什麼？」

**專案結構:**
- 代理程式及其工具

## 託管代理程式是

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

## 單一代理程式

，定義於 **中，負責處理三個入職領域。它不會協調多個個別子代理程式，而是將每項功能公開為工具** (`DevOnboardingAgent`或直接依賴模型 `hosted-agent/main.py`) 來處理 (功能):

| 處理方式 | 工具 | 員工搜尋與聯繫 |
|-----------|------------------|------|
| **Foundry 託管的檔案搜尋，搜尋員工目錄向量存放區** | 學習與訓練 | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Microsoft Learn MCP 伺服器** | 託管 MCP 工具 (程式設計協助) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>由</strong> | 模型直接處理 — 不使用外部工具 `gpt-5.1` 代理程式是使用 | — |

建立的 `Agent(client=client, ...)` ，並透過連接埠 8088 提供服務，搭配
`ResponsesHostServer(agent).run()`使用。主機介接器會處理 Responses 歷程記錄；內部模型
用戶端不會另外儲存重複的對話記錄。

> **設計說明.** 本課程較早期的草稿使用了 `HandoffBuilder` 多代理程式工作流程 (（分流 → 專家代理程式）)。正式提供的代理程式是單一的工具使用型代理程式，對於入職問答而言，部署及推理都較為簡單。如需多代理程式協調流程及交接的範例，請參閱課程 2 和課程 3。

## 對託管代理程式進行冒煙測試 (CI 閘道)

成功部署託管代理程式，只能證明控制平面接受了
定義，並 <strong>不能</strong> 證明代理程式確實會回答。缺少相依性、
模型路由錯誤或連線過期，都可能讓代理程式顯示成功卻毫無回應。

本課程提供精簡的 <strong>冒煙測試</strong> 作為快速、低成本的部署後
閘道。它會使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action，將提示 POST 至代理程式的 Foundry **Responses** 端點
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
並檢查傳回的文字。它能在幾秒內找出部署故障、驗證回歸、
系統提示漂移及執行緒問題。

> 冒煙測試 <strong>不是</strong> 課程 3 完整評估的替代品
> [— 而是補充。冒煙測試](../lesson-3-agent-evals/README.md) 可回答
> 代理程式是否可連線、有回應，並遵循基本提示預期 *"；評估則回答?"*;
> 回應品質如何 *"。每次部署都執行這個低成本閘道。?"*. 測試內容

### 測試目錄位於

，涵蓋代理程式的三個領域、提示遵循及多輪對話執行緒： [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
測試

| 驗證內容 | 代理程式會回應非空且切題的文字 |
|------|------------------|
| `reachability` | 檔案搜尋領域會傳回正常的 |
| `employee-search` | 回覆取決於資料 `200` (學習領域會呼應主題，並產生類似學習路徑的回答) |
| `learning-path` | 程式設計領域會傳回格式類似 Python 程式碼的回答 |
| `coding-assistance` | 回覆不會使用特定的蛋糕食譜詞彙；這只是替代性指標，不是品質評估 |
| `prompt-adherence-offtopic` | 透過以下項目保留跨回合的對話狀態： |
| `threading-turn-1/2` | 在 CI 中執行 `previous_response_id` |

### 此

Foundry 課程驗證工作流程 [會檢查 Python 行為、前端建置、部署封裝及文件，不需要 Azure](../../../.github/workflows/smoke-test-hosted-agent.yml)
帳戶。請參閱
驗證範例 [了解本機命令。](../README.md#validate-the-samples) 連線至 Azure 的冒煙測試是獨立的：在 Actions 中，選取
Foundry 課程驗證 → 執行 **工作流程
於** ，選取 `main`並指定現有代理程式。測試會傳送可能計費的提示； `hosted` 但不會部署資源。
為此冒煙測試工作設定此存放庫的

變數 <strong>與</strong> 祕密 **：** 類型

| 名稱 | 值 | 變數 |
|------|------|-------|
| 變數 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 已部署代理程式名稱 | `HOSTED_AGENT_NAME` | 例如 (— 必須符合您的部署 `dev-onboarding` 祕密) |
| OIDC 聯合身分識別（用於 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | 執行器身分需要在 `azure/login` |

範圍內具備 **Foundry User** 角色 **Foundry 專案** ，以執行此
範例的 Responses 和對話作業。此角色先前稱為 **Azure AI User**;
；其角色 ID 不變。重新命名期間請使用角色 ID：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本機執行

您可以在推送前執行相同的測試目錄。取得範圍為
`https://ai.azure.com/` 的資料平面權杖，並將執行器指向您的部署：

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

結束代碼： `0` 全部通過， `1` 有斷言失敗， `2` 執行器錯誤 (測試目錄錯誤 / 權杖).

## 驗證內容

於 2026 年 12 月 10 日，使用臨時 Microsoft Foundry 專案及 `gpt-5.1` 部署進行檢查。

| 步驟 | 結果 |
|------|--------|
| `setup_vector_store.py` 會等候索引完成，然後由代理程式回答員工目錄問題 | 即時執行 |
| 在本機執行託管代理程式：取得根據目錄內容的回答，以及程式設計回答 | 即時執行 |
| 選項 A 原始碼部署， `show`, `doctor`在同一個工作階段中呼叫兩次，並回想第一輪的內容 | 使用較早版本的 `azure.ai.agents` 擴充功能進行即時執行 (beta.22) ，並再次使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1 |
| 中的冒煙測試 `hosted-agent/tests/smoke-tests.json` 對已部署的代理程式進行測試 | 第一次執行時 7 項中通過 6 項，因為代理程式回答了不相關的請求。已收緊 `main.py` 中的範圍指示，之後在兩種工具鏈上重播皆通過 7 項 |
| 使用 ChatKit 後端連線已部署的代理程式：串流回覆，以及重新啟動後重播對話 | 僅使用較早版本的擴充功能建置進行即時執行。前端已完成建置，但未透過瀏覽器操作 |
| `azd ai agent delete --force` | 即時執行；代理程式及其版本已移除 |
| 離線測試 (`hosted-agent` 2, `chatkit-server` 4)、容器建置與 `/readiness` 探測 | 本機測試和容器建置皆通過； `/readiness` 會傳回 HTTP 200，且 Docker 健康檢查通過。這些已設定為提取要求 CI 檢查；改寫後的工作流程尚未在 GitHub 上執行 |

**未執行:** 選項 B (`deploy.py` 將映像推送至自己的登錄檔並註冊映像)，以及
手動 GitHub Actions 冒煙測試工作，以及 GitHub 託管的 CI 容器建置。

## 疑難排解

### Agent 無回應
- 確認託管代理程式已部署並在 Microsoft Foundry 中執行
- 確認 `HOSTED_AGENT_NAME` 符合您的部署，且某個發行版本為 <strong>使用中</strong>

### 向量儲存區錯誤
- 確認 `VECTOR_STORE_ID` 設定正確
- 確認向量儲存區包含員工資料

### 驗證錯誤
- 執行 `az login` 以重新整理認證
- 確認您可以存取 Microsoft Foundry 專案

## 資源

- [Microsoft Foundry 託管代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自行託管範例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 對 Microsoft Foundry Agents 執行冒煙測試 (部落格)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 後續步驟

若要使用一個 <strong>專用測試代理程式</strong>, 執行 `azd ai agent show --output json` （於初始化的複本中）
並在執行前確認名稱 `azd ai agent delete --force`。這會刪除 <strong>所有版本</strong>
並終止代理程式的工作階段。移除任何測試對話、員工目錄
向量儲存區 <strong>及另外上傳的來源檔案</strong> 但僅限於您為本練習建立的項目。
移除您建立的任何映像。只有在確認專用實驗室
資源群組中不包含共用專案、模型或資料後，才將其刪除。停止
本機伺服器，並刪除 `chatkit-server/chatkit_onboarding.db` （若您不再需要其逐字稿）。

您的代理程式會在 Microsoft 管理的基礎架構上執行。若要將其帶入企業正式環境——
控管資料的存放位置 (資料主權、私人網路，以及自備 Azure
Cosmos DB / Storage / AI Search) 並管理其工具——請繼續閱讀
**[第 5 課：正式環境託管代理程式](../lesson-5-hosted-agents-production/README.md)**, 其中
說明了 **Hosted Agents** 與 **Capability Hosts**.

部署代理程式後，您也可以 [透過例行程序排程執行](../lesson-10-routines/README.md)
(預覽版) 並 [在正式環境中監控](../lesson-12-production-monitoring/README.md).
若要透過冒煙測試和評估來控管變更，然後升級已測試的版本，請參閱
[第 13 課：代理程式的 CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->