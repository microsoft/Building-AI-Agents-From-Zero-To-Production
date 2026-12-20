# 課程 13：使用 CI 部署代理程式/CD

在第 4 和第 5 課中，你手動部署了 Developer Onboarding 代理程式，使用 `azd deploy`。這適用於首次發布，但不適用於第十次：沒有人記得目前上線的是哪個版本、沒有人重新執行檢查，而且不良的提示變更在任何人查看之前就已送達使用者。

在本課程中，你會為同一個代理程式建置一條管線。每個提取要求都會經過評估。每次合併都會進行建置、測試、部署至預備環境、執行冒煙測試，並且只有在有人核准後才會升級至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在筆記型電腦上重播的冒煙測試檔案、一份小型評估，以及一份回復操作手冊。

> **狀態:** 已於 2026 年 12 月 10 日確認。 `azd ai eval` 命令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 和 `microsoft/ai-agent-evals` GitHub Action 均為 **Beta 版**, Learn CI/CD 指南中，託管代理程式相關部分標示為 **(預覽)**. 命令和輸出可能會變更。Learn 頁面列於 [來源](#sources).

> **驗證內容:** 中的離線測試 `tests/test_agent_cicd.py` 和 `actionlint` 會檢查兩個工作流程範本。工作流程執行的命令已手動對使用 azd 1.40.2 的暫時 Microsoft Foundry 專案重播，並且 `azure.ai.agents` 1.3.1. **未執行任何 GitHub 託管工作流程，且 `azd pipeline config` 未執行.** 完整清單請見 [驗證內容](#what-is-validated).

## 學習目標

完成本課程後，你將能夠：

- 說明交付代理程式與交付一般應用程式有何不同。
- 設定 GitHub 到 Azure 的無密碼登入 (OIDC)，並確切了解 `azd pipeline config` 會建立什麼。
- 使用 `azd ai eval`.
- 以評估通過率作為提取要求的合併門檻。部署至預備環境、執行冒煙測試，並在核准後升級至正式環境，不會將流量導向未經測試的版本。
- 將端點指向已知良好的版本，以執行回復。
- 讓管線成本低廉、對來自分叉的提取要求安全，並強化供應鏈攻擊防護。

## 先決條件

| 你需要 | 原因 |
| --- | --- |
| 至少部署過一次的第 4 課託管代理程式 | 管線會部署 `lesson-4-agentdeployment/hosted-agent`. |
| [第 3 課](../lesson-3-agent-evals/README.md) (評估) | 此合併門檻會重用以評審模型評分的評估器概念。 |
| 你可管理的 GitHub 存放庫，以及環境 | 環境會存放核准設定和各階段的變數。在 GitHub Free 方案中，環境僅適用於公開存放庫。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本會固定使用 1.40.2。 |
| 此 `azure.ai.agents` 擴充功能 (1.3.1) | 請使用以下命令安裝： `azd extension install azure.ai.agents --version 1.3.1`. |
| 此 `azure.ai.evaluations` 擴充功能 (**Beta 版**, 1.0.0-beta.2) | 請使用以下命令安裝： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。 `microsoft.foundry` 擴充功能套件未包含它，因此請另外明確安裝。 |
| Python 3.13 | 第 4 課代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用於設定變數和驗證動作固定版本。 |
| `jq` 以及 `yq` (選用) | 可在你的電腦上重播工作流程步驟。範本使用 GitHub 託管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，並在 Foundry 專案上指派角色的權限 | OIDC 需要管線的身分識別。如果你無法自行建立，請洽詢管理員。 |

範本會從 `MODEL_DEPLOYMENT` 變數讀取模型部署名稱，而本課程會使用 `gpt-5.1` 進行聊天，以及使用另一個模型作為評估評審。模型會依照公布的排程退役，因此請在為將執行數月的管線選擇部署項目前，先查看 [模型退役時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式交付與應用程式交付的差異

代理程式管線與其他管線一樣，包含建置、測試、部署、發布等階段。不同之處在於各階段能保證的內容。

| 考量項目 | 一般應用程式管線 | 代理程式管線 |
| --- | --- | --- |
| 測試通過代表什麼 | 相同輸入、相同輸出。你會驗證兩者完全相等。 | 相同提示每次都會得到不同措辭。 <strong>冒煙測試案例</strong> 會使用寬鬆、不區分大小寫的子字串比對，確認代理程式仍在運作且沒有偏離範圍。 <strong>評估</strong> 則會評分品質：評審模型會對資料集中的回答評分，合併門檻是通過率，而不是「全部亮綠燈」。 |
| 未提交變更時會有什麼變化 | 幾乎沒有：相依性已鎖定。 | 模型部署 (版本會退役、配額會變動)，工具端點和向量儲存庫內容也會改變。同一個提交下週的行為可能不同，因此也要定期執行檢查 ([第 12 課](../lesson-12-production-monitoring/README.md)). |
| 部署與發布 | 部署就是發布。 | `azd deploy` 會建立新的不可變代理程式 <strong>版本</strong>. 除非指定版本，否則代理程式端點會提供最新版本。因此，發布其實是路由變更，所以要先固定正式環境使用的版本。 |
| 回復 | 重新部署舊版組建。 | 將端點指向較舊版本。版本會保留，直到你將其刪除，而且版本號絕不會重複使用。 |
| 身分識別 | 單一部署身分識別。 | 管線身分識別負責部署。每個代理程式本身的身分識別則在執行階段呼叫模型和工具。僅授予各身分識別所需的角色。 |
| 環境 | 通常是單一應用程式搭配多個部署位置。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘。 | 也包含模型權杖。本課程重播中的五列評估使用了約 1 萬至 1.2 萬個評審權杖，耗時約一分鐘。 |

## 本課程內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置和測試、部署至預備環境、執行冒煙測試，然後在核准後升級至正式環境。 |
| `workflows/evaluate-agent.yml` | 提取要求合併門檻：所有人都會執行離線檢查，同一存放庫中的提取要求則會執行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程冒煙測試工作流程相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 從允許清單建置證據成品，因此代理程式回答絕不會離開此次執行。 |
| `rollback.md` | 回復操作手冊。 |

工作流程位於此資料夾，而非 `.github/workflows/`，因此不會在課程存放庫中執行。若要使用，請將它們複製到你自己的存放庫 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

## 管線一覽

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 合併門檻 | 位置 | 以下情況會使管線停止： |
| --- | --- | --- |
| 單元測試 | `build-test`, `offline-checks` | 任何代理程式測試失敗，或代理程式沒有測試。 |
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有問題。不需要登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或偏離其職責範圍。 |
| 評估通過率 | `live-eval` | 通過的資料列少於 80%。 |
| 環境核准 | `evaluation`, `production` | 必要的審核者尚未核准。 |
| 提供版本檢查 | `promote-production` | 端點提供的不是剛升級的版本。 |

## 步驟 1：在自己的電腦上執行檢查

執行 `build-test` 工作所執行的內容，這樣管線失敗時才不會讓你措手不及。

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

接著執行離線專案檢查。無須登入：使用佔位值代替 Foundry 專案。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

至少有一項檢查通過且沒有任何失敗時，命令會以 0 結束；任何檢查失敗時以 1 結束；所有檢查都略過時則以 2 結束。 `azd env new` 會將新的環境設為預設環境，因此完成後，請刪除 `.azure/offline` 資料夾並執行 `azd env select <your-environment>` 即可切回你自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 的格式與課程冒煙測試工作流程使用的檔案相同。每個案例都會向代理程式的 Responses 端點傳送提示，並檢查回覆：

| 斷言 | 意義 |
| --- | --- |
| `status` | HTTP 狀態必須相符。 |
| `contains_any` | 至少要出現其中一個詞。 |
| `contains_all` | 每個詞都必須出現。 |
| `contains_none` | 不得出現任何指定詞。 |

比對時不區分大小寫，因此代理程式改用其他措辭回答也能通過。 `save_response_id_as` 以及 `use_previous_response_id` 會串接兩輪對話，這正是 `threading-turn-2` 用來確認代理程式記得你說過的內容的方式。

冒煙測試案例應保持精簡且成本低廉。它們用來確認代理程式仍在運作且沒有偏離範圍；評估則用來評判品質。

管線會使用 `JFolberth/ai-smoketest` 動作執行這些案例。你可以在筆記型電腦上執行相同的執行器指令碼，並固定在相同的提交版本。首先部署代理程式，並讀取它建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

此 `show` 輸出包含識別碼，因此只讀取你需要的欄位： `name`, `version` 以及 `status`.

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

將 `--agent-version 1` 替換為回報的版本 `show` 。省略此旗標即可測試端點目前提供的版本。將 `FOUNDRY_PROJECT_ENDPOINT` 設為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後請刪除 `smoke-tests.py` 。這是下載的副本，不屬於本課程內容。

## 步驟 3：讓 GitHub 無須密碼即可登入 Azure

OpenID Connect (OIDC) 可讓工作流程使用短效的 GitHub 權杖換取 Azure 權杖。你不必儲存密碼。Azure 會信任一項 <strong>同盟認證</strong> ，其內容指出：來自這個存放庫、具有這個主體的權杖，可以使用這個應用程式。 `azure/login` 動作會執行權杖交換。 `azd config set auth.useAzCliAuth true` 接著讓 azd 重用該 Azure CLI 工作階段。

你可以透過兩種方式建立身分識別：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需工作 | 執行一個互動式命令。 | 步驟較多。 |
| 角色 | 預設會授予訂閱範圍的 Contributor 和 User Access Administrator。 `--principal-role` 可變更角色。 | 你要授予 Learn 列出的角色： **Foundry User** 以及 **Contributor** 並將範圍設為 Foundry 專案。 |
| 同盟認證 | 僅限分支和提取要求主體。 | 你使用的每個主體都要建立一項認證，包括環境主體。 |
| 變數 | 會寫入存放庫變數。 | 由你自行填寫。 |
| 適用情境 | 在沙箱訂閱中學習。 | 共用和正式環境訂閱。 |

### 的功能 `azd pipeline config` 會

`azd pipeline config` 採互動式操作。即使 azd 在 CI 中自行啟用無提示模式，也無法搭配 `--no-prompt`使用。由於這會變更你的租用戶，本課程 <strong>並未</strong> 執行此命令。以下說明來自命令說明和 azd 1.40.2 原始碼。

```bash
azd pipeline config
```

此命令會：

1. 建立或重用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 為其指派角色。預設會在你的訂閱上授予 Contributor 和 User Access Administrator，權限遠超過部署管線所需。
3. 新增同盟認證，使用簽發者 `https://token.actions.githubusercontent.com` 以及對象 `api://AzureADTokenExchange`。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 設定存放庫 <strong>變數</strong>, 而非祕密： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 以及 `AZURE_CLIENT_ID`。這些識別碼並非認證。祕密僅來自 `pipeline.secrets` 中的 `azure.yaml`.
5. 新增入門用的 `.github/workflows/azure-dev.yml` （若你的存放庫尚無此檔案）。它未固定版本，而且有頂層 `id-token: write`，因此請改用本課程的範本。

它 <strong>不會</strong> 為 GitHub 環境建立聯合憑證。如果你使用較舊版本的 azd，且 Bicep 或 Terraform 參數包含引號、反斜線或換行，請升級至 azd 1.40.2 後再次執行，因為該版本變更了這些值的儲存方式 (請參閱 [來源](#sources)).

請勿將 `--auth-type client-credentials` 用於此管線。它會建立長效密鑰，而這正是 OIDC 要避免的情況。

### 新增環境憑證

宣告 `environment:` 的工作會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境各自都需要一個聯合憑證：

| 工作 | 環境 | 主體 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

將此內容儲存為 `credential-production.json`，再用各自的名稱和主體為另外兩個環境重複此步驟。課程中未執行此步驟：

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

接著，授予此身分 Learn 列出的程式碼部署角色： **Foundry 使用者** 和 <strong>參與者</strong>, 並將角色指派範圍設為目標 Foundry 專案，而非訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。請使用不同的 Foundry 專案，並盡可能為正式環境使用不同的身分。

## 步驟 4：建立環境和變數

在 <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護措施 |
| --- | --- | --- |
| `evaluation` | 提取要求的即時評估 | 必要的審核者。同一儲存庫中的提取要求可以編輯工作流程檔案，因此這項核准機制可防止未經審查的程式碼存取 Azure。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 升級至正式環境 | 必要的審核者 (最多六位), <strong>禁止自行審核</strong>, 部署分支： `main` 僅限。 |

工作的 `environment:` 會決定它讀取哪個環境的變數和密鑰，而環境密鑰只有在核准通過後才會提供給工作。因此範本會從各環境讀取 Foundry 值。唯一例外是 `AGENT_EVAL_ENABLED`： `live-eval` 工作的 `if:` 會在環境確定之前先行評估，因此該切換值必須是 <strong>儲存庫</strong> 變數。

將下列變數新增至 <strong>每個</strong> 環境，並填入該環境專屬的值。請使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租用戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案所在的區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式搜尋的向量儲存區。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

接著啟用即時評估。在設定此儲存庫變數之前，這項功能會保持關閉：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 密鑰還是變數？

| 值 | 儲存為 | 原因 |
| --- | --- | --- |
| 用戶端、租用戶和訂用帳戶識別碼 | 變數 (如果組織偏好，也可以設為環境密鑰) | 它們用來識別身分。它們不是憑證：聯合憑證的主體會決定誰可以登入。範本會讀取 `secrets.X || vars.X`，因此兩者皆可。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密鑰 | 不要存放。 | OIDC 不需要這些資訊。如果你新增了任何一項，請將它儲存為環境密鑰，且絕不可將其輸出。 |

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
| `paths:` 篩選條件 | 篩選條件無法讀取 `env`，因此也請變更字面路徑。 |
| `PASS_RATE`, `MAX_ROWS` | 中的門檻值和資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的資料集。 |

範本中的每個動作都固定至完整的提交 SHA，並在尾端註解中標示版本。請自行檢查每個固定版本。此命令會列印標籤所指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 位於 `v7.0.1` 它會列印 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送變更至代理程式、煙霧測試案例或工作流程時執行，也可以手動觸發。其頂層 `main` 皆為空白。每個工作只要求所需的權限，而且只有兩個部署工作會取得 `permissions` 。 `id-token: write`.

### 建置與測試

`build-test` 不會存取 Azure。它會安裝代理程式的相依項目並執行單元測試 (若沒有測試也會失敗，因為沒有測試的管線就無法把關任何項目)，並驗證 `smoke-cases.json` 使用 `jq`，接著以預留位置值執行 `azd ai agent doctor --local-only` 。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中一次執行一個 (`cancel-in-progress: false`，因此較新的執行會等待，不會在部署進行到一半時中斷)。它會使用 OIDC 登入，然後：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會設定代理程式的 `azure.yaml` 所需的所有值：租用戶、專案端點和識別碼、模型部署，以及向量儲存區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 下的檔案，並且只列印版本和狀態。狀態必須是 `active`。接著，煙霧測試案例會針對完全相同的版本執行。

部署之前，工作流程會確認 `azure.yaml` 已列在代理程式的 `.agentignore`中。azd 會將套件 `azure.yaml` 與程式碼一起打包，除非你將其排除；正式環境工作會在執行器的工作區中編輯 `azure.yaml` 。若未排除，路由變更就會改變套件並建立新版本。

### 升級至正式環境

`promote-production` 會等待審核者。審核者可能在推送數小時後才核准，因此工作會先執行防護檢查：如果 `main` 比此執行所建置的提交更新，就會停止。請改為核准較新的執行。接著：

1. **找出目前正式環境提供的版本.** 全新的執行器沒有代理程式的 azd 狀態，因此工作會查詢 Foundry REST API，確認端點提供的是哪個版本。404 表示這是首次發行。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`中套用選取器。因此工作會將目前版本的 100% 規則寫入 `azure.yaml`，接著執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供固定的版本。
4. <strong>對候選版本執行煙霧測試</strong> 並使用固定版本的工作階段。固定版本的工作階段會在運算執行期間維持使用候選版本。閒置逾時後 (預設為 15 分鐘) 它會恢復使用端點的版本。
5. **升級.** 為候選版本設定 100% 規則，並再次執行 `endpoint update` 。
6. **驗證.** 不含工作階段的新要求必須由已升級的版本回應。回應會在 `agent_reference.version`.
7. <strong>中回報版本</strong>, 並再次以用戶端實際使用的方式進行煙霧測試
8. **失敗時復原.** 如果升級後的任何步驟失敗，工作會再次固定至先前的版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三個重要細節，而本課程的重播都觀察到了：

- 選取器是字面值。azd 不會展開 `${VAR}` 中的內容 `agentEndpoint`，因此工作會在執行器的工作區中編輯檔案。此編輯不會提交。
- 選取器只接受一條 100% 規則。兩條規則的分流設定會遭 HTTP 400 拒絕，因此範本會將所有流量導向單一版本。
- 首次發行無法設置把關機制。沒有可供固定的版本，而預設選取器會提供最新版本。核准和預備環境煙霧測試仍能提供保護。

## 步驟 6：以評估結果把關提取要求

`evaluate-agent.yml` 包含兩個工作。

**`offline-checks`** 會對每個提取要求執行，包括來自分支的提取要求。它會執行代理程式的測試、驗證煙霧測試案例、確認評估定義包含一個代理程式目標和至少一個評估器，並在資料集為空、有列缺少 `query`，或列數超過 `MAX_ROWS` 時失敗。它不會耗用任何 Token。

**`live-eval`** 只有在下列條件全部成立時才會執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`、提取要求來自同一個儲存庫、不是草稿，而且作者不是 Dependabot。來自分支和 Dependabot 的提取要求不會取得密鑰或 OIDC 權杖，因此永遠不會執行此工作。此工作會：

1. 將提取要求中的程式碼部署為名為 <strong>的暫時代理程式</strong> ，方式是在執行器所複製的 `<agent>-pr<number>-<run id>`中，為服務指定新名稱。每個提取要求都會測試自己的程式碼，絕不會碰觸實際代理程式。 `azure.yaml`。
2. 對暫時代理程式執行煙霧測試。五個低成本要求可在評估耗用評審 Token 前，確認部署正常運作。
3. 以執行專屬的名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建置 <strong>證據</strong> 成品，並使用 `evals/evidence.jq`將摘要表寫入工作，若把關檢查失敗則讓檢查失敗。
5. 無論成功、失敗或取消，都會刪除評估和暫時代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會以通過的列數除以總列數。失敗、錯誤和略過的列都會計入，因此一列損毀造成的影響，和一個答案錯誤一樣大。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，為每個答案評分 1 到 5。當列的分數達到評估器門檻時便會通過；除非你設定 `initializationParameters.threshold`，否則門檻為 3。重播確認了每個評估器各自設定的門檻會生效。評審模型取自 `MODEL_DEPLOYMENT`，因此執行時不需要其他部署。

重播中有兩個細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應會傳送 `sample.output_items`，而在代理程式呼叫託管 MCP 工具的列上會發生錯誤。錯誤列會拉低通過率。
- **首次執行時使用評估名稱，而非其識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新執行器上的 `create` 一律會建立新的評估群組，因此每次執行都會使用自己的名稱並將其刪除。

### 結束代碼

Learn 表示，若品質不符或發生作業失敗，命令會以 1 結束。在重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2，品質不符時以 **2** 結束，作業錯誤時以 **1** 結束。工作流程會將任何非零結束代碼視為失敗，因此不依賴兩者的差異。你自己的指令碼也應採取相同做法。

### 證據內容

原始匯出內容包含代理程式的完整回答、報告連結和使用者名稱，因此工作流程絕不會上傳它。 `evals/evidence.jq` 只複製允許清單中的內容：閘門設定、執行狀態和計數、token 用量，以及每一列的查詢、代理程式版本、評估器、分數、門檻、標籤和截斷至 300 個字元的裁判理由。理由可能引用回答中的幾個字，因此請將此產物視為敏感資料。它會保留 14 天。原始檔案會在清理步驟中刪除。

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

從 `<run-id>` 輸出中取得 `run start` 。將閘門的結束代碼傳給 `--arg gate_exit`. `export.json` 包含完整回答和報告連結，因此已加入 git 忽略清單。完成後請刪除。在 PowerShell 中，請將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta 版)

Learn 也介紹了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會將代理程式 ID 作為 `name:version`。它目前是 **Beta 版**, 這是會變動的標籤，而且本課程並未執行它。如果你要採用它，請像這裡的其他動作一樣，固定到經過審查的提交。

### 關於 Evals API 的說明

OpenAI Python SDK 會顯示通知，指出 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日關閉。本課程的評估工作在 2026 年 12 月 10 日仍成功執行，而當天查看的 Learn 頁面中， `azd ai eval` 和 GitHub Action 都沒有提到棄用一事。本課程使用 `azd ai eval`，這是 Learn 為管線記錄的路徑。在 [來源](#sources) 中重新查看 Learn 頁面，再據此建置，並留意是否有變更。

## 分支保護

在 `main` 中保護 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 要求合併前先提出提取要求，並要求 Code Owners 核准。新增 `CODEOWNERS` 項目，適用於 `.github/workflows/` ，讓工作流程變更必須經由管線負責人審查。
- 要求狀態檢查 <strong>離線檢查</strong> 和 <strong>評估提取要求中的代理程式</strong>.
- 要求合併前分支必須是最新狀態。
- 禁止強制推送和刪除。

若必要工作 <strong>遭到略過</strong> 會回報 `Success` ，且不會阻止合併。因此，來自分支的提取要求、草稿提取要求，以及未設定的 `AGENT_EVAL_ENABLED` 都能通過即時閘門。對於來自分支的貢獻，請先審查變更，再將分支推送到你的存放庫，讓提取要求來自相同的存放庫，並執行閘門。請將缺少 `AGENT_EVAL_ENABLED` 視為閘門已關閉，而非已通過。

## 成本控管

| 機制 | 範本中的用法 |
| --- | --- |
| 路徑篩選器 | 只有在代理程式、評估、冒煙測試案例或工作流程檔案變更時，兩個工作流程才會執行。 |
| 並行控制 | 評估會取消同一提取要求中較舊的執行。部署工作則會排入佇列，因此部署不會在進行到一半時被中斷。 |
| 略過規則 | 草稿提取要求、來自分支的提取要求和 Dependabot 提取要求都不會啟動即時工作。 |
| 開關 | 即時工作會維持關閉，直到 `AGENT_EVAL_ENABLED` 設為 `true`. |
| 列數上限 | `MAX_ROWS` (25) 會在花費任何 token 之前，讓離線工作失敗。 |
| 小型資料集 | 使用五列資料的評估約用了 1 萬至 1 萬 2 千個裁判 token，耗時 50 至 75 秒。 |

裁判呼叫會計入部署的每分鐘 token 配額，因此若兩個提取要求同時進行評估，小型部署可能會傳回 HTTP 429。如果發生這種情況，請使用專供 CI 使用的獨立部署。如果執行器在清理步驟之前停止，暫存代理程式和評估就會留在原處。請不時清除殘留項目：代理程式的名稱為 `<agent>-pr<number>-<run id>`，評估的名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它讀取的資料集：重播本課程的指令後，名稱為 `eval-data-<timestamp>` 且符合 `evals/dataset.jsonl` 的資料集仍留在專案中，因此也請一併清除 (請參閱 [清理](#clean-up))。請勿排程重新執行提取要求閘門。對正式環境進行持續評估屬於 [第 12 課](../lesson-12-production-monitoring/README.md).

## 復原

`rollback.md` 是作業手冊。簡單來說：復原是路由變更，不是重新部署。請使用 `azd ai agent endpoint update`將端點固定到上一個正常版本，然後確認目前回應的是哪個版本。不要急著刪除有問題的版本。Learn 明確指出，刪除不等於復原。

## 強化管線

| 做法 | 原因 |
| --- | --- |
| 將每個動作固定到完整的提交 SHA，並在結尾註解中標示版本 | 標籤會變動。遭入侵的標籤會以你的權限在管線中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方的程式碼片段。它會一併更新 SHA 和註解。 |
| 啟用存放庫政策，要求動作使用完整長度的提交 SHA | 如此一來，平台會拒絕未固定版本的動作，而不是仰賴審查。 |
| `permissions: {}` 放在最上方，然後依工作設定 | 工作只會取得它明確要求的項目。 `id-token: write` 只會出現在登入 Azure 的工作中。 |
| `persist-credentials: false` 用於 checkout 時 | 工作使用的 token 不會留在已 checkout 的存放庫中。 |
| 絕不使用 `pull_request_target` 搭配提取要求中的程式碼 | 它會以機密執行。這些範本使用 `pull_request`. |
| 絕不要將 `${{ github.event.* }}` 文字放進 `run:` | 不受信任的標題和分支名稱可能變成 shell 程式碼。請透過 `env:`. |
| 不要輸出 `azd env get-values` 或原始的 `azd ai agent show` 輸出 | 其中包含 ID 和端點。只輸出你需要的兩個欄位。 |
| 不要在步驟的 `env:` 區塊中放入 ID，以免無法隱藏 | GitHub 會在記錄頂端列印步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID `.github/workflows/` 的變更 | 並透過 Code Owners 審查 `evaluation` 同一存放庫中的提取要求可以修改取得 Azure 存取權的工作流程。 |

環境核准是第二道控管措施。 `.github/workflows/`Dependabot 只會讀取 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 底下的工作流程，因此請先複製範本。請將以下內容儲存為

| 疑難排解 | 症狀 | 原因 |
| --- | --- | --- |
| `azure/login` 解決方法 `AADSTS70021`發生錯誤 | ，且沒有符合的聯合身分記錄 `environment:` 工作中的 OIDC 主體沒有聯合認證。使用 `azd pipeline config` 的工作會使用環境主體，而 | 不會建立這類認證。 `repo:<owner>/<repo>:environment:<name>` ([新增](#add-the-environment-credentials)). |
| `azure/login` 步驟 3 | 無法取得 ID token `id-token: write`. | 工作缺少 |
| `azd deploy` 請只將該權限加到這項工作。 `azd ai agent delete` 或 (發生授權錯誤) | 通常是 HTTP 403 | 該身分在專案中缺少 Foundry User 或 Contributor 角色。 |
| `azd ai agent show` 請在專案範圍指派這兩個角色。 | `show` 在全新的 azd 環境中失敗 `azd deploy` 會讀取 | 寫入 azd 環境的值，而全新的執行器一開始沒有這些值。 `show` 請在同一項工作中，於 `azd deploy` 之後執行 `azd ai agent endpoint show` 。 |
| `azd ai agent doctor` (可在全新環境中運作。 `--local-only`) 沒有 <strong>時會失敗</strong> | Hosted agents 已啟用 | 該代理程式尚未部署到該專案。 `azd deploy`請執行 `--local-only` 。管線只會在部署前使用 |
| 。「有較新的提交時就停止」 | 你核准或重新執行了較舊的執行。 | 請核准最新的執行。復原是重新固定版本，而不是重新執行 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 上失敗 | 可能是實際退步，也可能是措辭有所變動。 ([請在工作記錄中查看回覆，並從你的筆記型電腦執行相同案例](#step-2-replay-the-smoke-cases))步驟 2 |
| ，然後修正指示或擴大符合的字詞。 `errored` 評估包含 | 列 | 預設的回應對應方式會在工具呼叫列上出錯。 `response` 請將 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 對應至 | 。 `--path`. | 失敗 |
| 第一次執行需要評估名稱和 | 。 (請依照工作流程傳入名稱。 [閘門步驟以 2 結束](#exit-codes)). | 品質未達標 |
| `azd ai eval` 請參閱 | `delete` 結束代碼 | 。請閱讀工作摘要表格，然後修正代理程式或門檻。 |
| 出現無法讀取擴充功能狀態的警告 | 是在 azd 專案之外執行。這項警告不影響運作。 | 忽略即可。請確認評估已刪除。 |
| 評估發生 HTTP 429/裁判部署的配額已用盡。_*.請稍候後重新執行、提高配額，或使用專供 CI 使用的獨立部署。 | 「No tests | test |
| py」錯誤 `<agent>-pr<number>-<run id>` | 代理程式沒有單元測試。 | 請新增測試。沒有測試的管線無法對任何項目設下閘門。 |

## 殘留的代理程式名稱為

清理步驟未執行。

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

請在 Foundry 入口網站中刪除它們。 `dev-onboarding` 清理 `azure.yaml` 如果你為了練習而建立了實際管線，請移除你建立的項目： `azure.yaml`第一個指令會刪除 `--version <number>` 服務在 `azd ai eval delete` 中所描述的代理程式及其所有版本。請在代理程式資料夾中執行該指令：azd 會從 `eval-data-<timestamp>` 查詢服務名稱，因此若代理程式名稱與服務名稱不同，就會遭到拒絕。加上 `evals/dataset.jsonl` 即可刪除單一版本。 `azure.ai.dataset` 會移除評估及其執行項目，但不會刪除它讀取的資料集。名稱為 [且列資料符合你](../lesson-9-agent-optimizer/README.md#clean-up) 的資料集仍會留在專案中，因此也請列出並刪除這些資料集。資料集指令來自獨立的 Beta **擴充功能，而** > **第 9 課** 會說明如何安裝、使用哪些指令，以及為何在根據前綴刪除資料集前應先檢查其中的資料列。接著請到 `AGENT_EVAL_ENABLED` 設定

## 環境

中刪除環境，再刪除 `azure.ai.agents` 變數，並移除複製的工作流程。刪除應用程式註冊後，其聯合認證也會一併移除。 `azure.ai.evaluations` 驗證項目 (**於 2026 年 12 月 10 日使用 azd 1.40.2、**).

**1.3.1 和** 1.0.0-beta.2

- Beta 版 `azure.yaml` 即時執行 `azd ai agent init --template`並對臨時 Microsoft Foundry 專案進行測試：使用開發人員身分，手動執行工作流程中的指令： `azd deploy --no-prompt`.
- 採用第 4 課的 (範本，並將它放入暫存資料夾，使用)，然後 [五個冒煙測試案例](#step-2-replay-the-smoke-cases) 5 個通過（共 5 個） [`rollback.md`](rollback.md)，分別透過
- 步驟 2 `agent_reference.version`中的執行器指令碼，以及在 bash 和 PowerShell 中以純粹請求的方式執行。 `azd ai agent delete --version`.
- 將端點固定到某個版本、部署新版本、升級該版本、透過 `.agentignore` 確認服務提供的版本、復原，以及 `.agentignore`, `azd package` 。 `azure.yaml` 變更：使用第 4 課本身的 `azure.yaml` 會將 `azd deploy --no-prompt` 放入程式碼套件中。排除
- 後，變更版本選取器並再次執行 `create`, `run start`, `run show --wait --fail-on`, `run output export`不會建立新版本。 `delete`評估閘門：
- ，以及
- `azd ai agent doctor --local-only` (，包括證據篩選器、每個評估器的門檻和結束代碼。暫存代理程式的每個提取要求流程，以及清理作業。7 個通過、0 個失敗、8 個略過).

**離線檢查通過:** `tests/test_agent_cicd.py` 會剖析兩個工作流程，並檢查固定版本、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選條件，以及此 README 中的命令與旗標。 `actionlint` 使用 ShellCheck 1.7.12 檢查時，兩個範本都沒有回報任何問題。

**未執行:**

- 尚未測試 GitHub 代管工作流程執行，包括環境核准、從執行器使用 OIDC 登入、工作等待核准時的並行行為，以及成品上傳。
- `azd pipeline config` 和 `az ad app federated-credential create`。其說明來自說明文字和 azd 原始碼。
- 該 `microsoft/ai-agent-evals` Action。
- Azure 角色的最小集合。重播使用開發人員身分。
- 刪除代理程式是否也會移除其 Entra 代理程式身分。
- 分開的暫存與正式環境專案。重播在兩個階段都使用同一個專案。

## 參考資料

- [設定 CI/CD：使用 Azure Developer CLI 設定代管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽)
- [設定 CI/CD：設定代管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽)
- [Microsoft Foundry 評估擴充功能概觀](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將代管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理代管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的代管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 從 GitHub Actions 驗證 Azure](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 對 CI/CD 管線的支援](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [關於使用 OpenID Connect 強化安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 讓 actions 保持在最新版本](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制工作執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 發行後監控代理程式： [課程 12：正式環境監控](../lesson-12-production-monitoring/README.md).
- 在下次發行前，根據追蹤資料改善代理程式： [課程 9：代理程式最佳化工具](../lesson-9-agent-optimizer/README.md).
- 對代理程式執行排程工作： [課程 10：例行程序](../lesson-10-routines/README.md).
- 為代理程式提供記憶與技能： [課程 14：記憶與技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->