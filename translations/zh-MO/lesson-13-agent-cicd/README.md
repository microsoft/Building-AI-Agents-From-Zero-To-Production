# 課堂 13：透過 CI 發佈代理程式/CD

在課堂 4 和 5 中，你手動部署了 Developer Onboarding 代理程式，使用 `azd deploy`。這適用於首次發佈，但第十次就不行了：沒有人記得目前使用的是哪個版本，沒有人重新執行檢查，而不良的提示變更在任何人閱讀之前就已送達使用者。

在本課堂中，你會為同一個代理程式建立一條管線。每個拉取要求都會經過評估。每次合併都會建置、測試、部署至預備環境、進行冒煙測試，並且只會在有人核准後才發佈至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在手提電腦上重播的冒煙測試檔案、一項小型評估，以及回復操作手冊。

> **狀態:** 已於 2026 年 12 月 10 日核實。 `azd ai eval` 命令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 以及 `microsoft/ai-agent-evals` GitHub Action 均處於 **Beta**, ，而 Learn CI/CD 指引中有關代管代理程式的部分標示為 **(預覽)**. 命令和輸出可能會變更。Learn 頁面列於 [來源](#sources).

> **已驗證內容:** 中的離線測試 `tests/test_agent_cicd.py` 和 `actionlint` 會檢查兩個工作流程範本。工作流程執行的命令已使用 azd 1.40.2，在臨時 Microsoft Foundry 專案上手動重播。 `azure.ai.agents` 1.3.1. **沒有執行任何 GitHub 代管工作流程，亦沒有執行 `azd pipeline config` 。.** 完整清單載於 [已驗證內容](#what-is-validated).

## 學習目標

完成本課堂後，你將能夠：

- 說明交付代理程式與交付一般應用程式有何不同。
- 設定 GitHub 至 Azure 的無密碼登入 (OIDC)，並清楚了解它會 `azd pipeline config` 建立甚麼。
- 使用 `azd ai eval`.
- 根據評估通過率設定拉取要求閘門。
- 部署至預備環境、進行冒煙測試，並在核准後發佈至正式環境，避免將流量導向未經測試的版本。
- 透過將端點指向已知良好的版本來回復。

## 令管線成本低廉、可安全處理來自分支的拉取要求，並能抵禦供應鏈攻擊。

| 先決條件 | 你需要 |
| --- | --- |
| 原因 | 至少部署過一次的課堂 4 代管代理程式 `lesson-4-agentdeployment/hosted-agent`. |
| [課堂 3](../lesson-3-agent-evals/README.md) (評估) | 管線會重用以評審模型評分的評估器概念。 |
| 你有管理權限的 GitHub 存放庫，並已設定環境 | 環境會保存核准設定及各階段的變數。在 GitHub Free 方案中，環境只適用於公開存放庫。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本會固定使用 1.40.2。 |
| 該 `azure.ai.agents` 擴充功能 (1.3.1) | 使用以下命令安裝： `azd extension install azure.ai.agents --version 1.3.1`. |
| 該 `azure.ai.evaluations` 擴充功能 (**Beta**, 1.0.0-beta.2) | 使用以下命令安裝： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。 `microsoft.foundry` 擴充功能套件不包含它，因此請明確安裝。 |
| Python 3.13 | 課堂 4 代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用於設定變數及驗證 Action 固定版本。 |
| `jq` 以及 `yq` (可選) | 在你的電腦上重播工作流程步驟。範本會使用 GitHub 代管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，並在 Foundry 專案上指派角色的權限 | OIDC 需要管線的身分識別。如果你無法建立，請向管理員求助。 |

範本會從 `MODEL_DEPLOYMENT` 變數讀取模型部署名稱，而課程使用 `gpt-5.1` 作為聊天模型和評估評審模型。模型會按已公佈的時間表停止服務，因此請在選擇要在管線中使用數月的部署前，查看 [模型停止服務時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式交付與應用程式交付有何不同

代理程式管線與其他管線一樣，都有建置、測試、部署和發佈階段。不同之處在於每個階段能夠保證甚麼。

| 考量事項 | 一般應用程式管線 | 代理程式管線 |
| --- | --- | --- |
| 通過測試代表甚麼 | 輸入相同，輸出相同。你會驗證兩者相等。 | 相同提示每次都會產生不同措辭。 <strong>冒煙測試案例</strong> 會使用寬鬆、不區分大小寫的子字串斷言，以確認代理程式正常運作且沒有超出範圍。 <strong>評估</strong> 會評分品質：評審模型會根據資料集為答案評分，而閘門依據的是通過率，不是「全部綠燈」。 |
| 未提交變更時會有甚麼不同 | 幾乎沒有：相依項目已鎖定。 | 模型部署 (版本會停止服務、配額會變動)、工具端點和向量儲存內容也會變更。同一次提交下星期的行為可能不同，因此也要按排程執行檢查 ([課堂 12](../lesson-12-production-monitoring/README.md)). |
| 部署與發佈 | 部署就是發佈。 | `azd deploy` 會建立新的不可變更代理程式 <strong>版本</strong>. 除非你固定指定版本，否則代理程式端點會提供最新版本。發佈是路由變更，因此要先固定正式環境所用的版本。 |
| 回復 | 重新部署舊建置。 | 將端點指向較舊的版本。版本會一直保留，直至你將其刪除，而且版本號碼永不重用。 |
| 身分識別 | 一個部署身分識別。 | 管線身分識別負責部署。每個代理程式本身的身分識別會在執行時呼叫模型和工具。只授予每個身分識別所需的角色。 |
| 環境 | 通常是一個具有多個位置的應用程式。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘。 | 也包括模型權杖。本課堂重播中的五列評估使用約 10,000 至 12,000 個評審權杖，耗時約一分鐘。 |

## 本課堂內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置及測試、部署至預備環境、進行冒煙測試，然後在核准後發佈至正式環境。 |
| `workflows/evaluate-agent.yml` | 拉取要求閘門：所有人都會執行離線檢查，同一存放庫的拉取要求則會進行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程冒煙測試工作流程所用的相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 根據允許清單建置證據成品，確保代理程式答案不會離開該次執行。 |
| `rollback.md` | 回復操作手冊。 |

工作流程位於此資料夾，而非 `.github/workflows/`，因此絕不會在課程存放庫中執行。將它們複製到自己的存放庫即可使用 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

## 管線概覽

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 閘門 | 位置 | 停止管線的條件 |
| --- | --- | --- |
| 單元測試 | `build-test`, `offline-checks` | 任何代理程式測試失敗，或代理程式沒有測試。 |
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有問題。毋須登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或超出其角色範圍。 |
| 評估通過率 | `live-eval` | 少於 80% 的資料列通過。 |
| 環境核准 | `evaluation`, `production` | 必要審核者尚未核准。 |
| 提供的版本檢查 | `promote-production` | 端點沒有提供剛剛發佈的版本。 |

## 步驟 1：在你的電腦上執行檢查

執行 `build-test` 工作所執行的內容，這樣管線失敗時就不會令你措手不及。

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

接著執行離線專案檢查。它毋須登入：範例值會代替 Foundry 專案的值。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

至少有一項檢查通過且沒有任何檢查失敗時，命令會以 0 結束；任何檢查失敗時以 1 結束；所有檢查都略過時則以 2 結束。 `azd env new` 會將新環境設為預設環境，因此完成後，請刪除 `.azure/offline` 資料夾並執行 `azd env select <your-environment>` ，即可切換回自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 的格式與課程冒煙測試工作流程所用的檔案相同。每個案例都會向代理程式的 Responses 端點提交提示，並檢查回覆：

| 斷言 | 含義 |
| --- | --- |
| `status` | HTTP 狀態必須符合指定值。 |
| `contains_any` | 至少要出現其中一個詞語。 |
| `contains_all` | 所有詞語都必須出現。 |
| `contains_none` | 任何詞語都不得出現。 |

比對時不區分大小寫，因此可以容許代理程式改用其他措辭回答。 `save_response_id_as` 以及 `use_previous_response_id` 會串連兩輪對話，這正是 `threading-turn-2` 用來確認代理程式記得你說過甚麼的方式。

冒煙測試案例應精簡且成本低廉。它們用來證明代理程式正常運作且沒有超出範圍。評估則用來評判品質。

管線會使用 `JFolberth/ai-smoketest` Action 執行這些案例。你可以在手提電腦上執行相同的執行程式指令碼，並固定使用相同的提交。首先部署代理程式，並讀取它建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

該 `show` 輸出包含識別碼，因此只需讀取所需欄位： `name`, `version` 以及 `status`.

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

將 `--agent-version 1` 取代為所回報的版本 `show` 。省略此旗標即可測試端點目前提供的版本。將 `FOUNDRY_PROJECT_ENDPOINT` 設定為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後刪除 `smoke-tests.py` 。它是下載的副本，不屬於本課堂內容。

## 步驟 3：讓 GitHub 在沒有密碼的情況下登入 Azure

OpenID Connect (OIDC) 可讓工作流程以短期 GitHub 權杖換取 Azure 權杖。你毋須儲存密碼。Azure 會信任一項 <strong>聯合身分認證</strong> ，其中指定來自此存放庫且主體符合條件的權杖可代表此應用程式執行操作。 `azure/login` Action 會執行權杖交換。 `azd config set auth.useAzCliAuth true` 接著讓 azd 重用該 Azure CLI 工作階段。

建立身分識別有兩種方式：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需工作 | 一個互動式命令。 | 需要更多步驟。 |
| 角色 | 預設會授予 Contributor 和 User Access Administrator 角色。 `--principal-role` 可變更角色。 | 你需授予 Learn 列出的角色： **Foundry User** 及 **Contributor** （範圍為 Foundry 專案）。 |
| 聯合身分認證 | 只包含分支和拉取要求主體。 | 你使用的每個主體都需要各自設定一項，包括環境。 |
| 變數 | 會寫入存放庫變數。 | 由你自行寫入。 |
| 適用情況 | 在沙盒訂用帳戶中學習。 | 共用及正式環境訂用帳戶。 |

### 執行 `azd pipeline config` 的操作

`azd pipeline config` 需要互動操作。即使 azd 在 CI 中自行啟用無提示模式，它也不能搭配 `--no-prompt`執行。由於它會變更你的租用戶，本課堂沒有 <strong>執行</strong> 此命令。以下說明根據命令說明內容及 azd 1.40.2 原始碼編寫。

```bash
azd pipeline config
```

此命令會：

1. 建立或重用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 為其指派角色。預設會在你的訂用帳戶上授予 Contributor 和 User Access Administrator，權限遠超部署管線所需。
3. 新增聯合身分認證，發行者為 `https://token.actions.githubusercontent.com` ，對象為 `api://AzureADTokenExchange`。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 。 <strong>設定存放庫</strong>, 變數（而非密碼）： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 以及 `AZURE_CLIENT_ID`。這些識別碼不是認證資料。密碼只會來自 `pipeline.secrets` 中的 `azure.yaml`.
5. 。 `.github/workflows/azure-dev.yml` 如果你的存放庫尚無入門 `id-token: write`，便會新增一個。它沒有固定版本，且設有頂層

它 <strong>不會</strong> 為 GitHub 環境建立聯合認證。若你使用較舊版本的 azd，而 Bicep 或 Terraform 參數包含引號、反斜線或換行，請升級至 azd 1.40.2 後再次執行，因為該版本改變了這些值的儲存方式 (請參閱 [版本資訊](#sources)).

請勿使用 `--auth-type client-credentials` 來執行此管線。它會建立長期有效的密碼，而這正是 OIDC 要避免的情況。

### 新增環境認證

宣告了 `environment:` 的工作會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境各自都需要一項聯合認證：

| 工作 | 環境 | 主體 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

將此內容儲存為 `credential-production.json`，然後以另外兩個環境各自的名稱和主體重複此步驟。本教學沒有執行這個步驟：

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

然後，為該身分授予 Learn 列出的程式碼部署角色， **Foundry 使用者** 及 <strong>參與者</strong>, 並將指派範圍限定為目標 Foundry 專案，而非訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。請使用獨立的 Foundry 專案，並盡可能為正式環境使用獨立身分。

## 步驟 4：建立環境和變數

在 <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護 |
| --- | --- | --- |
| `evaluation` | Pull request 的即時評估 | 必要審核者。同一個儲存庫中的 pull request 可以編輯工作流程檔案，因此這項核准是防止未經審核的程式碼接觸 Azure 的管控措施。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 推進至正式環境 | 必要審核者 (最多六位), <strong>防止自行審核</strong>, 部署分支： `main` 僅限。 |

工作的 `environment:` 會決定它讀取哪個環境的變數和密碼，而環境密碼只有在核准通過後才會提供給工作。這就是範本從各環境讀取 Foundry 值的原因。唯一例外是 `AGENT_EVAL_ENABLED`： `live-eval` 工作的 `if:` 會在環境尚未確定前進行評估，因此該開關必須是 <strong>儲存庫</strong> 變數。

將這些變數加入 <strong>每個</strong> 環境，並使用該環境自己的值。請使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租用戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案所在區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式搜尋的向量儲存區。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

然後啟用即時評估。在設定此儲存庫變數之前，它會保持關閉：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 使用密碼還是變數？

| 值 | 儲存為 | 原因 |
| --- | --- | --- |
| 用戶端、租用戶和訂用帳戶識別碼 | 變數 (如果你的組織較傾向使用環境密碼，也可使用環境密碼) | 它們用來識別身分，並非認證資料：聯合認證的主體會決定誰可以登入。範本會讀取 `secrets.X || vars.X`，因此兩種方式皆可。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密碼 | 不要儲存。 | OIDC 會移除這些資料。若你新增了任何一項，請將其儲存為環境密碼，並且絕不可輸出。 |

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

推送前請先變更以下項目：

| 位置 | 內容 |
| --- | --- |
| `env:` 在每個檔案的頂部 | `AGENT_DIR`, `SERVICE` (在 `azure.yaml`), `SMOKE_CASES`中的服務名稱，以及固定的版本。 |
| `paths:` 篩選器 | 篩選器無法讀取 `env`，因此也要變更字面路徑。 |
| `PASS_RATE`, `MAX_ROWS` | 中的閘門閾值和資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的資料集。 |

範本中的每個動作都固定至完整的 commit SHA，並在結尾註解中標示版本。請自行檢查每個固定版本。此命令會輸出標籤所指向的 commit：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 在 `v7.0.1` 它會輸出 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送至 `main` 並變更代理程式、冒煙測試案例或工作流程時執行，也可按需執行。其頂層的 `permissions` 皆為空白。每個工作只要求所需的權限，而只有兩個部署工作會取得 `id-token: write`.

### 建置與測試

`build-test` 沒有 Azure 存取權。它會安裝代理程式的相依項目、執行單元測試 (若沒有任何測試也會失敗，因為沒有測試的管線無法把關任何內容)，驗證 `smoke-cases.json` 使用 `jq`，然後以佔位值執行 `azd ai agent doctor --local-only` 。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中逐一執行 (`cancel-in-progress: false`，因此較新的執行會等待，不會在部署進行期間中斷部署)。它會使用 OIDC 登入，然後：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會設定代理程式所需的所有 `azure.yaml` 值：租用戶、專案端點和識別碼、模型部署，以及向量儲存區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 下的檔案，並且只輸出版本和狀態。狀態必須是 `active`。接著會針對該確切版本執行冒煙測試案例。

部署前，工作流程會確保 `azure.yaml` 已列於代理程式的 `.agentignore`中。azd 會將 `azure.yaml` 與程式碼一同封裝，除非你將其排除；而正式環境工作會在執行器的工作區中編輯 `azure.yaml` 。若沒有排除該項目，路由變更就會改變封裝內容並建立新版本。

### 推進至正式環境

`promote-production` 會等待審核者。審核者可能在推送數小時後才核准，因此工作會先進行檢查：如果 `main` 比此執行所建置的版本更新，就會停止。請改為核准較新的執行。然後：

1. **找出目前正式環境提供服務的版本.** 全新的執行器沒有代理程式的 azd 狀態，因此工作會查詢 Foundry REST API，以確認端點提供服務的版本。404 表示這是首次發佈。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`中套用選取器。因此工作會在 `azure.yaml`中為目前版本寫入 100% 規則，然後執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供固定版本的服務。
4. <strong>對候選版本進行冒煙測試</strong> 並透過固定版本的工作階段進行測試。固定版本的工作階段會在運算執行期間持續使用候選版本。閒置逾時後 (預設為 15 分鐘) 它會恢復使用端點的版本。
5. **推進.** 為候選版本寫入 100% 規則，並再次執行 `endpoint update` 。
6. **驗證.** 不使用工作階段的新要求必須由已推進的版本回應。回應會在 `agent_reference.version`.
7. <strong>中顯示該版本</strong>, ，不指定版本。
8. **失敗時復原.** 如果推進後的任何步驟失敗，工作會再次將版本固定至先前的版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三項細節很重要，而且本教學的重播都觀察到了：

- 選取器是字面內容。azd 不會展開 `${VAR}` 中的 `agentEndpoint`，因此工作會在執行器的工作區中編輯檔案。這項編輯絕不會提交。
- 選取器只接受一條 100% 規則。兩條規則的分流設定會收到 HTTP 400 錯誤，因此範本會將所有流量導向單一版本。
- 首次發佈無法設置閘門。沒有版本可供固定，而預設選取器會提供最新版本。核准程序和預備環境冒煙測試仍能提供保護。

## 步驟 6：以評估結果把關 pull request

`evaluate-agent.yml` 包含兩個工作。

**`offline-checks`** 會對每個 pull request 執行，包括來自 fork 的 pull request。它會執行代理程式的測試、驗證冒煙測試案例、檢查評估定義是否包含一個代理程式目標和至少一個評估器，並在資料集為空、某一列沒有 `query`，或列數超過 `MAX_ROWS` 時失敗。它不會消耗任何 token。

**`live-eval`** 只有在以下條件全部符合時才會執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`、pull request 來自同一個儲存庫、不是草稿，而且作者不是 Dependabot。來自 fork 和 Dependabot 的 pull request 不會取得密碼或 OIDC 權杖，因此永遠不會進入此工作。該工作會：

1. 將 pull request 的程式碼部署為名為 <strong>的臨時代理程式</strong> ，方法是在執行器的 `<agent>-pr<number>-<run id>`副本中為服務指定新名稱 `azure.yaml`。每個 pull request 都會測試自己的程式碼，絕不會碰觸真正的代理程式。
2. 對臨時代理程式進行冒煙測試。五個低成本要求會在評估消耗評審 token 前，確認部署正常運作。
3. 以執行作業專屬的名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建立包含 <strong>證據</strong> 的成品，並使用 `evals/evidence.jq`將摘要表格寫入工作，若閘門失敗則讓檢查失敗。
5. 無論成功、失敗或取消，都會刪除評估和臨時代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會以通過的資料列數除以資料列總數。失敗、錯誤及略過的資料列都會拉低執行結果，因此一列故障與一個錯誤答案造成的影響相同。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，為每個答案評分 1 至 5。當資料列的分數達到評估器的閾值時，該列便算通過；除非你設定 `initializationParameters.threshold`，否則閾值為 3。重播確認每個評估器各自的閾值都會生效。評審模型來自 `MODEL_DEPLOYMENT`，因此執行不需要其他部署。

重播中有兩項細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應會傳送 `sample.output_items`，而代理程式呼叫託管 MCP 工具的資料列會因此出錯。錯誤的資料列會拉低通過率。
- **首次執行時使用評估名稱，而非其識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新執行器的 `create` 一律會建立新的評估群組，因此每次執行都使用自己的名稱並將其刪除。

### 結束代碼

Learn 表示，若品質不達標或發生作業失敗，命令會以 1 結束。重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2 時，品質不達標會以 **2** 結束，而作業錯誤會以 **1** 結束。工作流程會將任何非零結束代碼視為失敗，因此不會依賴兩者的差異。你自己的指令碼也應採用相同做法。

### 證據內容包括哪些項目

原始匯出包含代理的完整回答、報告連結和使用者名稱，因此工作流程絕不會上載它。 `evals/evidence.jq` 只會複製允許清單中的項目：閘門設定、執行狀態和計數、Token 用量，以及每一列的查詢、代理版本、評估器、分數、閾值、標籤和截短至 300 個字元的評審理由。理由可能會引用回答中的幾個字，因此請將此產物視為敏感資料。它會保留 14 天。原始檔案會在清理步驟中刪除。

### 自行執行閘門

在信任 CI 之前，先對已部署的代理執行閘門。 `evals/azure.eval.yaml` 目標 `dev-onboarding`.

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

取得 `<run-id>` 中的 `run start` 輸出。將閘門的結束代碼傳遞給 `--arg gate_exit`. `export.json` 包含完整回答和報告連結，因此已加入 git 忽略清單。完成後請將其刪除。在 PowerShell 中，請將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta 版)

Learn 亦介紹了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會接受代理 ID 作為 `name:version`。它目前是 **Beta 版**, 這是一個會變動的標籤，而且本課程未有執行它。若要採用，請像這裡的其他 Action 一樣，將它固定至已審核的提交。

### 關於 Evals API 的說明

OpenAI Python SDK 會顯示通知，指出 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日關閉。本課程的評估執行在 2026 年 12 月 10 日仍然成功，而當日查閱的 Learn 頁面中， `azd ai eval` 及 GitHub Action 均未提及棄用一事。本課程使用 `azd ai eval`，這是 Learn 為管線記載的做法。在採用之前，請重新查閱 [來源](#sources) 中的 Learn 頁面，並留意有否變更。

## 分支保護

在 `main` 中的 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 要求合併前先建立提取要求，並要求 Code Owners 批准。新增一個 `CODEOWNERS` 項目 `.github/workflows/` ，讓負責管線的人員審核工作流程變更。
- 要求狀態檢查 <strong>離線檢查</strong> 及 <strong>評估提取要求中的代理</strong>.
- 要求合併前分支必須保持最新。
- 禁止強制推送和刪除。

已要求的工作如果 <strong>遭到略過</strong> 會回報 `Success` ，而且不會阻止合併。這就是分叉提取要求、草稿提取要求，以及未設定的 `AGENT_EVAL_ENABLED` 仍可通過即時閘門的原因。對於分叉的貢獻，請先審核變更，再將分支推送至自己的儲存庫，讓提取要求由同一個儲存庫提出並執行閘門。請將缺少 `AGENT_EVAL_ENABLED` 視為閘門已關閉，而非檢查通過。

## 成本控制

| 措施 | 範本的運作方式 |
| --- | --- |
| 路徑篩選器 | 只有代理、評估、冒煙測試案例或工作流程檔案有變更時，兩個工作流程才會執行。 |
| 並行控制 | 評估會取消同一提取要求較舊的執行。部署工作則會排隊等候，因此部署不會在進行途中被中止。 |
| 略過規則 | 草稿提取要求、分叉提取要求和 Dependabot 提取要求均不會啟動即時工作。 |
| 開關 | 即時工作會維持關閉，直到 `AGENT_EVAL_ENABLED` 設為 `true`. |
| 列數上限 | `MAX_ROWS` (25) 會在花費任何 Token 之前，令離線工作失敗。 |
| 小型資料集 | 一個包含五列的評估約使用 10,000 至 12,000 個評審 Token，耗時 50 至 75 秒。 |

評審呼叫會計入部署的每分鐘 Token 配額，因此兩個提取要求同時進行評估時，小型部署可能會收到 HTTP 429。若發生此情況，請為 CI 使用獨立部署。如果執行器在清理步驟之前停止，暫存代理和評估就會留在原處。請不時清除殘留項目：代理名稱為 `<agent>-pr<number>-<run id>`，評估名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它讀取的資料集：重新執行本課程的指令後，名稱為 `eval-data-<timestamp>` 且符合 `evals/dataset.jsonl` 的資料集仍留在專案中，因此也要清除這些資料集 (請參閱 [清理](#clean-up))。請勿按排程重新執行提取要求閘門。生產環境的持續評估屬於 [第 12 課](../lesson-12-production-monitoring/README.md).

## 回復

`rollback.md` 是操作手冊。簡而言之：回復是路由變更，而不是重新部署。使用 `azd ai agent endpoint update`將端點固定至上一個正常版本，然後確認是哪個版本正在回應。不要急於刪除有問題的版本。Learn 明確指出，刪除並不等於回復。

## 強化管線

| 做法 | 原因 |
| --- | --- |
| 將每個 Action 固定至完整的提交 SHA，並在結尾註解中標明版本 | 標籤會變動。遭入侵的標籤會以你的權限在管線中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方程式碼片段。它會同時更新 SHA 和註解。 |
| 啟用儲存庫政策，要求 Action 使用完整長度的提交 SHA | 如此一來，平台會拒絕未固定版本的 Action，而不是依賴審核。 |
| `permissions: {}` 放在頂層，然後按工作設定 | 工作只會取得它明確要求的權限。 `id-token: write` 只會出現在需要登入 Azure 的工作中。 |
| `persist-credentials: false` 在 checkout 時 | 工作使用的 Token 不會留在已 checkout 的儲存庫中。 |
| 切勿使用 `pull_request_target` 執行提取要求中的程式碼 | 這會在具有機密資料的環境中執行。這些範本使用 `pull_request`. |
| 切勿將 `${{ github.event.* }}` 文字放進 `run:` | 不受信任的標題和分支名稱會變成 Shell 程式碼。請透過 `env:`. |
| 不要輸出 `azd env get-values` 或原始的 `azd ai agent show` 輸出 | 其中包含 ID 和端點。只輸出需要的兩個欄位。 |
| 避免將 ID 放入步驟 `env:` 無法隱藏的區塊 | GitHub 會在記錄頂部列印步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID `.github/workflows/` 透過 Code Owners 審核 | 同一儲存庫中的提取要求可以編輯可存取 Azure 的工作流程。 `evaluation` 環境的核准是第二重控制。 |

Dependabot 只會讀取 `.github/workflows/`之下的工作流程，因此請先複製範本。將此內容儲存為 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 疑難排解

| 症狀 | 原因 | 修正方法 |
| --- | --- | --- |
| `azure/login` 失敗並顯示 `AADSTS70021`，沒有相符的聯合身分識別記錄 | 工作使用的 OIDC 主體沒有聯合憑證。使用 `environment:` 的工作會使用環境主體，而 `azd pipeline config` 不會建立這些憑證。 | 為 `repo:<owner>/<repo>:environment:<name>` ([步驟 3](#add-the-environment-credentials)). |
| `azure/login` 無法取得 ID Token | 工作缺少 `id-token: write`. | 只將該權限新增至該工作。 |
| `azd deploy` 或 `azd ai agent delete` 失敗並顯示授權錯誤 (通常為 HTTP 403) | 該身分識別在專案中沒有 Foundry User 或 Contributor 角色。 | 在專案範圍指派這兩個角色。 |
| `azd ai agent show` 在全新 azd 環境中失敗 | `show` 會讀取 `azd deploy` 寫入 azd 環境的值，而全新的執行器尚未有任何值。 | 在同一工作中，於 `show` 之後執行 `azd deploy` 。 `azd ai agent endpoint show` 可在全新環境中運作。 |
| `azd ai agent doctor` (沒有 `--local-only`) 在 <strong>託管代理已啟用</strong> | 該代理尚未部署至該專案。 | 執行 `azd deploy`。管線只會在部署之前使用 `--local-only` 。 |
| 「有較新的提交已送出時停止」 | 你核准或重新執行了較舊的執行。 | 核准最新一次執行。回復是重新固定版本，而不是重新執行 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 失敗 | 可能是確實出現退化，也可能只是措辭有所變動。 ([步驟 2](#step-2-replay-the-smoke-cases))中查看工作記錄內的回覆，從手提電腦執行相同案例，然後修正指示或放寬比對詞語。 |
| 評估有 `errored` 列 | 預設的回應映射會在工具呼叫列上出錯。 | 將 `response` 映射至 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 失敗 | 首次執行需要評估名稱和 `--path`. | 請像工作流程一樣傳入名稱。 |
| 閘門步驟以 2 結束 | 品質未達標 (請參閱 [結束代碼](#exit-codes)). | 查看工作摘要表格，然後修正代理或閾值。 |
| `azd ai eval` 提示無法讀取擴充功能狀態 | `delete` 是在 azd 專案以外執行。此警告無關緊要。 | 請忽略。確認評估已刪除。 |
| 評估遇到 HTTP 429 | 評審部署的配額已用盡。 | 請稍候後重新執行、提高配額，或為 CI 使用獨立部署。 |
| 「沒有測試/test_*.py」錯誤 | 代理沒有單元測試。 | 請新增測試。沒有測試的管線甚麼也無法把關。 |
| 名稱為 `<agent>-pr<number>-<run id>` | 的代理殘留 | 清理步驟未有執行。 |

## 清理

如果你為練習建立了實際管線，請移除你建立的內容：

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

第一個指令會刪除 `dev-onboarding` 服務在 `azure.yaml` 中描述的代理及其所有版本。請在代理資料夾中執行：azd 會在 `azure.yaml`中查找服務名稱，因此代理名稱與服務名稱不同時會遭拒絕。新增 `--version <number>` 即可刪除單一版本。 `azd ai eval delete` 會移除評估及其執行記錄，但不會刪除它讀取的資料集。名稱為 `eval-data-<timestamp>` 且其資料列符合你的 `evals/dataset.jsonl` 的資料集會保留在專案中，因此也要列出並刪除它們。資料集指令來自獨立的 Beta `azure.ai.dataset` 擴充功能，而 [第 9 課](../lesson-9-agent-optimizer/README.md#clean-up) 會說明如何安裝、相關指令，以及為何在按前綴刪除前應先檢查資料集的資料列。然後在 <strong>設定</strong> > <strong>環境</strong> 中刪除環境，並移除複製的工作流程。刪除應用程式註冊會移除其聯合憑證。 `AGENT_EVAL_ENABLED` 變數，並移除複製的工作流程。刪除應用程式註冊會移除其聯合憑證。

## 已驗證的項目

於 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 及 `azure.ai.evaluations` 1.0.0-beta.2 (**Beta 版**).

<strong>即時執行</strong> 已針對一個用作測試的 Microsoft Foundry 專案進行驗證：以開發人員身分手動執行工作流程所執行的指令：

- 採用第 4 課的 `azure.yaml` 至暫存資料夾，並使用 `azd ai agent init --template`，然後 `azd deploy --no-prompt`.
- 五個冒煙測試案例 (5 個全部通過)，既透過 [步驟 2](#step-2-replay-the-smoke-cases) 中的執行器指令碼，也以純粹的請求方式在 [`rollback.md`](rollback.md)中執行，並分別使用 bash 和 PowerShell。
- 將端點固定至某個版本、部署新版本、提升該版本、透過 `agent_reference.version`檢查提供服務的版本、回復，以及 `azd ai agent delete --version`.
- 評估 `.agentignore` 變更：使用第 4 課本身的 `.agentignore`, `azd package` 會將 `azure.yaml` 放入程式碼套件。排除 `azure.yaml` 後，變更版本選擇器並再次執行 `azd deploy --no-prompt` 不會建立新版本。
- 評估閘門： `create`, `run start`, `run show --wait --fail-on`, `run output export`及 `delete`，包括證據篩選器、每個評估器的閾值和結束代碼。
- 每個提取要求建立暫存代理並在完成後清理的流程。
- `azd ai agent doctor --local-only` (7 個通過、0 個失敗、8 個略過).

**離線檢查:** `tests/test_agent_cicd.py` 會剖析兩個工作流程，並檢查版本固定項、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選器，以及本 README 中的命令和旗標。 `actionlint` ShellCheck 1.7.12 未在任何一個範本中報告問題。

**未執行:**

- 未測試 GitHub 託管的工作流程執行，因此未測試環境核准、從執行器透過 OIDC 登入、工作等待核准時的並行行為，以及構件上載。
- `azd pipeline config` 以及 `az ad app federated-credential create`。其描述來自說明文字和 azd 原始碼。
- 該 `microsoft/ai-agent-evals` Action。
- 最低限度的 Azure 角色集合。重現測試使用了開發人員身分識別。
- 刪除代理程式是否亦會移除其 Entra 代理程式身分識別。
- 分開的預備和正式環境專案。重現測試使用一個專案代表兩個階段。

## 資料來源

- [設定 CI/CD：使用 Azure Developer CLI 管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽版)
- [設定 CI/CD：管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽版)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽版)
- [Microsoft Foundry 評估擴充功能概覽](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將託管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 從 GitHub Actions 驗證 Azure 身分](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 對 CI/CD 管線的支援](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [關於使用 OpenID Connect 強化安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 保持 Actions 更新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制工作執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 以及 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 發佈後監察代理程式： [課程 12：正式環境監察](../lesson-12-production-monitoring/README.md).
- 在下次發佈前，根據代理程式的追蹤記錄改善代理程式： [課程 9：代理程式最佳化工具](../lesson-9-agent-optimizer/README.md).
- 針對代理程式執行排程工作： [課程 10：例行程序](../lesson-10-routines/README.md).
- 為代理程式提供記憶和技能： [課程 14：記憶和技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 及 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->