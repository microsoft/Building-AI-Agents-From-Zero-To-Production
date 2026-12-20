# 課堂 4：使用 Microsoft Foundry Hosted Agents + ChatKit 部署代理程式

本課堂示範如何將可使用工具的代理程式部署至 Microsoft Foundry，作為 hosted agent，並建立以 ChatKit 為基礎的前端與之互動。

## 架構

Hosted agent 是一個 **單一代理程式 `DevOnboardingAgent`** (執行於 `gpt-5.1`) ，利用兩個 hosted tools 回答開發人員入職問題： **File Search** 工具會搜尋員工目錄向量儲存區，而 **Microsoft Learn MCP** 工具則提供 Microsoft Learn 資訊。ChatKit React 前端會連接至 FastAPI 後端，再由後端透過 Foundry **Responses API**.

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

1. **Microsoft Foundry 專案** 位於支援 hosted agents 及所用工具的區域
   (課程範例使用 North Central US；請查閱 [目前的可用情況](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已完成驗證 (`az login`)
3. **Azure Developer CLI** (`azd`) 並已安裝 Microsoft Foundry 擴充功能，以便按建議方式部署
4. **Python 3.13** 供 hosted runtime 使用 (ChatKit 亦支援 Python 3.12)，以及 **Node.js 22.12+** 供 Vite 使用
5. 同一個專案中需要有 `gpt-5.1` 部署項目和員工目錄向量儲存區 <strong>的</strong>. 如有需要，請使用 [課程向量儲存區設定指令碼](../../../setup_vector_store.py) 。
6. 部署需要 **Foundry Project Manager** 角色，代理程式的身分亦須具備適當的模型和工具存取權限。請參閱 [hosted agent 權限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入門

> **為何使用 hosted agent?** Prompt agent 讓 Foundry 執行由模型、指示
> 及支援工具組成的設定；hosted agent 則會執行你自己的程式碼和框架。
> 本課程讓你繼續掌控 Microsoft Agent Framework 的協調、相依項目及日後的
> 交接流程，同時由 Foundry 管理代管。
> 以下部署會從單一可使用工具的入職代理程式開始，而非課堂 2–3 中的完整多代理程式
> 工作流程。
> 如要選擇適合自己情境的 runtime，請先重溫 [課堂 1 的「選擇代理程式類型」](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 。

### 1. 設定環境變數

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署 Hosted Agent

**選項 A：部署來源程式碼，使用 `azd` (建議採用；無需 Docker 或登錄).** 請由
`lesson-4-agentdeployment`開始。資訊清單會使用現有專案和模型；請勿只為執行此範例而佈建
新專案。使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1
擴充功能時，非互動式 Python scaffold 預設會使用程式碼部署。此處的範本
已選取此方式： `codeConfiguration` 指定 Python 3.13，並 `main.py`. `azd deploy` 上載
來源程式碼以進行遠端建置；它 <strong>不會</strong> 建置旁邊的 Dockerfile。服務會
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 排除虛擬環境、 `.env` 檔案及
其他本機產物，不會將它們包含在上載內容中。部署和呼叫可能會產生費用。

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

請使用新的目標目錄來 `init`；之後執行的 `azd` 指令及代理程式變更都應在該
已初始化的副本中進行。請使用專案的 **資源 ID** 作為 `--project-id`，而非其 HTTPS API 端點。
部署會讀取 `azd` 環境變數， <strong>而不是</strong> 你的課堂 `.env`。Foundry 會注入 `FOUNDRY_PROJECT_ENDPOINT`;
，而資訊清單會提供模型和向量儲存區的值。請等待你的版本顯示
**active**, ，然後在課堂的 `HOSTED_AGENT_NAME` 中設定 `.env` 為 <strong>已部署的代理程式名稱</strong>
，該名稱可在 `show`中找到。重用其他人的代理程式名稱會建立其代理程式的新版本。
如要查看端點、工作階段檔案和記錄，請參閱 [操作已部署的 Hosted Agent
指南](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
另請參閱 [使用 Agent Framework 代管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**選項 B：註冊自己的 Linux 容器.** 使用現有的登錄。你需要具備推送存取權
，而 Foundry 專案的受控身分則需要擁有 **AcrPull** (或 **Container Registry Repository
Reader** 角色（適用於啟用了 ABAC 的登錄）)。請參閱 [容器需求和權限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
在課堂的 `IMAGE_URI` 中設定 `.env` 為登錄登入伺服器、儲存庫及唯一標籤。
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

Foundry 會自動佈建每個已註冊版本。可選用的 [登錄 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
只會建立 ACR 和資源群組；它不會設定 Foundry 或指派登錄角色。

### 3. 啟動 ChatKit 後端

在 <strong>儲存庫根目錄開啟新終端機</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

伺服器會載入 `../.env`。前往 `http://127.0.0.1:8001/health` 檢查本機就緒狀態
而不呼叫 Foundry。你傳送訊息時，它會使用你的開發人員身分及指定代理程式的預設版本。
ChatKit 會將對話記錄保存在本機 SQLite，並在每一輪對話中傳送最近的訊息。
。

### 4. 啟動 ChatKit 前端

在另一個 <strong>儲存庫根目錄開啟新終端機</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

開啟 `http://localhost:3000`。Vite 會將 `/chatkit` 代理至 `127.0.0.1:8001`；如果你更改
後端連接埠，請在啟動 Vite 時設定 `BACKEND_URL` 。兩個伺服器都是 <strong>僅供單一使用者使用的本機示範</strong>.
後端只接受 `/chatkit` 來自完全相符瀏覽器來源的請求，
`http://localhost:3000` 而且請求必須包含 `application/json` 內容類型。若請求缺少 Origin、
`null`Origin 為 null，或 Origin 不相符，便會遭拒，包括不帶 Origin 的命令列 API 呼叫。
這些瀏覽器請求檢查並非驗證機制。
請勿向其他使用者公開 proxy 或後端。正式環境需要驗證、使用者專屬的
儲存區內容、同源 `/chatkit` 路由，以及在前端建置時註冊的公開 `VITE_CHATKIT_API_DOMAIN_KEY`
。瀏覽器亦須能存取 OpenAI ChatKit CDN。

### 5. 測試應用程式

在瀏覽器中開啟 `http://localhost:3000` 並試用以下查詢：

**搜尋員工:**
- 「我剛加入公司! 。有人曾在 Microsoft 工作嗎？」
- 「誰有使用 Azure Functions 的經驗？」

**學習資源:**
- 「為我建立一個 Kubernetes 學習路徑」
- 「我應該考取哪些雲端架構認證？」

**程式編寫協助:**
- 「請協助我撰寫連接 CosmosDB 的 Python 程式碼」
- 「示範如何建立 Azure Function」

**涉及兩種工具的問題:**
- 「我即將開始擔任雲端工程師。我應該聯絡誰，又應該學習甚麼？」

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

Hosted agent 是一個 <strong>單一代理程式</strong> (`DevOnboardingAgent`，定義於 `hosted-agent/main.py`) ，負責處理三個入職範疇。它不會協調多個獨立的子代理程式，而是將各項功能公開為工具 (，或直接依靠模型):

| 功能 | 處理方式 | 工具 |
|-----------|------------------|------|
| <strong>搜尋員工及建立聯繫</strong> | 透過 Foundry hosted File Search 搜尋員工目錄向量儲存區 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>學習及培訓</strong> | Microsoft Learn MCP 伺服器 (hosted MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>程式編寫協助</strong> | 由 `gpt-5.1` 模型直接處理 — 不使用外部工具 | — |

代理程式會使用 `Agent(client=client, ...)` 建立，並在連接埠 8088 上提供服務，搭配
`ResponsesHostServer(agent).run()`。主機介面卡會處理 Responses 歷程記錄；內部模型
用戶端不會另外儲存重複的對話記錄。

> **設計備註.** 本課程的早期草稿曾使用 `HandoffBuilder` 多代理程式工作流程 (分流 → 專家代理程式)。正式提供的代理程式是單一可使用工具的代理程式，對於入職問答而言，部署和推理都較簡單。如需多代理程式協調及交接流程的範例，請參閱課堂 2 和課堂 3。

## 對 Hosted Agent 進行基本測試 (CI 閘道)

成功部署 hosted agent，只能證明控制平面已接受其
定義；這並 <strong>不能</strong> 證明代理程式確實會回答問題。缺少相依項目、
模型路由錯誤或連線已過期，都可能令代理程式顯示成功，卻毫無回應。

本課程提供輕量級的 <strong>基本測試</strong> 作為快速、低成本的部署後
閘道。它使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action，向代理程式的 Foundry **Responses** 端點傳送 POST 提示
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
並驗證傳回的文字。它可在數秒內偵測部署故障、驗證回歸、
系統提示詞偏移及對話串處理故障。

> 基本測試 <strong>並非</strong> 取代課堂 3 中的完整評估，
> [課堂 3](../lesson-3-agent-evals/README.md) 而是補充它。基本測試會
> 回答「 *"代理程式能否連線、作出回應，以及遵循基本提示要求?"*;
> ？」；評估則會回答「 *"回應的質素如何?"*. ？」。每次部署都執行這個低成本閘道。

### 測試內容

測試目錄位於 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
，涵蓋代理程式的三個範疇、提示詞遵從情況及多輪對話處理：

| 測試 | 驗證內容 |
|------|------------------|
| `reachability` | 代理程式會以非空且切題的文字回應 |
| `employee-search` | File Search 範疇會傳回有效回應， `200` (而回應內容會視乎資料而定) |
| `learning-path` | 學習範疇會呼應主題，並提供路徑式答案 |
| `coding-assistance` | 程式編寫範疇會傳回格式類似程式碼的 Python 答案 |
| `prompt-adherence-offtopic` | 回應不會包含特定的蛋糕食譜用語；這只是代理指標，並非質素評估 |
| `threading-turn-1/2` | 透過對話狀態在不同輪次之間保留狀態 `previous_response_id` |

### 在 CI 中執行

此 [Foundry 課程驗證工作流程](../../../.github/workflows/smoke-test-hosted-agent.yml)
會在沒有 Azure 帳戶的情況下檢查 Python 行為、前端建置、部署封裝及說明文件。
請參閱 [驗證範例](../README.md#validate-the-samples) 以了解本機指令。
連接 Azure 的基本測試是獨立的：在 Actions 中選擇 **Foundry course validation → Run
workflow** ，選取 `main`，然後指定現有代理程式。它會傳送可能產生費用的提示； `hosted` 不會部署資源。
。

請為基本測試工作設定以下儲存庫 <strong>變數</strong> 及 <strong>密碼</strong> ：

| 類型 | 名稱 | 值 |
|------|------|-------|
| 變數 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 變數 | `HOSTED_AGENT_NAME` | 已部署的代理程式名稱 (例如 `dev-onboarding` — 必須與你的部署相符) |
| 密碼 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC 聯合身分識別，適用於 `azure/login` |

Runner 身分需要在 **Foundry User** 角色，範圍為 **Foundry 專案** ，以執行此
範例的 Responses 和對話操作。此角色先前稱為 **Azure AI User**;
；其角色 ID 維持不變。在重新命名推出期間，請使用角色 ID：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本機執行

你可以在推送前執行相同的測試目錄。取得範圍設為
`https://ai.azure.com/` 的資料平面權杖，並將 Runner 指向你的部署：

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

結束代碼： `0` 全部通過， `1` 有斷言失敗， `2` Runner 錯誤 (測試目錄格式錯誤 / 權杖錯誤).

## 驗證內容

於 2026 年 12 月 10 日，在一個臨時 Microsoft Foundry 專案中，使用 `gpt-5.1` 部署進行檢查。

| 步驟 | 結果 |
|------|--------|
| `setup_vector_store.py` 等待索引完成，然後代理程式回答員工目錄相關問題 | 實際執行 |
| 在本機執行 Hosted Agent：提供以目錄資料為依據的答案，以及程式編寫答案 | 實際執行 |
| 選項 A 來源程式碼部署， `show`, `doctor`在同一個工作階段中呼叫兩次，並回想第一輪的內容 | 使用較早版本的 `azure.ai.agents` 擴充功能實際執行 (beta.22) ，並再次使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1 |
| 中的基本測試案例 `hosted-agent/tests/smoke-tests.json` 針對已部署的代理程式 | 第一次執行時，7 項中有 6 項通過，因為代理程式回答了一個離題請求。後來收緊了 `main.py` 中的範圍指示詞，重試後兩種工具鏈都達到 7 項全數通過 |
| ChatKit 後端連接已部署的代理程式：串流回覆，以及重新啟動後重播對話 | 只使用較早的擴充功能組建進行即時測試。前端已組建，但沒有透過瀏覽器操作 |
| `azd ai agent delete --force` | 即時測試；代理程式及其版本已移除 |
| 離線測試 (`hosted-agent` 2, `chatkit-server` 4)、容器組建及 `/readiness` 探測 | 測試和容器組建在本機通過； `/readiness` 會傳回 HTTP 200，而且 Docker 健康狀態檢查通過。這些已設定為提取要求 CI 檢查；改寫後的工作流程尚未在 GitHub 上執行 |

**未執行:** 選項 B (`deploy.py` 推送至你自己的登錄檔並註冊映像)，
手動 GitHub Actions 冒煙測試工作，以及由 GitHub 託管的 CI 容器組建。

## 疑難排解

### 代理程式沒有回應
- 確認託管代理程式已在 Microsoft Foundry 中部署並執行
- 檢查 `HOSTED_AGENT_NAME` 是否與你的部署相符，以及某個發行版本是否 <strong>為使用中</strong>

### 向量資料庫錯誤
- 確保 `VECTOR_STORE_ID` 設定正確
- 確認向量資料庫包含員工資料

### 驗證錯誤
- 執行 `az login` 以重新整理認證
- 確保你有權存取 Microsoft Foundry 專案

## 資源

- [Microsoft Foundry 託管代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自行託管範例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 冒煙測試 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 對 Microsoft Foundry 代理程式進行冒煙測試 (網誌)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式的復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式和自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 後續步驟

如要建立一個 <strong>專用測試代理程式</strong>, 請在 `azd ai agent show --output json` 已初始化的副本中執行
並在執行前確認名稱 `azd ai agent delete --force`。這會刪除 <strong>所有版本</strong>
並終止代理程式的工作階段。移除任何測試對話、員工目錄
向量資料庫 <strong>及其另外上傳的來源檔案</strong> 但前提是你只為本練習建立了這些項目。
移除你建立的任何映像。只有在確認專用實驗室
資源群組不包含任何共用專案、模型或資料後，才將其刪除。停止
本機伺服器，並刪除 `chatkit-server/chatkit_onboarding.db` 如果你不再需要其文字記錄。

你的代理程式會在 Microsoft 管理的基礎結構上執行。要將其投入企業級正式環境 —
控制資料的儲存位置 (資料主權、私人網絡、自備 Azure
Cosmos DB / Storage / AI Search) 以及管理其工具 — 請繼續閱讀
**[課程 5：正式環境中的託管代理程式](../lesson-5-hosted-agents-production/README.md)**, 當中
會說明以下兩者之間的重要差異： <strong>託管代理程式</strong> 和 **Capability Hosts**.

部署代理程式後，你亦可以 [使用 routines 按時間表執行它](../lesson-10-routines/README.md)
(預覽版) 並 [在正式環境中監控它](../lesson-12-production-monitoring/README.md).
如要透過冒煙測試和評估來把關變更，然後推廣經測試的版本，請參閱
[課程 13：代理程式 CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->