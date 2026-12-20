# 第 13 課：使用 CI/CD

在第 4 和第 5 課中，你曾手動部署 Developer Onboarding 代理程式，使用 `azd deploy`。這適用於首次發佈，但不適用於第十次：沒有人記得目前正在使用哪個版本，沒有人會重新執行檢查，而錯誤的提示變更會在有人查看之前送到用戶手上。

在本課中，你會為同一個代理程式建立一條流水線。每個拉取要求都會經過評估。每次合併都會建置、測試、部署至預備環境、進行冒煙測試，並且只會在有人批准後才推廣至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在手提電腦上重播的冒煙測試檔案、一個小型評估，以及一份回復作業手冊。

> **狀態:** 於 2026 年 12 月 10 日核實。 `azd ai eval` 指令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 以及 `microsoft/ai-agent-evals` GitHub Action 為 **Beta 版**, ，而 Learn CI/CD 指引中有些部分標示為 **(預覽)**. 指令和輸出可能會有變更。Learn 頁面列於 [來源](#sources).

> **驗證範圍:** 中的離線測試 `tests/test_agent_cicd.py` 和 `actionlint` 都會檢查兩個工作流程範本。工作流程執行的指令已使用 azd 1.40.2，針對一個臨時 Microsoft Foundry 專案手動重播，並且 `azure.ai.agents` 1.3.1. **未執行任何 GitHub 託管工作流程，亦 `azd pipeline config` 未執行.** 完整清單載於 [驗證範圍](#what-is-validated).

## 學習目標

完成本課後，你將能夠：

- 解釋交付代理程式與交付一般應用程式有何不同。
- 設定 GitHub 透過無密碼方式登入 Azure (OIDC)，並準確了解它會建立甚麼。 `azd pipeline config` 會建立。
- 使用以下項目，設定拉取要求必須通過評估及格率檢查： `azd ai eval`.
- 部署至預備環境、進行冒煙測試，並在取得批准後才推廣至正式環境，避免向用戶提供未經測試的版本。
- 將端點指向已知良好的版本，以便回復。
- 令流水線成本低廉、對來自分叉的拉取要求安全，並能抵禦供應鏈攻擊。

## 先決條件

| 你需要 | 原因 |
| --- | --- |
| 第 4 課的託管代理程式，且至少已部署過一次 | 流水線會部署 `lesson-4-agentdeployment/hosted-agent`. |
| [第 3 課](../lesson-3-agent-evals/README.md) (評估) | 此閘門會重用以評審者評分評估器為基礎的概念。 |
| 一個你有權管理、並設有環境的 GitHub 存放庫 | 環境會保存批准設定和各階段的變數。在 GitHub Free 方案中，環境只適用於公開存放庫。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本會固定使用 1.40.2。 |
| 該 `azure.ai.agents` 擴充功能 (1.3.1) | 使用以下指令安裝： `azd extension install azure.ai.agents --version 1.3.1`. |
| 該 `azure.ai.evaluations` 擴充功能 (**Beta 版**, 1.0.0-beta.2) | 使用以下指令安裝： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。此 `microsoft.foundry` 擴充功能套件不包含它，因此請明確安裝。 |
| Python 3.13 | 第 4 課代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用於設定變數及驗證 Action 固定版本。 |
| `jq` 和 `yq` (可選) | 在你的電腦上重播工作流程步驟。範本會使用 GitHub 託管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，並在 Foundry 專案上指派角色的權限 | OIDC 需要為流水線設定身分識別。如你無法自行設定，請向管理員求助。 |

範本會從以下項目讀取模型部署名稱： `MODEL_DEPLOYMENT` 此課程使用 `gpt-5.1` 作為聊天模型及評估評審模型。模型會按公布的時間表退役，因此在選擇要用於持續執行數月的流水線部署模型前，請先查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式交付與應用程式交付有何不同

代理程式流水線與其他流水線一樣，都有建置、測試、部署和發佈階段。不同之處在於各階段能夠保證甚麼。

| 考量事項 | 一般應用程式流水線 | 代理程式流水線 |
| --- | --- | --- |
| 測試通過代表甚麼 | 相同輸入，相同輸出。你會檢查結果是否完全相同。 | 相同提示每次都會得到不同措辭的回覆。 <strong>冒煙測試案例</strong> 會使用寬鬆、不區分大小寫的子字串比對，以確認代理程式正常運作且沒有偏離範圍。 <strong>評估</strong> 則會評分品質：評審模型會對資料集中的答案評分，而閘門檢查的是及格率，不是「全部顯示綠色」。 |
| 沒有程式碼提交時會有甚麼變化 | 幾乎沒有：依賴項已鎖定。 | 模型部署 (版本會退役、配額會變動)，工具端點和向量儲存庫內容也會改變。同一個程式碼提交下星期的行為可能不同，因此也要定期執行檢查 ([第 12 課](../lesson-12-production-monitoring/README.md)). |
| 部署與發佈 | 部署就是發佈。 | `azd deploy` 會建立新的不可變代理程式 <strong>版本</strong>. 除非指定版本，否則代理程式端點會提供最新版本。發佈是路由變更，因此要先為正式環境固定版本。 |
| 回復 | 重新部署舊建置。 | 將端點指向較舊版本。版本會一直保留，直至你刪除為止，而且版本號碼不會重用。 |
| 身分識別 | 一個部署身分識別。 | 流水線身分識別負責部署。每個代理程式自己的身分識別則在執行時呼叫模型和工具。只授予各身分識別所需的角色。 |
| 環境 | 通常是一個應用程式配合多個插槽。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘數。 | 也包括模型 Token。本課重播中的五列評估使用了約 10,000 至 12,000 個評審 Token，耗時約一分鐘。 |

## 本課內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置和測試、部署至預備環境、進行冒煙測試，然後在取得批准後推廣至正式環境。 |
| `workflows/evaluate-agent.yml` | 拉取要求閘門：所有人都會執行離線檢查，同一存放庫的拉取要求則會執行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程的冒煙測試工作流程相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 根據允許清單建立證據成品，因此代理程式的答案絕不會離開該次執行。 |
| `rollback.md` | 回復作業手冊。 |

工作流程存放在此資料夾，而非 `.github/workflows/`，因此不會在課程存放庫中執行。將它們複製到你自己的存放庫即可使用 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

## 流水線概覽

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 閘門 | 位置 | 在以下情況停止流水線 |
| --- | --- | --- |
| 單元測試 | `build-test`, `offline-checks` | 任何代理程式測試失敗，或代理程式沒有測試。 |
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有問題。不需要登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或超出其職責範圍。 |
| 評估及格率 | `live-eval` | 少於 80% 的資料列通過。 |
| 環境批准 | `evaluation`, `production` | 必要審核者尚未批准。 |
| 所提供版本檢查 | `promote-production` | 端點提供的並非剛剛推廣的版本。 |

## 步驟 1：在你的電腦上執行檢查

執行 `build-test` 工作所執行的內容，避免流水線失敗時令你措手不及。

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

然後執行離線專案檢查。這不需要登入：預留位置值會代替 Foundry 專案。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

如果至少有一項檢查通過而沒有任何失敗，指令會以 0 結束；若任何檢查失敗，則以 1 結束；若所有檢查都已略過，則以 2 結束。 `azd env new` 會將新環境設為預設環境，因此完成後請刪除 `.azure/offline` 資料夾並執行 `azd env select <your-environment>` 以返回你自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 與課程冒煙測試工作流程所用檔案的格式相同。每個案例都會向代理程式的 Responses 端點傳送提示，並檢查回覆：

| 斷言 | 含義 |
| --- | --- |
| `status` | HTTP 狀態必須符合指定值。 |
| `contains_any` | 必須出現其中至少一個詞語。 |
| `contains_all` | 必須出現所有詞語。 |
| `contains_none` | 不得出現任何詞語。 |

比對時不區分大小寫，因此代理程式改用其他措辭回答也能通過。 `save_response_id_as` 以及 `use_previous_response_id` 會串連兩輪對話，這正是 `threading-turn-2` 用來檢查代理程式是否記得你說過的內容。

冒煙測試案例應保持精簡、低成本。它們用來證明代理程式正在運作且沒有偏離範圍；評估則用來評判品質。

流水線會使用以下項目執行這些案例： `JFolberth/ai-smoketest` Action。你可以在手提電腦上執行相同的執行程式指令碼，並固定使用相同的提交。先部署代理程式，並讀取它所建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

該 `show` 輸出包含 ID，因此只讀取你需要的欄位： `name`, `version` 和 `status`.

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

將 `--agent-version 1` 替換為回報的版本 `show` 。如要測試端點目前提供的版本，請省略該旗標。將 `FOUNDRY_PROJECT_ENDPOINT` 設為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後刪除 `smoke-tests.py` 。這是下載的副本，並非本課的一部分。

## 步驟 3：讓 GitHub 無須密碼即可登入 Azure

OpenID Connect (OIDC) 讓工作流程以短效 GitHub Token 換取 Azure Token。你無須儲存密碼。Azure 會信任一項 <strong>聯合憑證</strong> ，其中說明：來自此存放庫且具有此主體的 Token 可以代表此應用程式執行動作。該 `azure/login` Action 會進行交換。 `azd config set auth.useAzCliAuth true` 然後會令 azd 重用該 Azure CLI 工作階段。

你可以透過兩種方式建立身分識別：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需操作 | 一個互動式指令。 | 步驟較多。 |
| 角色 | 預設會授予 Contributor 和 User Access Administrator。 `--principal-role` 會變更角色。 | 你需要授予 Learn 列出的角色： **Foundry User** 和 **Contributor** （範圍為 Foundry 專案）。 |
| 聯合憑證 | 只適用於分支和拉取要求主體。 | 為你使用的每個主體建立一項，包括環境。 |
| 變數 | 會寫入存放庫變數。 | 由你自行寫入。 |
| 適用情況 | 在沙盒訂用帳戶中學習。 | 共用和正式環境訂用帳戶。 |

### 此指令 `azd pipeline config` 會執行

`azd pipeline config` 互動操作。即使 azd 在 CI 中自行啟用免提示模式，它也無法在 `--no-prompt`下執行。由於它會變更你的租用戶，本課 <strong>並未</strong> 執行此指令。以下說明來自指令說明及 azd 1.40.2 原始碼。

```bash
azd pipeline config
```

此指令會：

1. 建立或重用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 為其指派角色。預設會在你的訂用帳戶上授予 Contributor 和 User Access Administrator，權限遠超部署流水線所需。
3. 新增使用以下簽發者的聯合憑證： `https://token.actions.githubusercontent.com` 以及以下對象： `api://AzureADTokenExchange`。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 設定存放庫 <strong>變數</strong>, 而非密碼： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 和 `AZURE_CLIENT_ID`。這些 ID 並非憑證。密碼只會來自 `pipeline.secrets` 中的 `azure.yaml`.
5. 新增入門用 `.github/workflows/azure-dev.yml` （如果你的存放庫尚未有此檔案）。它沒有固定版本，並設有頂層 `id-token: write`，因此請改用本課的範本。

它確實 <strong>不會</strong> 為 GitHub 環境建立聯合憑證。如果你使用較舊版本的 azd，而 Bicep 或 Terraform 參數包含引號、反斜線或換行，請升級至 azd 1.40.2 後再次執行，因為該版本變更了這些值的儲存方式 (請參閱 [來源](#sources)).

請勿使用 `--auth-type client-credentials` 來執行此管道。它會建立長期有效的密碼，而這正是 OIDC 要避免的情況。

### 新增環境憑證

宣告 `environment:` 的工作會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境都各自需要一個聯合憑證：

| 工作 | 環境 | 主體 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

將此內容儲存為 `credential-production.json`，然後使用另外兩個環境各自的名稱和主體重複此步驟。本課程沒有執行這個步驟：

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

然後授予該身分 Learn 列出的角色，以便部署程式碼： **Foundry 使用者** 及 <strong>參與者</strong>, 並將指派範圍限定為目標 Foundry 專案，而不是訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。請使用獨立的 Foundry 專案，並最好為正式環境使用獨立身分。

## 步驟 4：建立環境和變數

在以下位置建立環境： <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護措施 |
| --- | --- | --- |
| `evaluation` | 提取要求的即時評估 | 必要審核者。同一儲存庫的提取要求可以編輯工作流程檔案，因此這項核准措施可防止未經審核的程式碼存取 Azure。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 升級至正式環境 | 必要審核者 (最多六位), <strong>防止自行審核</strong>, 部署分支： `main` 僅限。 |

工作中的 `environment:` 會決定它讀取哪個環境的變數和密碼，而環境密碼只有在核准通過後才會傳送至工作。這就是範本會從各個環境讀取 Foundry 值的原因。唯一例外是 `AGENT_EVAL_ENABLED`： `live-eval` 工作的 `if:` 會在得知其環境之前評估，因此該切換設定必須是 <strong>儲存庫</strong> 變數。

將以下變數新增至 <strong>每個</strong> 環境，並填入該環境自己的值。請使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租用戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 存放 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案所在的區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式會搜尋的向量儲存區。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

然後啟用即時評估。在設定這個儲存庫變數之前，即時評估會保持關閉：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 密碼還是變數？

| 值 | 儲存為 | 原因 |
| --- | --- | --- |
| 用戶端、租用戶和訂用帳戶識別碼 | 變數 (如果組織較偏好，也可以使用環境密碼) | 它們用來識別身分，並非憑證：誰可以登入取決於聯合憑證的主體。範本會讀取 `secrets.X || vars.X`，因此兩種方式都可行。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密碼 | 不要存放。 | OIDC 可免除這些項目。如果你新增了任何一項，請將它存為環境密碼，並且絕不要輸出。 |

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

推送前請修改以下內容：

| 位置 | 修改內容 |
| --- | --- |
| `env:` 每個檔案頂部的 | `AGENT_DIR`, `SERVICE` (中的服務名稱 `azure.yaml`), `SMOKE_CASES`以及固定的版本。 |
| `paths:` 篩選 | 篩選器無法讀取 `env`，因此也要修改這些路徑常值。 |
| `PASS_RATE`, `MAX_ROWS` | 中的閘門門檻和資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的資料集。 |

範本中的每個動作都固定至完整的提交 SHA，並在結尾註解中標示版本。請自行檢查每個固定版本。以下指令會列印標籤所指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 於 `v7.0.1` 它會列印 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送至 `main` 且變更代理程式、冒煙測試案例或工作流程時執行，也可按需執行。頂層的 `permissions` 皆為空。每個工作只要求所需的權限，而且只有兩個部署工作會取得 `id-token: write`.

### 建置和測試

`build-test` 不會存取 Azure。它會安裝代理程式的相依項目並執行單元測試 (而且沒有測試時會失敗，因為沒有測試的管道無法作為閘門)，並驗證 `smoke-cases.json` 使用 `jq`，然後使用預留位置值執行 `azd ai agent doctor --local-only` 。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中逐一執行 (`cancel-in-progress: false`，因此較新的執行會等待，不會在部署完成前中斷部署)。它會使用 OIDC 登入，然後：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會為代理程式的 `azure.yaml` 設定所有必要值：租用戶、專案端點和識別碼、模型部署，以及向量儲存區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 之下的檔案，並只列印版本和狀態。狀態必須是 `active`。然後，冒煙測試案例會針對完全相同的版本執行。

部署前，工作流程會確保 `azure.yaml` 已列於代理程式的 `.agentignore`中。azd 會將 `azure.yaml` 與程式碼一併封裝，除非你將其排除；而正式環境工作會在執行器的工作區中編輯 `azure.yaml` 。若不排除，路由變更會改變套件並建立新版本。

### 升級至正式環境

`promote-production` 會等待審核者核准。審核者可能在推送數小時後才核准，因此工作會先進行檢查：如果 `main` 比本次執行所建置的版本更新，就會停止。請改為核准較新的執行。然後：

1. **找出正式環境目前提供的版本.** 全新的執行器沒有該代理程式的 azd 狀態，因此工作會詢問 Foundry REST API 端點目前提供哪個版本。404 表示這是首次發佈。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`中套用選取器。因此，工作會將目前版本的 100% 規則寫入 `azure.yaml`，然後執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。此步驟不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供已固定的版本。
4. <strong>對候選版本執行冒煙測試</strong> 使用固定版本的工作階段。固定版本的工作階段會在運算執行期間保持使用候選版本。閒置逾時後 (預設為 15 分鐘) 工作階段會恢復使用端點的版本。
5. **升級.** 為候選版本寫入 100% 規則，然後再次執行 `endpoint update` 。
6. **驗證.** 不帶工作階段的新要求必須由已升級的版本提供回應。回應會在 `agent_reference.version`.
7. **中回報版本。**, 再次以用戶端實際使用的方式執行冒煙測試
8. **失敗時還原.** 如果升級後任何步驟失敗，工作會再次固定至先前的版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三個細節很重要，而且本課程的重播都觀察到這些情況：

- 選取器是常值。azd 不會展開 `${VAR}` 中的內容 `agentEndpoint`，因此工作會在執行器的工作區中編輯檔案。這項修改絕不會提交。
- 選取器只接受一條 100% 規則。雙規則分流會以 HTTP 400 遭拒，因此範本會將所有流量導向單一版本。
- 首次發佈無法設閘門。沒有可固定的版本，而預設選取器會提供最新版本。核准程序和預備環境的冒煙測試仍會提供保護。

## 步驟 6：以評估結果作為提取要求的閘門

`evaluate-agent.yml` 有兩個工作。

**`offline-checks`** 會針對每個提取要求執行，包括來自分支的提取要求。它會執行代理程式的測試、驗證冒煙測試案例、確認評估定義包含一個代理程式目標和至少一個評估器，並在資料集為空、某一列缺少 `query`，或超過 `MAX_ROWS` 列時失敗。它不會消耗任何權杖。

**`live-eval`** 只有在以下條件全部成立時才會執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`，提取要求來自同一個儲存庫、不是草稿，而且作者不是 Dependabot。來自分支和 Dependabot 的提取要求不會取得密碼或 OIDC 權杖，因此永遠不會進入此工作。此工作會：

1. 將提取要求中的程式碼部署為名為 <strong>的臨時代理程式</strong> ，方法是在執行器的 `<agent>-pr<number>-<run id>`副本中為服務指定新名稱。每個提取要求都會測試自己的程式碼，絕不會影響真正的代理程式。 `azure.yaml`。
2. 對臨時代理程式執行冒煙測試。在評估消耗評審權杖前，五個低成本要求會確認部署正常運作。
3. 以執行專屬的唯一名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建立 <strong>證據</strong> 構件，使用 `evals/evidence.jq`將摘要表格寫入工作，並在閘門失敗時讓檢查失敗。
5. 無論成功、失敗或取消，都會刪除評估和臨時代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會以通過的資料列數除以資料列總數。失敗、錯誤和略過的資料列都會計入，因此一列發生故障對執行結果的影響，與一個答案錯誤相同。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，會為每個答案評分 1 至 5 分。當資料列的分數達到評估器的門檻時便算通過；除非你設定 `initializationParameters.threshold`，否則門檻為 3。重播確認會採用每個評估器各自設定的門檻。評審模型來自 `MODEL_DEPLOYMENT`，因此執行時不需要其他部署。

重播時有兩個細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應方式會傳送 `sample.output_items`，而代理程式呼叫託管 MCP 工具的資料列會因此出錯。錯誤的資料列會降低通過率。
- **首次執行請使用評估名稱，而非其識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新執行器的 `create` 一律會建立新的評估群組，因此每次執行都會有自己的名稱並將其刪除。

### 結束代碼

Learn 表示，命令在品質未達標及操作失敗時都會以 1 結束。重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2，在品質未達標時以 **2** 結束，在操作錯誤時以 **1** 結束。工作流程會將任何非零結束代碼視為失敗，因此不依賴兩者的差異。你自己的指令碼也應該如此處理。

### 證據包含的內容

原始匯出檔包含代理程式的完整回答、報告連結和使用者名稱，因此工作流程絕不會上載它。 `evals/evidence.jq` 只會複製允許清單中的項目：閘門設定、執行狀態和計數、token 用量，以及每一列的查詢、代理程式版本、評估器、分數、閾值、標籤和截短至 300 個字元的評審理由。理由可能會引用回答中的幾個字，因此請將此成品視為敏感資料。它會保留 14 日。原始檔案會在清理步驟中刪除。

### 自行執行閘門

在信任 CI 之前，先對已部署的代理程式執行閘門。 `evals/azure.eval.yaml` 目標 `dev-onboarding`.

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

將 `<run-id>` 的 `run start` 輸出中的閘門結束代碼傳遞給 `--arg gate_exit`. `export.json` 包含完整回答和報告連結，因此已加入 git 忽略清單。完成後請將它刪除。在 PowerShell 上，請將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta)

Learn 亦有介紹 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會以代理程式 ID 作為 `name:version`。它目前是 **Beta**, 它是會變動的標籤，而且本教學並未執行它。如果你要採用，請像此處的其他 action 一樣，將它固定至已審查的提交。

### 關於 Evals API 的說明

OpenAI Python SDK 會顯示通知，指 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日停止服務。本教學的評估執行在 2026 年 12 月 10 日仍然成功，而當日查閱的 Learn 頁面中， `azd ai eval` 和 GitHub Action 均沒有提及棄用一事。本教學使用 `azd ai eval`，這是 Learn 為管線記錄的做法。在採用之前，請重新查閱 [來源](#sources) 中的 Learn 頁面，並留意有否變更。

## 分支保護

在 `main` 中保護 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 要求合併前先提交提取要求，並要求 Code Owners 批准。加入 `CODEOWNERS` 的項目 `.github/workflows/` 讓負責管線的人員必須審查工作流程的變更。
- 要求狀態檢查 <strong>離線檢查</strong> 和 <strong>評估提取要求中的代理程式</strong>.
- 要求合併前分支必須保持最新。
- 禁止強制推送和刪除。

如果必須通過的工作 <strong>遭略過</strong> 會顯示為 `Success` ，而且不會阻止合併。這就是分叉提取要求、草稿提取要求和未設定的 `AGENT_EVAL_ENABLED` 可以通過即時閘門的原因。對於分叉提交，請先審查變更，然後將分支推送至你的存放庫，讓提取要求來自同一個存放庫並執行閘門。請將缺少 `AGENT_EVAL_ENABLED` 視為閘門已關閉，而非已通過。

## 成本控制

| 措施 | 範本如何運用 |
| --- | --- |
| 路徑篩選器 | 只有代理程式、評估、冒煙測試案例或工作流程檔案有變更時，兩個工作流程才會執行。 |
| 並行 | 評估會取消同一提取要求的舊執行。部署工作則會排隊，因此部署不會在中途被截斷。 |
| 略過規則 | 草稿提取要求、分叉提取要求和 Dependabot 提取要求均不會啟動即時工作。 |
| 開關 | 即時工作會保持關閉，直到 `AGENT_EVAL_ENABLED` 為 `true`. |
| 資料列上限 | `MAX_ROWS` (25) 會在花費任何 token 之前，令離線工作失敗。 |
| 小型資料集 | 一個五列的評估使用了約 10,000 至 12,000 個評審 token，並耗時 50 至 75 秒。 |

評審呼叫會計入部署的每分鐘 token 配額，因此兩個提取要求同時進行評估時，小型部署可能會出現 HTTP 429。如果發生這種情況，請使用專供 CI 使用的獨立部署。如果 runner 在清理步驟前終止，暫存代理程式和評估便會遺留。請不時清理遺留項目：代理程式名稱為 `<agent>-pr<number>-<run id>`，評估名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它讀取的資料集：重播本教學的命令後，名稱為 `eval-data-<timestamp>` 而且符合 `evals/dataset.jsonl` 的資料集仍留在專案中，因此也要清理它們 (請參閱 [清理](#clean-up))。不要定期重新執行提取要求閘門。對正式環境進行持續評估是 [第 12 課](../lesson-12-production-monitoring/README.md).

## 復原

`rollback.md` 是操作手冊。簡單來說：復原是路由變更，而非重新部署。使用 `azd ai agent endpoint update`將端點固定至最後一個正常版本，然後確認目前回應的是哪個版本。不要急於刪除有問題的版本。Learn 明確指出，刪除並不等於復原。

## 強化管線

| 做法 | 原因 |
| --- | --- |
| 將每個 action 固定至完整提交 SHA，並在尾隨註解中標明版本 | 標籤會變動。遭入侵的標籤會以你的權限在管線中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方的程式碼片段。它會一併更新 SHA 和註解。 |
| 啟用存放庫政策，要求 actions 使用完整長度的提交 SHA | 如此一來，平台會拒絕未固定版本的 action，而不是依賴審查。 |
| `permissions: {}` 放在最頂部，然後每個工作 | 工作只會取得它明確要求的項目。 `id-token: write` 只會出現在需要登入 Azure 的工作中。 |
| `persist-credentials: false` 套用於 checkout | 工作的 token 不會留在已簽出的存放庫中。 |
| 切勿使用 `pull_request_target` 處理提取要求中的程式碼 | 它會以機密資料執行。這些範本使用 `pull_request`. |
| 切勿將 `${{ github.event.* }}` 文字放入 `run:` | 不受信任的標題和分支名稱會變成 shell 程式碼。請透過 `env:`. |
| 不要輸出 `azd env get-values` 或原始 `azd ai agent show` 輸出 | 它們包含 ID 和端點。只輸出你需要的兩個欄位。 |
| 不要在步驟 `env:` 區塊中放入 ID，因為你無法隱藏這些區塊 | GitHub 會在記錄頂部列印步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID `.github/workflows/` 的變更須經 Code Owners 審查 | 同一存放庫中的提取要求可以編輯取得 Azure 存取權的工作流程。 `evaluation` 環境的核准機制是第二道控制。 |

Dependabot 只會讀取位於 `.github/workflows/`之下的工作流程，因此請先複製範本。將此內容儲存為 `.github/dependabot.yml`:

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
| `azure/login` 執行失敗並顯示 `AADSTS70021`，找不到相符的聯合身分記錄 | 工作的 OIDC 主體沒有聯合認證。使用 `environment:` 的工作會採用環境主體，而 `azd pipeline config` 不會建立這些認證。 | 新增一個認證至 `repo:<owner>/<repo>:environment:<name>` ([第 3 步](#add-the-environment-credentials)). |
| `azure/login` 無法取得 ID token | 工作缺少 `id-token: write`. | 只將該權限新增至該工作。 |
| `azd deploy` 或 `azd ai agent delete` 執行失敗並出現授權錯誤 (通常是 HTTP 403) | 該身分在專案上缺少 Foundry User 或 Contributor 角色。 | 在專案範圍指派這兩個角色。 |
| `azd ai agent show` 在全新的 azd 環境中執行失敗 | `show` 會讀取由 `azd deploy` 寫入 azd 環境的值，而全新的 runner 尚未有這些值。 | 在同一工作中，於 `show` 之後執行 `azd deploy` 。 `azd ai agent endpoint show` 可在全新環境中運作。 |
| `azd ai agent doctor` (沒有 `--local-only`) 在以下情況執行失敗 <strong>託管代理程式已啟用</strong> | 代理程式尚未部署至該專案。 | 執行 `azd deploy`。管線只會在部署前使用 `--local-only` 。 |
| 「如果有較新的提交已加入，便停止」 | 你核准或重新執行了較舊的執行。 | 請核准最新一次的執行。復原是重新固定版本，而非重新執行 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 中失敗 | 可能是真正的回歸問題，也可能只是措辭有所變動。 ([請在工作記錄中查看回覆，並在你的電腦上執行相同案例](#step-2-replay-the-smoke-cases))第 2 步 |
| ，然後修正指示或放寬比對用詞。 `errored` 評估有 | 列 | 預設回應對應方式會在工具呼叫資料列上出錯。 `response` 將 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 對應至 | 。 `--path`. | 第一次執行需要評估名稱和 |
| 請像工作流程一樣傳入名稱。 | 閘門步驟以 2 結束 (品質未達標 [請參閱](#exit-codes)). | 結束代碼 |
| `azd ai eval` 。請閱讀工作摘要表格，然後修正代理程式或閾值。 | `delete` 警告無法讀取擴充功能狀態 | 在 azd 專案以外的位置執行。這個警告無關緊要。 |
| 請忽略。確認評估已刪除。 | 評估遇到 HTTP 429 | 評審部署的配額已用盡。 |
| 「No tests/test_*.py」錯誤 | 代理程式沒有單元測試。 | 新增測試。沒有測試的管線甚麼也無法把關。 |
| 有遺留代理程式，名稱為 `<agent>-pr<number>-<run id>` | 清理步驟沒有執行。 | 請在 Foundry 入口網站中刪除它們。 |

## 清理

如果你為了練習而建立了真正的管線，請移除你建立的項目：

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

第一個命令會刪除代理程式，而 `dev-onboarding` 服務（位於 `azure.yaml` 中描述）會連同其所有版本一併刪除。請在代理程式資料夾中執行：azd 會在 `azure.yaml`中查找服務名稱，因此代理程式名稱與服務名稱不同時會被拒絕。加入 `--version <number>` 以刪除單一版本。 `azd ai eval delete` 會移除評估及其執行記錄，但不會移除它讀取的資料集。名稱為 `eval-data-<timestamp>` 且資料列符合 `evals/dataset.jsonl` 的資料集會留在專案中，因此也要列出並刪除它們。資料集命令來自獨立的 Beta `azure.ai.dataset` 擴充功能，而 [第 9 課](../lesson-9-agent-optimizer/README.md#clean-up) 會說明如何安裝擴充功能、使用相關命令，以及為何在按前綴刪除資料集前要先檢查其資料列。然後刪除位於 <strong>設定</strong> > <strong>環境</strong> 中的環境 `AGENT_EVAL_ENABLED` 變數，並移除複製過來的工作流程。刪除應用程式註冊後，其聯合認證也會一併移除。

## 驗證項目

於 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 和 `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

<strong>在即時環境執行</strong> 時，使用開發人員身分手動執行工作流程中的命令，並以一次性 Microsoft Foundry 專案進行測試：

- 將第 4 課的 `azure.yaml` 採用至暫存資料夾，並執行 `azd ai agent init --template`，然後 `azd deploy --no-prompt`.
- 五個冒煙測試案例 (5 個全部通過)，透過 [第 2 步](#step-2-replay-the-smoke-cases) 中的 runner 指令碼執行，也以一般要求方式在 [`rollback.md`](rollback.md)中執行；分別使用 bash 和 PowerShell。
- 將端點固定至某個版本、部署新版本、提升該版本、透過 `agent_reference.version`確認目前服務的版本、復原，以及 `azd ai agent delete --version`.
- 評估閘門： `.agentignore` 的變更：使用第 4 課本身的 `.agentignore`, `azd package` 會將 `azure.yaml` 放入程式碼套件中。不包括 `azure.yaml` 時，變更版本選擇器並再次執行 `azd deploy --no-prompt` 並沒有建立新版本。
- 。 `create`, `run start`, `run show --wait --fail-on`, `run output export`，以及 `delete`，包括證據篩選器、每個評估器的閾值和結束代碼。
- 每個提取要求建立暫存代理程式並在完成後清理的流程。
- `azd ai agent doctor --local-only` (7 個通過、0 個失敗、8 個略過).

**已離線檢查:** `tests/test_agent_cicd.py` 可剖析兩個工作流程，並檢查固定版本、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選器，以及此 README 中的命令和旗標。 `actionlint` 1.7.12 與 ShellCheck 均未回報任何範本問題。

**未執行:**

- GitHub 託管工作流程的執行，因此未測試環境核准、從執行器使用 OIDC 登入、作業等待核准時的並行行為，以及構件上載。
- `azd pipeline config` 和 `az ad app federated-credential create`。其說明來自說明文字和 azd 原始碼。
- 該 `microsoft/ai-agent-evals` 動作。
- 所需的最少 Azure 角色。重播使用了開發人員身分。
- 刪除代理程式是否也會移除其 Entra 代理程式身分。
- 分開的預備和正式環境專案。重播在兩個階段使用了同一個專案。

## 資料來源

- [設定 CI/使用 Azure Developer CLI 為託管代理程式設定 CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽)
- [設定 CI/為託管代理程式設定 CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽)
- [Microsoft Foundry 評估擴充功能概覽](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將託管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 透過 GitHub Actions 向 Azure 進行驗證](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 對 CI 的支援/CD 管線](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [關於使用 OpenID Connect 強化安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 保持 Actions 更新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制作業執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 發佈後監察代理程式： [課程 12：正式環境監察](../lesson-12-production-monitoring/README.md).
- 在下一次發佈前，根據追蹤記錄改善代理程式： [課程 9：代理程式最佳化工具](../lesson-9-agent-optimizer/README.md).
- 對代理程式執行排程工作： [課程 10：例行程序](../lesson-10-routines/README.md).
- 為代理程式提供記憶和技能： [課程 14：記憶和技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->