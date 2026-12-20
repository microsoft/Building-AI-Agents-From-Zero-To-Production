# 課堂 4：使用 Microsoft Foundry Hosted Agents + ChatKit 部署代理程式

本課堂示範如何將可使用工具的代理程式部署至 Microsoft Foundry 作為託管代理程式，並建立以 ChatKit 為基礎的前端與之互動。

## 架構

託管代理程式是一個 **單一 `DevOnboardingAgent`** (執行於 `gpt-5.1`) 的代理程式，透過兩項託管工具回答開發人員入職問題： **File Search** 工具，用於搜尋員工目錄向量儲存區，以及 **Microsoft Learn MCP** 工具。ChatKit React 前端會與 FastAPI 後端通訊，而後端會透過 Foundry **Responses API**.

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
   (課程範例使用美國中北部；請查看 [目前可用情況](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已驗證 (`az login`)
3. **Azure Developer CLI** (`azd`) 並安裝 Microsoft Foundry 擴充功能，以便採用建議的部署方式
4. **Python 3.13** 供託管執行階段使用 (ChatKit 亦支援 Python 3.12)，以及 **Node.js 22.12+** 供 Vite 使用
5. 一個 `gpt-5.1` 部署，以及員工目錄向量儲存區 <strong>兩者位於同一專案中</strong>. 如有需要，請使用 [課程向量儲存區設定指令碼](../../../setup_vector_store.py) 。
6. 具備 **Foundry Project Manager** 角色以進行部署，並為代理程式的身分提供適當的模型和工具存取權。請參閱 [託管代理程式權限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入門

> **為何使用託管代理程式?** 提示代理程式可讓 Foundry 執行由模型、指示
> 和支援的工具組成的設定；託管代理程式則會執行您自己的程式碼和架構。
> 本課程保留對 Microsoft Agent Framework 協調、相依性及日後
> 交接的控制權，同時由 Foundry 管理託管。
> 以下部署會從單一可使用工具的入職代理程式開始，而非課堂 2–3 中的完整多代理程式
> 工作流程。
> 如要為自己的情境選擇執行階段，請先重溫 [課堂 1 中的代理程式類型選擇](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 。

### 1. 設定環境變數

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署託管代理程式

**選項 A：部署來源程式碼，使用 `azd` (建議採用；不需要 Docker 或登錄檔).** 請從
`lesson-4-agentdeployment`開始。資訊清單會使用現有專案和模型；請勿僅為執行此範例而佈建
新專案。使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1
擴充功能時，非互動式 Python 範本預設會採用程式碼部署。此處的範本
已選取該方式： `codeConfiguration` 指定 Python 3.13，並 `main.py`. `azd deploy` 上傳
來源程式碼以進行遠端建置；不會 <strong>建置</strong> 旁邊的 Dockerfile。服務的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 會在上傳時排除虛擬環境、 `.env` 檔案及
其他本機檔案。部署和呼叫可能會產生費用。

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

請使用全新的目標目錄來 `init`；之後請在該 `azd` 已初始化的副本中執行命令並修改代理程式。專案請使用
資源 ID **，而非其 HTTPS API 端點。** 部署程序會讀取 `--project-id`環境，而不是
您的課堂 `azd` 。Foundry 會注入 **，資訊清單則提供模型和向量儲存區的值。請等候版本顯示** 作用中 `.env`，然後在課堂中設定 `FOUNDRY_PROJECT_ENDPOINT`;
為
<strong>已部署的代理程式名稱</strong>, ，該名稱可從 `HOSTED_AGENT_NAME` 取得。重用其他人的代理程式名稱會建立其代理程式的另一個版本。 `.env` 如要檢查端點、工作階段檔案和記錄，請參閱 <strong>操作已部署的託管</strong>
代理程式 `show`另請參閱
使用 Agent Framework 進行託管 [選項 B：註冊自己的 Linux 容器
使用現有的登錄檔。您需要推送存取權](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
而且 Foundry 專案的受控識別需要具備 [AcrPull](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**或.** Container Registry Repository
Reader **角色（適用於已啟用 ABAC 的登錄檔）** (。請參閱 **容器需求和權限
將** 設定為登錄檔登入伺服器、存放庫和唯一標籤。)從 [Foundry 會自動佈建每個已註冊的版本。選用的](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
登錄檔 Bicep `IMAGE_URI` 只會建立 ACR 和資源群組；不會設定 Foundry 或指派登錄檔角色。 `.env` 3. 啟動 ChatKit 後端
在存放庫根目錄中開啟 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

新的終端機 [伺服器會載入](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
。前往

### 檢查本機是否就緒

，此操作不會呼叫 Foundry。傳送訊息時，伺服器會使用您的開發人員身分和指定代理程式的預設版本 **。ChatKit 會將對話逐字稿儲存在自己的本機 SQLite 中，並在每一輪傳送最近的訊息。**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

4. 啟動 ChatKit 前端 `../.env`在存放庫根目錄中開啟另一個 `http://127.0.0.1:8001/health` 新的終端機
開啟
。Vite 會將
代理至

### ；如果您變更

後端連接埠，請在啟動 Vite 時設定 **。兩個伺服器均為**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

僅供單一使用者使用的本機示範 `http://localhost:3000`後端只接受來自完全相符瀏覽器來源的 `/chatkit` 請求 `127.0.0.1:8001`，並要求
內容類型。若請求缺少 Origin、 `BACKEND_URL` Origin 為 **或 Origin 不同，均會遭拒，包括不帶來源的命令列 API 呼叫。**.
這些瀏覽器請求檢查並非驗證機制。 `/chatkit` 請勿將代理或後端公開給其他使用者。正式環境需要驗證、使用者專屬的
`http://localhost:3000` 儲存區情境、同源 `application/json` 路由，以及在前端建置時註冊的公開
`null`。瀏覽器亦須能存取 OpenAI ChatKit CDN。
5. 測試應用程式
在瀏覽器中開啟
並試用以下查詢： `/chatkit` 員工搜尋 `VITE_CHATKIT_API_DOMAIN_KEY`
「我是新來的

### 有人曾在 Microsoft 工作嗎？」

「誰有 Azure Functions 方面的經驗？」 `http://localhost:3000` 學習資源

**「為 Kubernetes 建立學習路徑」:**
- 「我應該考取哪些雲端架構認證？」! 程式設計協助
- 「請協助我撰寫連接 CosmosDB 的 Python 程式碼」

**「示範如何建立 Azure Function」:**
- 涵蓋兩項工具的問題
- 「我剛開始擔任雲端工程師。應該與誰聯絡，又應該學習甚麼？」

**專案結構:**
- 代理程式及其工具
- 託管代理程式是一個

**單一代理程式:**
- ，定義於

## ，負責處理三個入職領域。它不會協調多個子代理程式，而是將每項功能公開為工具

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

## 或直接依賴模型

功能 <strong>處理方式</strong> (`DevOnboardingAgent`工具 `hosted-agent/main.py`) 員工搜尋及聯絡 (Foundry 託管的 File Search，搜尋員工目錄向量儲存區):

| 學習及培訓 | Microsoft Learn MCP 伺服器 | 託管 MCP 工具 |
|-----------|------------------|------|
| <strong>程式設計協助</strong> | 由 | `client.get_file_search_tool(vector_store_ids=[...])` |
| **模型直接處理——不使用外部工具** | 代理程式會以 (建立，並透過連接埠 8088 提供服務，使用) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **。主機介面卡會處理 Responses 歷程記錄；內部模型** | 用戶端不會再儲存重複的逐字稿。 `gpt-5.1` 設計備註 | — |

本課程的早期草稿曾使用 `Agent(client=client, ...)` 多代理程式工作流程
`ResponsesHostServer(agent).run()`分流 → 專責代理程式
。已發布的代理程式是單一可使用工具的代理程式，對於入職問答而言，部署和推理都較簡單。如需多代理程式協調和交接的範例，請參閱課堂 2 和課堂 3。

> **託管代理程式冒煙測試.** CI 閘門 `HandoffBuilder` 成功部署託管代理程式，只能證明控制平面已接受其 (定義，並不)能

## 證明代理程式確實能夠回答問題。相依性遺漏、 (模型路由錯誤或連線已過期，都可能令代理程式顯示成功但毫無回應。)

本課程提供精簡的
冒煙測試 **作為快速、低成本的部署後** 閘門。它會使用
AI Smoke Test

GitHub Action，向代理程式的 Foundry **Responses** 端點傳送 POST 提示，並檢查傳回的文字。它能在數秒內找出部署故障、驗證回歸、
系統提示詞偏移，以及執行緒故障。 [冒煙測試](https://github.com/marketplace/actions/ai-smoke-test)
並非 **用來取代課堂 3 中完整評估的** 測試
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
——而是作為補充。冒煙測試
會回答

> 代理程式是否可連線、有回應，並遵循基本提示預期 **；評估則會回答** 回應品質如何
> [。每次部署都執行這項低成本閘門。](../lesson-3-agent-evals/README.md) 測試內容
> 測試目錄位於 *"，涵蓋代理程式的三個領域、提示遵循情況及多輪對話執行緒：?"*;
> 測試 *"驗證內容?"*. 代理程式會傳回非空且切合主題的文字

### File Search 領域會傳回正常的

回覆內容取決於資料 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
學習領域會呼應主題，並產生路徑式回答

| 程式設計領域會傳回形式上像 Python 程式碼的回答 | 回覆不會包含特定蛋糕食譜詞語；這只是代理指標，並非品質評估 |
|------|------------------|
| `reachability` | 透過 |
| `employee-search` | 跨輪保留對話狀態 `200` (在 CI 中執行) |
| `learning-path` | 工作流程 |
| `coding-assistance` | 會在不需要 Azure 帳戶的情況下，檢查 Python 行為、前端建置、部署封裝和文件。請參閱 |
| `prompt-adherence-offtopic` | 驗證範例 |
| `threading-turn-1/2` | 以了解本機命令。 `previous_response_id` |

### 連線至 Azure 的冒煙測試獨立執行：在 Actions 中選擇

Foundry 課程驗證 → 執行 [工作流程](../../../.github/workflows/smoke-test-hosted-agent.yml)
，使用
，選取 [並指定現有代理程式。此測試會傳送需要付費的提示；](../README.md#validate-the-samples) 不會部署資源。
請為冒煙測試工作設定以下存放庫 **變數
及** 機密： `main`類型 `hosted` 名稱
值

變數 <strong>變數</strong> 已部署的代理程式名稱 <strong>例如</strong> — 必須與您的部署相符

| 機密 | 用於 | 的 OIDC 聯合身分 |
|------|------|-------|
| 執行器身分需要在 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 範圍中具備 | `HOSTED_AGENT_NAME` | Foundry User (角色 `dev-onboarding` Foundry 專案) |
| ，以執行此 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | 範例的 Responses 和對話操作。此角色先前稱為 `azure/login` |

Azure AI User **；其角色 ID 維持不變。角色重新命名過渡期間請使用角色 ID：** 在本機執行 **您可以在推送前執行相同的測試目錄。取得範圍為** 的資料平面權杖，並將執行器指向您的部署：
結束代碼： **全部通過，**;
斷言失敗，

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 執行器錯誤

測試目錄無效
`https://ai.azure.com/` 權杖

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

已驗證的內容 `0` 於 2026 年 12 月 10 日使用臨時 Microsoft Foundry 專案及 `1` 部署進行檢查。 `2` 步驟 (結果 / 等候索引完成，然後代理程式回答員工目錄問題).

## 即時執行

託管代理程式在本機執行：根據目錄提供答案，並回答程式設計問題 `gpt-5.1` 即時執行

| 選項 A 來源部署， | 在同一個工作階段中呼叫兩次，並回想第一輪內容 |
|------|--------|
| `setup_vector_store.py` 使用較早版本的 | 擴充功能 |
| beta.22 | 執行，即使用 |
| 1.40.2 和 `show`, `doctor`中的冒煙測試案例 | 對已部署的代理程式進行測試 `azure.ai.agents` 首次執行時，7 項中有 6 項通過，因為代理程式回答了一項離題請求。其後收緊了 (中的範圍指示，重播測試便在兩種工具鏈上均達到 7 項全數通過) 第一項執行在 7 項中通過 6 項，因為代理程式回答了離題請求。收緊 `azd` 中的範圍指示後重播測試，兩種工具鏈均達到 7 項全數通過 `azure.ai.agents` 1.3.1 |
| 對已部署的代理程式執行測試 `hosted-agent/tests/smoke-tests.json` 使用較早版本的擴充功能執行即時測試 | beta.22 `main.py` ，並再次使用 1.40.2 |
| 針對已部署的代理程式測試 ChatKit 後端：串流回覆、重新啟動後重播對話 | 只使用較早版本的擴充功能組建進行即時執行。前端已完成組建，但未透過瀏覽器操作 |
| `azd ai agent delete --force` | 即時執行；代理程式及其版本已移除 |
| 離線測試 (`hosted-agent` 2, `chatkit-server` 4)、容器組建及 `/readiness` 探測 | 測試及容器組建在本機均成功； `/readiness` 傳回 HTTP 200，且 Docker 健康狀態檢查成功。這些項目已設定為提取要求 CI 檢查；改寫後的工作流程尚未在 GitHub 上執行 |

**未執行:** 選項 B (`deploy.py` 推送至您自己的登錄檔並註冊映像)，
手動 GitHub Actions 冒煙測試工作，以及由 GitHub 託管的 CI 容器組建。

## 疑難排解

### 代理程式沒有回應
- 確認已在 Microsoft Foundry 中部署並執行託管代理程式
- 檢查 `HOSTED_AGENT_NAME` 是否符合您的部署設定，以及某個版本是否 <strong>處於作用中狀態</strong>

### 向量儲存庫錯誤
- 確保 `VECTOR_STORE_ID` 設定正確
- 確認向量儲存庫包含員工資料

### 驗證錯誤
- 執行 `az login` 以重新整理認證
- 確保您有權存取 Microsoft Foundry 專案

## 資源

- [Microsoft Foundry 託管代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自行託管範例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 冒煙測試 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 對 Microsoft Foundry 代理程式進行冒煙測試 (網誌)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 後續步驟

對於 <strong>專用測試代理程式</strong>, 請在 `azd ai agent show --output json` 已初始化的副本中執行
並在執行前確認名稱 `azd ai agent delete --force`。這會刪除 <strong>所有版本</strong>
並終止代理程式的工作階段。移除任何測試對話、員工目錄
向量儲存庫 <strong>及其另外上載的來源檔案</strong> 但僅限於您為本練習建立的項目。
移除您建立的任何映像。只有在確認專用實驗室
資源群組中不含任何共用專案、模型或資料後，才將其刪除。停止
本機伺服器，並刪除 `chatkit-server/chatkit_onboarding.db` 如果您不再需要其逐字稿。

您的代理程式會在由 Microsoft 管理的基礎結構上執行。若要將其用於企業生產環境——
控制資料的儲存位置 (資料主權、私人網絡、自備 Azure
Cosmos DB / Storage / AI Search) 以及管治其工具——請繼續參閱
**[課程 5：生產環境中的託管代理程式](../lesson-5-hosted-agents-production/README.md)**, 其中
說明以下兩者之間的重要差異： <strong>託管代理程式</strong> 與 **功能主機。**.

部署代理程式後，您亦可以 [使用例行工作按排程執行代理程式](../lesson-10-routines/README.md)
(預覽版) 並 [在生產環境中監控代理程式](../lesson-12-production-monitoring/README.md).
若要透過冒煙測試及評估來管控變更，然後推廣經測試的版本，請參閱
[課程 13：CI/代理程式的 CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->