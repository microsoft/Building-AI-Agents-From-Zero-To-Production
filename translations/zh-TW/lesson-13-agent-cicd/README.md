# 課程 13：使用 CI/CD 發佈代理程式/CD

在課程 4 和 5 中，你手動部署了 Developer Onboarding 代理程式，使用的是 `azd deploy`。這適用於首次發布，但第十次就行不通了：沒有人記得目前上線的是哪個版本、沒有人重新執行檢查，而錯誤的提示變更會在有人查看之前就送達使用者。

在本課程中，你會為同一個代理程式建立一條管線。每個提取要求都會經過評估。每次合併都會建置、測試、部署至預備環境、執行冒煙測試，並且只有在有人核准後才會推送至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在筆記型電腦上重播的冒煙測試檔、一項小型評估，以及回復操作手冊。

> **狀態:** 已於 2026 年 12 月 10 日確認。 `azd ai eval` 命令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 和 `microsoft/ai-agent-evals` GitHub Action 均為 **Beta 版**, Learn CI/CD 指南中部分內容/標示為 **(預覽)**. 命令和輸出可能會變更。Learn 頁面列於 [來源](#sources).

> **驗證內容:** 中的離線測試 `tests/test_agent_cicd.py` 和 `actionlint` 都會檢查兩個工作流程範本。工作流程執行的命令已使用 azd 1.40.2，手動對暫用的 Microsoft Foundry 專案重播。 `azure.ai.agents` 1.3.1. **沒有執行 GitHub 託管的工作流程，且 `azd pipeline config` 未執行.** 完整清單請見 [驗證內容](#what-is-validated).

## 學習目標

完成本課程後，你將能夠：

- 說明交付代理程式與交付一般應用程式有何不同。
- 設定 GitHub 到 Azure 的無密碼登入 (OIDC)，並確切了解 `azd pipeline config` 會建立什麼。
- 使用以下項目，要求提取要求必須通過評估通過率門檻： `azd ai eval`.
- 部署至預備環境、執行冒煙測試，並在核准後推送至正式環境，不將流量送往未經測試的版本。
- 將端點指向已知良好的版本，以執行回復。
- 讓管線成本低廉、對來自分支的提取要求安全，並強化供應鏈安全。

## 先備條件

| 你需要 | 原因 |
| --- | --- |
| 已部署至少一次的課程 4 託管代理程式 | 管線會部署 `lesson-4-agentdeployment/hosted-agent`. |
| [課程 3](../lesson-3-agent-evals/README.md) (評估) | 此門檻重用了由評審評分的評估器概念。 |
| 你有管理權限的 GitHub 存放庫，並設有環境 | 環境會保存核准設定和各階段的變數。在 GitHub Free 方案中，環境僅適用於公開存放庫。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本固定使用 1.40.2。 |
| 此 `azure.ai.agents` 擴充功能 (1.3.1) | 請使用以下命令安裝 `azd extension install azure.ai.agents --version 1.3.1`. |
| 此 `azure.ai.evaluations` 擴充功能 (**Beta 版**, 1.0.0-beta.2) | 請使用以下命令安裝 `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。此 `microsoft.foundry` 擴充功能套件未包含它，因此請明確安裝。 |
| Python 3.13 | 課程 4 代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用於設定變數並驗證動作的固定版本。 |
| `jq` 和 `yq` (選用) | 在你的電腦上重播工作流程步驟。範本會使用 GitHub 託管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，並在 Foundry 專案上指派角色的權限 | OIDC 需要管線的身分識別。如果你沒有權限，請洽詢管理員。 |

範本會從 `MODEL_DEPLOYMENT` 變數讀取模型部署名稱，而本課程使用 `gpt-5.1` 進行聊天，並使用另一個模型作為評估評審。模型會按照公布的時程停止服務，因此請在選擇要用於長期執行管線的部署之前，先查看 [模型停止服務時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式交付與應用程式交付的差異

代理程式管線與其他管線一樣，包含建置、測試、部署和發布階段。不同之處在於每個階段能保證的內容。

| 考量事項 | 一般應用程式管線 | 代理程式管線 |
| --- | --- | --- |
| 通過測試的意義 | 相同輸入，相同輸出。你會檢查是否完全相等。 | 相同提示每次都會得到不同措辭的回覆。 <strong>冒煙測試案例</strong> 使用寬鬆、不區分大小寫的子字串斷言，確認代理程式正常運作且未超出職責範圍。 <strong>評估</strong> 則會評分品質：評審模型會根據資料集為答案評分，門檻依據通過率，而不是「全部亮綠燈」。 |
| 沒有提交變更時會有什麼不同 | 幾乎沒有：相依性已鎖定。 | 模型部署 (版本會停止服務、配額會變動)、工具端點和向量儲存區內容都可能改變。同一個提交下週的表現也可能不同，因此也要定期執行檢查 ([課程 12](../lesson-12-production-monitoring/README.md)). |
| 部署與發布 | 部署就是發布。 | `azd deploy` 會建立新的不可變代理程式 <strong>版本</strong>. 除非固定指定版本，否則代理程式端點會提供最新版本。因此發布是路由變更，請先固定正式環境使用的版本。 |
| 回復 | 重新部署舊版建置。 | 將端點指向較舊的版本。版本會一直保留，直到你將其刪除，而且版本號碼不會重複使用。 |
| 身分識別 | 一個部署身分識別。 | 管線身分識別負責部署。每個代理程式自己的身分識別會在執行階段呼叫模型和工具。只授予各身分識別所需的角色。 |
| 環境 | 通常是一個應用程式搭配多個部署位置。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘數。 | 也包含模型權杖。本課程重播中的五列評估使用了約 1 萬至 1 萬 2 千個評審權杖，耗時約一分鐘。 |

## 本課程內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置和測試、部署至預備環境、執行冒煙測試，然後在核准後推送至正式環境。 |
| `workflows/evaluate-agent.yml` | 提取要求門檻：所有人都會執行離線檢查；同一存放庫中的提取要求則會執行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程冒煙測試工作流程使用的格式相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 根據允許清單建立證據成品，因此代理程式的回答不會離開該次執行。 |
| `rollback.md` | 回復操作手冊。 |

工作流程位於此資料夾，而非 `.github/workflows/`，因此不會在課程存放庫中執行。若要使用，請將它們複製到自己的存放庫 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

## 管線概覽

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 門檻 | 位置 | 下列情況會停止管線 |
| --- | --- | --- |
| 單元測試 | `build-test`, `offline-checks` | 任何代理程式測試失敗，或代理程式沒有測試。 |
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有誤。無須登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或超出其職責範圍。 |
| 評估通過率 | `live-eval` | 通過的資料列少於 80%。 |
| 環境核准 | `evaluation`, `production` | 必要的審查者尚未核准。 |
| 提供服務的版本檢查 | `promote-production` | 端點提供的不是剛才推送的版本。 |

## 步驟 1：在你的電腦上執行檢查

執行 `build-test` 工作所執行的內容，這樣管線失敗時就不會讓你措手不及。

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

接著執行離線專案檢查。此檢查不需要登入：使用佔位值代替 Foundry 專案。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

至少有一項檢查通過且沒有任何檢查失敗時，命令會以 0 結束；任何檢查失敗時以 1 結束；所有檢查都略過時則以 2 結束。 `azd env new` 會將新環境設為預設環境，因此完成後請刪除 `.azure/offline` 資料夾並執行 `azd env select <your-environment>` 即可切回你自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 與課程冒煙測試工作流程使用的檔案格式相同。每個案例都會向代理程式的 Responses 端點傳送提示，並檢查回覆：

| 斷言 | 意義 |
| --- | --- |
| `status` | HTTP 狀態必須相符。 |
| `contains_any` | 至少必須出現其中一個詞。 |
| `contains_all` | 每個詞都必須出現。 |
| `contains_none` | 不得出現任何指定詞。 |

比對時不區分大小寫，因此即使代理程式改用其他措辭回答，也能通過。 `save_response_id_as` 和 `use_previous_response_id` 會串連兩輪對話，這正是 `threading-turn-2` 用來檢查代理程式是否記得你說過的內容。

冒煙測試案例應少而精，並控制成本。它們用來證明代理程式正常運作且未超出職責範圍。評估則用來評斷品質。

管線會使用 `JFolberth/ai-smoketest` 動作執行這些案例。你也可以在筆記型電腦上執行相同的執行器指令碼，並固定使用相同的提交。先部署代理程式，並讀取它建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

此 `show` 輸出包含 ID，因此只讀取所需欄位： `name`, `version` 和 `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

將 `--agent-version 1` 替換為回報的版本 `show` 。省略旗標即可測試端點目前提供的版本。將 `FOUNDRY_PROJECT_ENDPOINT` 設為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後請刪除 `smoke-tests.py` 。這是下載的副本，並非本課程的一部分。

## 步驟 3：讓 GitHub 無密碼登入 Azure

OpenID Connect (OIDC) 可讓工作流程用短效 GitHub 權杖交換 Azure 權杖。你不必儲存密碼。Azure 會信任一項 <strong>同盟認證</strong> ，其中規定來自此存放庫且主體符合指定條件的權杖，可以使用此應用程式。 `azure/login` 動作會執行交換。 `azd config set auth.useAzCliAuth true` 接著讓 azd 重複使用該 Azure CLI 工作階段。

你有兩種方式可建立此身分識別：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需操作 | 一個互動式命令。 | 步驟較多。 |
| 角色 | 預設授予 Contributor 和 User Access Administrator。 `--principal-role` 可變更角色。 | 你需授予 Learn 列出的角色： **Foundry User** 和 **Contributor** 並指派在 Foundry 專案上的權限。 |
| 同盟認證 | 僅限分支和提取要求主體。 | 為你使用的每個主體建立一項，包括環境主體。 |
| 變數 | 寫入存放庫變數。 | 由你自行寫入。 |
| 適用情境 | 在沙箱訂用帳戶中學習。 | 共用和正式環境訂用帳戶。 |

### 此 `azd pipeline config` 所執行的操作

`azd pipeline config` 需要互動式操作。即使 azd 在 CI 中自行啟用無提示模式，它也無法搭配 `--no-prompt`執行。由於這會變更你的租用戶，本課程 <strong>並未</strong> 執行該命令。以下說明取自命令說明和 azd 1.40.2 原始碼。

```bash
azd pipeline config
```

此命令會：

1. 建立或重複使用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 指派角色給它。預設是在你的訂用帳戶上授予 Contributor 和 User Access Administrator，權限遠超過部署管線所需。
3. 新增同盟認證，使用簽發者 `https://token.actions.githubusercontent.com` 和目標對象 `api://AzureADTokenExchange`。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 設定存放庫 <strong>變數</strong>, 而非祕密： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 和 `AZURE_CLIENT_ID`。這些 ID 並非認證。祕密只會來自 `pipeline.secrets` 中的 `azure.yaml`.
5. 新增入門 `.github/workflows/azure-dev.yml` ，前提是你的存放庫尚無此檔案。該工作流程未固定版本，且在頂層包含 `id-token: write`，因此請改用本課程的範本。

不會 <strong>為</strong> GitHub 環境建立聯合憑證。如果你使用較舊版 azd，且 Bicep 或 Terraform 參數中包含引號、反斜線或換行，請升級至 azd 1.40.2 後再次執行，因為此版本變更了這些值的儲存方式 (請參閱 [版本資訊](#sources)).

請勿使用 `--auth-type client-credentials` 用於此管線。它會建立長效密碼，而這正是 OIDC 要避免的情況。

### 新增環境憑證

宣告 `environment:` 的工作會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境都需要各自的聯合憑證：

| 工作 | 環境 | 主體 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

請將此內容儲存為 `credential-production.json`，然後使用其他兩個環境各自的名稱和主體重複此步驟。本課程未執行此步驟：

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

接著，授予此身分 Learn 列出的程式碼部署角色， **Foundry 使用者** 和 <strong>參與者</strong>, 並指派至目標 Foundry 專案。請將指派範圍設為專案，而非訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。正式環境請使用獨立的 Foundry 專案，最好也使用獨立的身分。

## 步驟 4：建立環境和變數

在 <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護措施 |
| --- | --- | --- |
| `evaluation` | 提取要求的即時評估 | 必要的審核者。同一個儲存庫中的提取要求可以編輯工作流程檔案，因此這項核准能避免未經審核的程式碼連線至 Azure。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 升級至正式環境 | 必要的審核者 (最多六位), <strong>禁止自我審核</strong>, 部署分支： `main` 僅限。 |

工作中的 `environment:` 會決定它讀取哪個環境的變數和密碼，而環境密碼只有在核准通過後才會提供給工作。這就是範本會從各環境讀取 Foundry 值的原因。唯一的例外是 `AGENT_EVAL_ENABLED`： `live-eval` 工作的 `if:` 會在環境尚未確定前進行評估，因此此切換必須是 <strong>儲存庫</strong> 變數。

將這些變數新增至 <strong>每個</strong> 環境，並使用該環境各自的值。請使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租用戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案所在區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式搜尋的向量存放區。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

接著啟用即時評估。在設定此儲存庫變數之前，它會維持關閉：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 密碼還是變數？

| 值 | 儲存為 | 原因 |
| --- | --- | --- |
| 用戶端、租用戶和訂用帳戶識別碼 | 變數 (如果組織偏好，也可以使用環境密碼) | 這些識別身分。它們不是憑證：聯合憑證的主體會決定誰可以登入。範本會讀取 `secrets.X || vars.X`，因此兩者皆可。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密碼 | 不要存放。 | OIDC 不需要這些資訊。如果你新增其中任何一項，請將它存為環境密碼，且絕不要輸出。 |

## 步驟 5：複製並調整範本

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

推送前請變更以下項目：

| 位置 | 內容 |
| --- | --- |
| `env:` 每個檔案頂端的 | `AGENT_DIR`, `SERVICE` (中的服務名稱 `azure.yaml`), `SMOKE_CASES`以及固定的版本。 |
| `paths:` 篩選條件 | 篩選條件無法讀取 `env`，因此也請變更路徑文字。 |
| `PASS_RATE`, `MAX_ROWS` | 中的閘門門檻和資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的資料集。 |

範本中的每個動作都固定至完整的提交 SHA，並在結尾註解中標示版本。請自行確認每個固定版本。此命令會輸出標籤指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 在 `v7.0.1` 它會輸出 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送至 `main` 且變更代理程式、煙霧測試案例或工作流程時執行，也可以手動觸發。頂層的 `permissions` 皆為空。每個工作只要求所需的權限，只有兩個部署工作會取得 `id-token: write`.

### 建置與測試

`build-test` 不會存取 Azure。它會安裝代理程式的相依項目、執行單元測試 (若沒有測試也會失敗，因為沒有測試的管線無法把關任何事項)，並驗證 `smoke-cases.json` 使用 `jq`，接著以佔位值執行 `azd ai agent doctor --local-only` 。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中逐一執行 (`cancel-in-progress: false`，因此較新的執行會等待，不會中途截斷部署)。它會使用 OIDC 登入，接著：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會設定代理程式 `azure.yaml` 所需的所有值：租用戶、專案端點和識別碼、模型部署，以及向量存放區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 下的檔案，並且只輸出版本和狀態。狀態必須是 `active`。接著，煙霧測試案例會針對該確切版本執行。

部署前，工作流程會確認 `azure.yaml` 已列在代理程式的 `.agentignore`中。azd 會將套件 `azure.yaml` 與程式碼一同封裝，除非你將其排除；正式環境工作會在執行器的工作區中編輯 `azure.yaml` 。若未排除，路由變更就會改變套件並建立新版本。

### 升級至正式環境

`promote-production` 會等待審核者核准。審核者可能在推送數小時後才核准，因此工作一開始會先檢查：如果 `main` 比此執行所建置的版本更新，就會停止。請改為核准較新的執行。接著：

1. **找出目前正式環境提供的版本.** 全新的執行器沒有代理程式的 azd 狀態，因此工作會向 Foundry REST API 查詢端點目前提供的版本。404 表示這是首次發布。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`中套用選取器。因此，工作會將目前版本的 100% 規則寫入 `azure.yaml`，然後執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。這不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供固定的版本。
4. <strong>對候選版本執行煙霧測試</strong> 透過固定版本的工作階段進行。計算資源執行期間，固定版本的工作階段會持續使用候選版本。閒置逾時後 (預設為 15 分鐘) 它會恢復使用端點的版本。
5. **升級.** 為候選版本設定 100% 規則，並再次執行 `endpoint update` 。
6. **驗證.** 不含工作階段的新要求必須由升級後的版本處理。回應會在 `agent_reference.version`.
7. **中回報版本。**, 再次以用戶端所見的方式執行煙霧測試
8. **失敗時復原.** 如果升級後的任何步驟失敗，工作會重新固定至先前的版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三個重要細節，而本課程的重播都觀察到了：

- 選取器是固定文字。azd 不會展開 `${VAR}` 中的內容 `agentEndpoint`，因此工作會在執行器的工作區中編輯檔案。此編輯絕不會提交。
- 選取器只接受一條 100% 規則。若使用兩條規則分流，會收到 HTTP 400，因此範本會將所有流量導向單一版本。
- 首次發布無法設閘門。沒有可固定的版本，而預設選取器會提供最新版本。核准和預備環境煙霧測試仍能提供保護。

## 步驟 6：以評估結果把關提取要求

`evaluate-agent.yml` 包含兩個工作。

**`offline-checks`** 會對每個提取要求執行，包括來自分支的要求。它會執行代理程式的測試、驗證煙霧測試案例、檢查評估定義是否只有一個代理程式目標且至少有一個評估器，並在資料集為空、含有缺少 `query`的資料列，或資料列數超過 `MAX_ROWS` 時失敗。它不會耗用任何權杖。

**`live-eval`** 只有在以下條件全部成立時才會執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`，提取要求來自同一個儲存庫、不是草稿，且作者不是 Dependabot。來自分支及 Dependabot 的提取要求不會取得密碼或 OIDC 權杖，因此不會執行此工作。此工作會：

1. 將提取要求中的程式碼部署為名為 <strong>的暫存代理程式</strong> ，方法是在執行器上的 `<agent>-pr<number>-<run id>`副本中，為服務指定新名稱 `azure.yaml`。每個提取要求都會測試自己的程式碼，絕不會碰觸真正的代理程式。
2. 對暫存代理程式執行煙霧測試。五個低成本的要求會先確認部署正常，再由評估耗用評審權杖。
3. 使用每次執行皆唯一的名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建置 <strong>證據</strong> 構件，使用 `evals/evidence.jq`，將摘要表寫入工作，並在閘門未通過時讓檢查失敗。
5. 無論成功、失敗或取消，都會刪除評估和暫存代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會將通過的資料列數除以資料列總數。失敗、錯誤和略過的資料列都會拉低執行結果，因此一筆資料列出錯，影響就和一個錯誤答案一樣大。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，會以 1 到 5 分評分每個答案。當資料列分數達到評估器的門檻時，即視為通過；除非你設定 `initializationParameters.threshold`，否則門檻為 3。重播確認每個評估器各自的門檻會生效。評審模型來自 `MODEL_DEPLOYMENT`，因此執行時不需要其他部署。

重播中有兩個細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應會傳送 `sample.output_items`，而代理程式呼叫託管 MCP 工具的資料列會因此發生錯誤。錯誤的資料列會拉低通過率。
- **首次執行請使用評估名稱，而非識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新執行器的 `create` 一律會建立新的評估群組，因此每次執行都使用自己的名稱，並在結束後刪除群組。

### 結束代碼

Learn 表示，品質未達標和作業失敗時，命令都會以 1 結束。重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2，在品質未達標時以 **2** 結束，在作業錯誤時以 **1** 結束。工作會將任何非零結束代碼視為失敗，因此不依賴兩者的差異。你自己的指令碼也應如此處理。

### 證據內容

原始匯出檔包含代理程式的完整回答、報告連結和使用者名稱，因此工作流程不會上傳它。 `evals/evidence.jq` 只會複製允許清單中的項目：閘門設定、執行狀態和計數、權杖用量，以及每個資料列的查詢、代理程式版本、評估器、分數、門檻、標籤和截斷至 300 個字元的評審理由。理由可能會引用回答中的幾個字，因此請將此成品視為敏感資料。它會保留 14 天。原始檔案會在清理步驟中刪除。

### 自行執行閘門

在信任 CI 之前，請先對已部署的代理程式執行閘門。 `evals/azure.eval.yaml` 目標 `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

從 `<run-id>` 輸出中取得。將閘門的結束代碼傳遞給 `run start` 。 `--arg gate_exit`. `export.json` 包含完整回答和報告連結，因此已加入 git 忽略清單。完成後請將它刪除。在 PowerShell 中，請將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta 版)

Learn 也介紹了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會接收代理程式 ID 作為 `name:version`。它是 **Beta 版**, 標籤會持續變動，而且本課程沒有執行它。如果你要採用它，請像這裡的其他動作一樣，固定到經過審查的提交。

### 關於 Evals API 的說明

OpenAI Python SDK 會顯示通知，指出 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日關閉。本課程的評估執行在 2026 年 12 月 10 日仍然成功，而當天查看的 Learn 頁面 `azd ai eval` 和 GitHub Action 都未提及此棄用事項。本課程使用 `azd ai eval`，這是 Learn 為管線記載的路徑。在以此為基礎建置之前，請重新閱讀 [來源](#sources) 中的 Learn 頁面，並留意相關變更。

## 分支保護

在 `main` 中保護 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 合併前要求提出提取要求，並要求 Code Owners 核准。新增 `CODEOWNERS` 項目至 `.github/workflows/` ，讓工作流程變更必須由管線負責人審查。
- 要求狀態檢查 <strong>離線檢查</strong> 以及 <strong>評估提取要求中的代理程式</strong>.
- 要求分支在合併前保持最新狀態。
- 封鎖強制推送和刪除。

若必要工作 <strong>遭到略過</strong> 時會回報 `Success` ，而且不會阻擋合併。因此，來自分支的提取要求、草稿提取要求，以及未設定 `AGENT_EVAL_ENABLED` 的情況，都會略過即時閘門。對於來自分支的貢獻，請先審查變更，再將分支推送到你的存放庫，讓提取要求來自同一個存放庫並執行閘門。若缺少 `AGENT_EVAL_ENABLED` ，請視為閘門已關閉，而不是已通過。

## 成本控管

| 手段 | 範本中的用法 |
| --- | --- |
| 路徑篩選器 | 只有在代理程式、評估、冒煙測試案例或工作流程檔案變更時，兩個工作流程才會執行。 |
| 並行 | 評估會取消同一提取要求較早的執行。部署工作則會排隊，因此部署絕不會執行到一半就中斷。 |
| 略過規則 | 草稿提取要求、來自分支的提取要求和 Dependabot 提取要求都不會啟動即時工作。 |
| 開關 | 即時工作會保持關閉，直到 `AGENT_EVAL_ENABLED` 設為 `true`. |
| 資料列上限 | `MAX_ROWS` (25) 會在花費任何權杖之前，讓離線工作失敗。 |
| 小型資料集 | 五列的評估約使用 1 萬至 1 萬 2 千個評審權杖，耗時 50 至 75 秒。 |

評審呼叫會計入部署的每分鐘權杖配額，因此兩個提取要求同時進行評估時，小型部署可能會回傳 HTTP 429。如果發生這種情況，請為 CI 使用獨立部署。如果執行器在清理步驟之前停止，暫時代理程式和評估就會留在原處。請不時清除遺留項目：代理程式名稱為 `<agent>-pr<number>-<run id>`，評估名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它所讀取的資料集：重播本課程的命令後，名稱符合 `eval-data-<timestamp>` 的資料集 `evals/dataset.jsonl` 仍留在專案中，因此也請清除這些資料集 (請參閱 [清理](#clean-up))。不要定期重新執行提取要求閘門。生產環境的持續評估是 [課程 12](../lesson-12-production-monitoring/README.md).

## 回復

`rollback.md` 是操作手冊。簡而言之：回復是路由變更，而非重新部署。使用 `azd ai agent endpoint update`將端點固定到最後一個正常版本，然後確認實際回應的版本。不要急著刪除有問題的版本。Learn 明確指出，刪除並不等於回復。

## 強化管線

| 實務做法 | 原因 |
| --- | --- |
| 將每個動作固定到完整的提交 SHA，並在尾端註解標示版本 | 標籤會變動。遭入侵的標籤會以你的權限在管線中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方的程式碼片段。它會一併更新 SHA 和註解。 |
| 啟用要求動作使用完整長度提交 SHA 的存放庫政策 | 如此一來，平台會拒絕未固定版本的動作，而不是依賴審查。 |
| `permissions: {}` 在頂端設定，然後逐一設定各工作 | 工作不會取得它未要求的任何權限。 `id-token: write` 只會出現在登入 Azure 的工作中。 |
| `persist-credentials: false` 在簽出時 | 工作的權杖不會留在簽出的存放庫中。 |
| 絕不要對提取要求中的程式碼使用 `pull_request_target` 搭配提取要求中的程式碼 | 它會在具有密碼的環境中執行。這些範本使用 `pull_request`. |
| 絕不要將 `${{ github.event.* }}` 文字放進 `run:` | 未受信任的標題和分支名稱會變成 Shell 程式碼。請透過 `env:`. |
| 不要列印 `azd env get-values` 或原始的 `azd ai agent show` 輸出 | 它們包含 ID 和端點。只列印你需要的兩個欄位。 |
| 將 ID 保留在步驟的 `env:` 區塊之外，以免無法隱藏 | GitHub 會在記錄頂端列印步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID。 `.github/workflows/` 透過 Code Owners 審查 | 對 `evaluation` 的變更 |

來自同一存放庫的提取要求可以編輯取得 Azure 存取權的工作流程。 `.github/workflows/`環境核准是第二道控管措施。Dependabot 只會讀取位於 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 下的工作流程，因此請先複製範本。將此內容儲存為

| 疑難排解 | 症狀 | 原因 |
| --- | --- | --- |
| `azure/login` 修正方法 `AADSTS70021`失敗並顯示 | ，但沒有相符的同盟身分記錄 `environment:` 工作的 OIDC 主體沒有同盟認證。使用 `azd pipeline config` 的工作會採用環境主體，而 | 不會建立這些主體。 `repo:<owner>/<repo>:environment:<name>` ([新增](#add-the-environment-credentials)). |
| `azure/login` 的認證 | 步驟 3 `id-token: write`. | 無法取得 ID 權杖 |
| `azd deploy` 該工作缺少 `azd ai agent delete` 只在該工作中新增此權限。 (或) | 發生授權錯誤 | 通常是 HTTP 403 |
| `azd ai agent show` 該身分在專案中缺少 Foundry User 或 Contributor 角色。 | `show` 在專案範圍指派這兩個角色。 `azd deploy` 在全新的 azd 環境中失敗 | 會讀取 `show` 寫入 azd 環境的值，而全新的執行器尚未有任何值。 `azd deploy` 在同一個工作中，於 `azd ai agent endpoint show` 之後執行 |
| `azd ai agent doctor` (。 `--local-only`) 可在全新環境中正常運作。 <strong>未部署至該專案的代管代理程式仍為啟用狀態</strong> | 執行 | 。管線只會在部署之前使用 `azd deploy`。 `--local-only` 「如果有較新的提交已推送，就停止」 |
| 你核准或重新執行了較舊的執行。 | 請核准最新的執行。回復是重新固定版本，而不是重新執行 | 請參閱 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 失敗 | 可能是真正的回歸問題，也可能只是措辭有所變動。 ([步驟 2](#step-2-replay-the-smoke-cases))中讀取工作記錄裡的回覆，並在筆記型電腦上執行相同案例 |
| ，然後修正指示或放寬比對字詞。 `errored` 評估有 | 列資料 | 預設的回應對應會在工具呼叫資料列上出錯。 `response` 將 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 對應到 | 。 `--path`. | 閘門步驟以 2 結束 |
| 第一次執行需要評估名稱和 | 品質未達標 (傳入名稱，如同工作流程所做的一樣。 [請參閱](#exit-codes)). | 結束代碼 |
| `azd ai eval` 查看工作摘要表格，然後修正代理程式或門檻。 | `delete` 警告無法讀取擴充功能狀態 | 在 azd 專案之外執行。此警告無害。 |
| 可以忽略。請確認評估已刪除。 | 評估遇到 HTTP 429 | 評審部署的配額已用盡。 |
| 請稍候再重新執行、提高配額，或為 CI 使用獨立部署。/「沒有測試_*.測試 | py」錯誤 | 代理程式沒有單元測試。 |
| 新增測試。沒有測試的管線什麼都無法把關。 `<agent>-pr<number>-<run id>` | 名稱為 | 的遺留代理程式 |

## 清理步驟沒有執行。

請在 Foundry 入口網站中刪除它們。

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

清理 `dev-onboarding` 如果你為了練習而建置了實際管線，請移除你建立的項目： `azure.yaml` 第一個命令會刪除 `azure.yaml`服務在 `--version <number>` 中所述的代理程式及其所有版本。請在代理程式資料夾中執行：azd 會在 `azd ai eval delete` 中查詢服務名稱，因此代理程式名稱若與服務名稱不同，就會遭到拒絕。加入 `eval-data-<timestamp>` 即可刪除單一版本。 `evals/dataset.jsonl` 會移除評估及其執行記錄，但不會移除它所讀取的資料集。名稱為 `azure.ai.dataset` 且其資料列符合你的 [的資料集仍留在專案中，因此請一併列出並刪除。資料集命令來自獨立的 Beta](../lesson-9-agent-optimizer/README.md#clean-up) 擴充功能，而 **課程 9** > **會說明如何安裝它、如何使用命令，以及為何在依前綴刪除資料集之前應先檢查資料列。接著請在** 設定 `AGENT_EVAL_ENABLED` 環境

## 中刪除環境，並移除

變數及複製的工作流程。刪除應用程式註冊項目也會移除其同盟認證。 `azure.ai.agents` 驗證內容 `azure.ai.evaluations` 於 2026 年 12 月 10 日使用 azd 1.40.2、 (**1.3.1 和**).

**1.0.0-beta.2** Beta 版

- 即時執行 `azure.yaml` 以開發人員身分，對臨時 Microsoft Foundry 專案執行工作流程所執行的命令，並手動檢查結果： `azd ai agent init --template`將課程 4 的 `azd deploy --no-prompt`.
- 採用到暫存資料夾，並使用 (，接著)五個冒煙測試案例 [5 個全部通過](#step-2-replay-the-smoke-cases) ：透過 [`rollback.md`](rollback.md)中的執行器指令碼執行，也以
- 中的一般請求執行；在 bash 和 PowerShell 中皆如此。 `agent_reference.version`固定端點至某個版本、部署新版本、升級版本、透過 `azd ai agent delete --version`.
- 檢查服務版本、回復，以及 `.agentignore` 。 `.agentignore`, `azd package` 評估閘門： `azure.yaml` 變更：使用課程 4 自己的 `azure.yaml` 會將 `azd deploy --no-prompt` 放進程式碼套件。排除
- 後，變更版本選取器並再次執行 `create`, `run start`, `run show --wait --fail-on`, `run output export`並未建立新版本。 `delete`、以及
- ，包括證據篩選器、每個評估器的門檻和結束代碼。
- `azd ai agent doctor --local-only` (每個提取要求建立暫時代理程式並於完成後清理的流程。).

**離線檢查:** `tests/test_agent_cicd.py` 會剖析兩個工作流程，並檢查釘選版本、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選器，以及本 README 中的命令和旗標。 `actionlint` ShellCheck 1.7.12 對兩個範本都沒有回報問題。

**未執行:**

- 尚未測試 GitHub 託管工作流程的執行情形，因此環境核准、從執行器透過 OIDC 登入、作業等待核准時的並行行為，以及成品上傳皆未經測試。
- `azd pipeline config` 以及 `az ad app federated-credential create`。其說明來自說明文字和 azd 原始碼。
- 該 `microsoft/ai-agent-evals` 動作。
- Azure 角色的最低集合。重播時使用的是開發人員身分。
- 刪除代理程式是否也會移除其 Entra 代理程式身分。
- 分開的預備和正式環境專案。重播時兩個階段使用同一個專案。

## 來源

- [設定 CI/使用 Azure Developer CLI 為託管代理程式設定 CI/CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽)
- [設定 CI/為託管代理程式設定 CI/CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽)
- [Microsoft Foundry 評估延伸模組概觀](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將託管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [透過 OpenID Connect 從 GitHub Actions 向 Azure 進行驗證](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 對 CI/CD 管線的支援/CI/CD 管線](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [關於使用 OpenID Connect 強化安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 讓 actions 保持最新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制作業執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 以及 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 發佈後監控代理程式： [課程 12：正式環境監控](../lesson-12-production-monitoring/README.md).
- 在下次發佈前，根據追蹤資料改善代理程式： [課程 9：Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 對代理程式執行排程工作： [課程 10：例行工作](../lesson-10-routines/README.md).
- 為代理程式提供記憶和技能： [課程 14：記憶和技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->