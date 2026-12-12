# 第 13 課：透過 CI/／CD 發佈代理程式

在第 4 和第 5 課中，你手動部署了 Developer Onboarding 代理程式，使用的是 `azd deploy`。這適用於首次發佈，但第十次就不行：沒有人記得目前使用的是哪個版本，沒有人重新執行檢查，而提示變更出錯時，還沒有人看過就已經影響使用者。

本課會為同一個代理程式建立一套流程。每個提取要求都會經過評估。每次合併都會建置、測試、部署至暫存環境、執行冒煙測試，並只會在有人核准後才推送至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在手提電腦上重播的冒煙測試檔案、一個小型評估，以及一份回復操作手冊。

> **狀態:** 截至 2026 年 12 月 10 日已核實。 `azd ai eval` 命令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 和 `microsoft/ai-agent-evals` GitHub Action 均屬 **Beta 版**, 而 Learn CI/CD 指引中有部分註明為 **(預覽)**. 命令和輸出可能會變更。Learn 網頁列於 [來源](#sources).

> **已驗證項目:** 中的離線測試，以及 `tests/test_agent_cicd.py` 和 `actionlint` 均會檢查這兩個工作流程範本。工作流程執行的命令已使用 azd 1.40.2，手動在一個臨時 Microsoft Foundry 專案上重播。 `azure.ai.agents` 1.3.1. **沒有執行 GitHub 託管工作流程，亦沒有執行 `azd pipeline config` 。.** 完整清單載於 [已驗證項目](#what-is-validated).

## 學習目標

完成本課後，你將能夠：

- 解釋發佈代理程式與發佈一般應用程式有何不同。
- 設定 GitHub 至 Azure 的無密碼登入 (OIDC)，並清楚了解它會 `azd pipeline config` 建立甚麼。
- 根據評估通過率，使用 `azd ai eval`.
- 為提取要求設定閘門；部署至暫存環境、執行冒煙測試，並在核准後推送至正式環境，不會將流量導向未經測試的版本。
- 將端點指向已知正常的版本，以執行回復。
- 控制流程成本、確保分支提取要求安全，並強化供應鏈攻擊防護。

## 先決條件

| 你需要 | 原因 |
| --- | --- |
| 已至少部署一次的第 4 課託管代理程式 | 流程會部署 `lesson-4-agentdeployment/hosted-agent`. |
| [第 3 課](../lesson-3-agent-evals/README.md) (評估) | 閘門會重用由評審評分的評估器概念。 |
| 你有管理權限的 GitHub 存放庫，並設有環境 | 環境會存放核准設定和各階段的變數。GitHub Free 方案只為公開存放庫提供環境功能。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本會固定使用 1.40.2。 |
| 此 `azure.ai.agents` 擴充功能 (1.3.1) | 請使用以下命令安裝： `azd extension install azure.ai.agents --version 1.3.1`. |
| 此 `azure.ai.evaluations` 擴充功能 (**Beta 版**, 1.0.0-beta.2) | 請使用以下命令安裝： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。此 `microsoft.foundry` 擴充功能套件不包含它，因此請另外安裝。 |
| Python 3.13 | 第 4 課代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用來設定變數和驗證 Action 固定版本。 |
| `jq` 以及 `yq` (可選) | 在你的電腦上重播工作流程步驟。範本會使用 GitHub 託管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，以及在 Foundry 專案上指派角色的權限 | OIDC 需要為流程建立身分識別。如你無法自行設定，請向管理員求助。 |

範本會從 `MODEL_DEPLOYMENT` 變數讀取模型部署名稱，而課程使用 `gpt-5.1` 作為聊天模型和評估評審模型。模型會按已公布的時間表退役，因此在選擇要長期執行的流程所用部署之前，請先查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式發佈與應用程式發佈有何不同

代理程式流程與其他流程一樣，包含建置、測試、部署和發佈等階段。不同之處在於每個階段可以作出甚麼保證。

| 考量因素 | 一般應用程式流程 | 代理程式流程 |
| --- | --- | --- |
| 測試通過代表甚麼 | 相同輸入、相同輸出。你會斷言兩者相等。 | 相同提示每次都會得到不同措辭的回覆。 <strong>冒煙測試案例</strong> 使用寬鬆、不區分大小寫的子字串斷言，確認代理程式正常運作且沒有超出範圍。 <strong>評估</strong> 會為品質評分：評審模型會根據資料集為答案評分，而閘門依據的是通過率，不是「全部顯示綠色」。 |
| 沒有提交變更時會有甚麼改變 | 幾乎沒有：相依項目已鎖定。 | 模型部署 (版本會退役、配額會變動)，工具端點和向量儲存庫內容也會改變。同一個提交下星期可能會有不同表現，因此亦要定期執行檢查 ([第 12 課](../lesson-12-production-monitoring/README.md)). |
| 部署與發佈 | 部署就是發佈。 | `azd deploy` 會建立新的不可變代理程式 <strong>版本</strong>. 除非固定指定版本，否則代理程式端點會提供最新版本。發佈是路由變更，因此要先固定正式環境所用版本。 |
| 回復 | 重新部署舊版建置。 | 將端點指向較舊的版本。版本會一直保留，直至你刪除為止，而且版本編號不會重用。 |
| 身分識別 | 一個部署身分識別。 | 流程身分識別負責部署。每個代理程式本身的身分識別會在執行時呼叫模型和工具。只授予各身分識別所需的角色。 |
| 環境 | 通常是一個應用程式配合多個插槽。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘數。 | 亦包括模型 token。本課重播中的五列評估使用了約 10,000 至 12,000 個評審 token，耗時約一分鐘。 |

## 本課內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置和測試、部署至暫存環境、執行冒煙測試，然後在核准後推送至正式環境。 |
| `workflows/evaluate-agent.yml` | 提取要求閘門：所有人均執行離線檢查；同一存放庫的提取要求則執行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程冒煙測試工作流程所用格式相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 根據允許清單建立證據成品，因此代理程式答案不會離開該次執行。 |
| `rollback.md` | 回復操作手冊。 |

工作流程位於此資料夾，而不是 `.github/workflows/`，因此不會在課程存放庫中執行。若要使用，請複製到自己的存放庫 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

## 流程概覽

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 閘門 | 位置 | 下列情況會令流程停止： |
| --- | --- | --- |
| 單元測試 | `build-test`, `offline-checks` | 任何代理程式測試失敗，或代理程式沒有測試。 |
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有問題。不需要登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或超出其角色範圍。 |
| 評估通過率 | `live-eval` | 通過的資料列少於 80%。 |
| 環境核准 | `evaluation`, `production` | 尚未有必要的審核者核准。 |
| 已提供版本檢查 | `promote-production` | 端點沒有提供剛推送的版本。 |

## 步驟 1：在你的電腦上執行檢查

執行 `build-test` 工作所執行的內容，避免流程失敗時令你措手不及。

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

然後執行離線專案檢查。它不需要登入：系統會以預留位置值代替 Foundry 專案。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

只要至少有一項檢查通過且沒有任何檢查失敗，命令便會以 0 結束；任何檢查失敗則以 1 結束；所有檢查都略過則以 2 結束。 `azd env new` 會將新環境設為預設環境，因此完成後請刪除 `.azure/offline` 資料夾，並執行 `azd env select <your-environment>` 以切換回你自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 的格式與課程冒煙測試工作流程所用檔案相同。每個案例都會向代理程式的 Responses 端點提交提示，並檢查回覆：

| 斷言 | 意思 |
| --- | --- |
| `status` | HTTP 狀態必須相符。 |
| `contains_any` | 必須出現至少一個詞語。 |
| `contains_all` | 必須出現每個詞語。 |
| `contains_none` | 不得出現任何指定詞語。 |

比對時不區分大小寫，因此代理程式以不同措辭回答也可以通過。 `save_response_id_as` 而且 `use_previous_response_id` 會串連兩個回合，這就是 `threading-turn-2` 用來確認代理程式記得你說過甚麼的方法。

冒煙測試案例要精簡且成本低。它們用來證明代理程式正常運作且沒有超出範圍；評估則負責評審品質。

流程會使用 `JFolberth/ai-smoketest` 動作執行這些案例。你可以在手提電腦上使用固定至相同提交的同一個執行程式。先部署代理程式，並讀取它建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

此 `show` 輸出包含識別碼，因此只讀取你需要的欄位： `name`, `version` 和 `status`.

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

將 `--agent-version 1` 替換為所回報的版本 `show` 。省略此旗標即可測試端點目前提供的版本。將 `FOUNDRY_PROJECT_ENDPOINT` 設為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後刪除 `smoke-tests.py` 。這是下載的副本，不屬於本課內容。

## 步驟 3：讓 GitHub 無須密碼即可登入 Azure

OpenID Connect (OIDC) 可讓工作流程以短效 GitHub token 換取 Azure token。你無須儲存密碼。Azure 會信任一個 <strong>聯合認證</strong> ，當中指定來自此存放庫、具有此主體的 token 可以代表此應用程式行事。 `azure/login` 動作會執行 token 交換。 `azd config set auth.useAzCliAuth true` 接著會讓 azd 重用該 Azure CLI 工作階段。

你可以透過兩種方式建立身分識別：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需工夫 | 一個互動式命令。 | 步驟較多。 |
| 角色 | 預設會授予訂用帳戶上的 Contributor 和 User Access Administrator。 `--principal-role` 會變更角色。 | 你要授予 Learn 列出的角色： **Foundry User** 和 **Contributor** （適用於 Foundry 專案）。 |
| 聯合認證 | 只支援分支和提取要求主體。 | 為你使用的每個主體建立一個，包括環境。 |
| 變數 | 寫入存放庫變數。 | 由你自行寫入。 |
| 適用情況 | 在沙箱訂用帳戶中學習。 | 共用和正式環境訂用帳戶。 |

### 甚麼 `azd pipeline config` 會執行

`azd pipeline config` 互動式操作。即使 azd 在 CI 中自行啟用免提示模式，也不能與 `--no-prompt`搭配執行。由於這會變更你的租用戶，本課 <strong>並</strong> 未執行此操作。以下說明來自命令說明和 azd 1.40.2 原始碼。

```bash
azd pipeline config
```

此命令會：

1. 建立或重用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 為其指派角色。預設會在你的訂用帳戶上授予 Contributor 和 User Access Administrator，權限遠超部署流程所需。
3. 新增簽發者為 `https://token.actions.githubusercontent.com` 、對象為 `api://AzureADTokenExchange`的聯合認證。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 設定存放庫 <strong>變數</strong>, （不是秘密）： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 和 `AZURE_CLIENT_ID`。這些識別碼並非憑證。秘密只會來自 `pipeline.secrets` （位於 `azure.yaml`.
5. 新增入門 `.github/workflows/azure-dev.yml` 檔案；如果你的存放庫沒有任何檔案，便會加入此檔案。它未固定版本，且含有頂層 `id-token: write`，因此請改用本課的範本。

不會 <strong>為</strong> GitHub 環境建立聯合憑證。如果你使用較舊版本的 azd，而 Bicep 或 Terraform 參數包含引號、反斜線或換行，請升級至 azd 1.40.2 後再執行一次，因為該版本改變了這些值的儲存方式 (請參閱 [來源](#sources)).

請勿使用 `--auth-type client-credentials` 於此部署流程。它會建立長期有效的密碼，而這正是 OIDC 要避免的情況。

### 新增環境憑證

宣告 `environment:` 會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境各自都需要一個聯合憑證：

| 工作 | 環境 | 主體 |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

將此內容儲存為 `credential-production.json`，然後以另外兩個環境各自的名稱和主體重複此步驟。本課程並未執行此步驟：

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

然後授予身分識別 Learn 列出的程式碼部署角色： **Foundry User** 和 **Contributor**, 並套用至目標 Foundry 專案。請將指派範圍限定為專案，而非訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。請為正式環境使用獨立的 Foundry 專案，最好也使用獨立的身分識別。

## 步驟 4：建立環境和變數

在 <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護 |
| --- | --- | --- |
| `evaluation` | 提取要求的即時評估 | 所需審核者。同一儲存庫中的提取要求可以編輯工作流程檔案，因此這項核准可防止未經審核的程式碼存取 Azure。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 升級至正式環境 | 所需審核者 (最多六位), <strong>禁止自行審核</strong>, 部署分支： `main` 僅限。 |

工作中的 `environment:` 會決定它讀取哪個環境的變數和密碼，而且只有通過核准後，環境密碼才會提供給工作。因此，範本會從各個環境讀取 Foundry 值。唯一例外是 `AGENT_EVAL_ENABLED`： `live-eval` 工作中的 `if:` 會在環境尚未確定前進行評估，因此該切換設定必須是 <strong>儲存庫</strong> 變數。

將以下變數新增至 <strong>每個</strong> 環境，並填入該環境各自的值。請使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租用戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案所在的區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式會搜尋的向量儲存區。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

然後啟用即時評估。在設定此儲存庫變數之前，這項功能會保持關閉：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 密碼還是變數？

| 值 | 儲存為 | 原因 |
| --- | --- | --- |
| 用戶端、租用戶和訂用帳戶識別碼 | 變數 (如果組織偏好，也可以使用環境密碼) | 這些識別碼用來識別身分識別，並非憑證：聯合憑證的主體會決定誰可以登入。範本會讀取 `secrets.X || vars.X`，所以兩者皆可。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密碼 | 不應儲存於任何地方。 | OIDC 可免除這些項目。如果你新增任何一項，請將其儲存為環境密碼，並且絕不要輸出。 |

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
| `env:` 每個檔案頂部的 | `AGENT_DIR`, `SERVICE` (中的服務名稱 `azure.yaml`), `SMOKE_CASES`，以及固定的版本。 |
| `paths:` 篩選器 | 篩選器無法讀取 `env`，因此也要變更字面路徑。 |
| `PASS_RATE`, `MAX_ROWS` | 中的門檻，以及資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 和你自己的資料集。 |

範本中的每個動作都固定至完整的提交 SHA，並在尾隨註解中標示版本。請自行檢查所有固定版本。此命令會輸出標籤所指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 於 `v7.0.1` 會輸出 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送至 `main` 且變更代理程式、冒煙測試案例或工作流程時執行，也會按需執行。其頂層 `permissions` 均為空。每個工作只會索取所需權限，而且只有兩個部署工作會取得 `id-token: write`.

### 建置和測試

`build-test` 不會存取 Azure。它會安裝代理程式的相依項目、執行單元測試 (，並在沒有測試時失敗，因為沒有測試的管道無法設立任何檢查關卡)，驗證 `smoke-cases.json` 使用 `jq`，然後以佔位值執行 `azd ai agent doctor --local-only` 。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中逐一執行 (`cancel-in-progress: false`，因此較新的執行會等候，不會中途截斷部署)。它會使用 OIDC 登入，然後：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會設定代理程式的 `azure.yaml` 所需的所有值：租用戶、專案端點和識別碼、模型部署，以及向量儲存區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 底下的檔案，並且只輸出版本和狀態。狀態必須是 `active`。之後會針對該確切版本執行冒煙測試案例。

部署前，工作流程會確保 `azure.yaml` 列於代理程式的 `.agentignore`中。azd 會封裝 `azure.yaml` 中的程式碼，除非你將它排除；而正式環境工作會在執行器的工作區中編輯 `azure.yaml` 。如果不排除，路由變更就會改變套件並建立新版本。

### 升級至正式環境

`promote-production` 會等候審核者。審核者可能在推送數小時後才核准，因此工作會先檢查：如果 `main` 的提交比此執行所建置的提交更新，就會停止。請改為核准較新的執行。然後：

1. **找出目前正式環境提供的版本.** 全新的執行器沒有代理程式的 azd 狀態，因此工作會詢問 Foundry REST API，查詢端點目前提供的版本。404 表示這是首次發佈。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`套用選取器。因此工作會將目前版本的 100% 規則寫入 `azure.yaml`，然後執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。這不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供已固定的版本。
4. <strong>對候選版本進行冒煙測試</strong> 透過固定版本的工作階段進行。計算資源執行期間，固定版本的工作階段會一直使用候選版本。閒置逾時後 (預設為 15 分鐘) 工作階段會改用端點的版本。
5. **升級.** 為候選版本設定 100% 規則，並再次執行 `endpoint update` 。
6. **驗證.** 不帶工作階段的新要求必須由升級後的版本提供。回應會在 `agent_reference.version`.
7. **再次進行冒煙測試，模擬用戶端的使用方式**, 不帶版本。
8. **失敗時復原.** 如果升級後任何步驟失敗，工作會再次固定至先前的版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三項細節很重要，本課程的重播也觀察到了這三項：

- 選取器是字面值。azd 不會展開 `${VAR}` 中的 `agentEndpoint`，因此工作會編輯執行器工作區中的檔案。這項編輯不會提交。
- 選取器只接受一條 100% 規則。兩條規則的分流設定會遭拒並回傳 HTTP 400，因此範本會將所有流量導向單一版本。
- 首次發佈無法設立檢查關卡。因為沒有可固定的版本，而預設選取器會提供最新版本。核准程序和預備環境的冒煙測試仍可提供保護。

## 步驟 6：以評估結果作為提取要求的檢查關卡

`evaluate-agent.yml` 包含兩個工作。

**`offline-checks`** 會在每個提取要求上執行，包括來自分支的提取要求。它會執行代理程式測試、驗證冒煙測試案例、檢查評估定義是否只有一個代理程式目標和至少一個評估器，並在資料集為空、有資料列缺少 `query`，或超過 `MAX_ROWS` 列時失敗。它不會耗用任何 token。

**`live-eval`** 只會在以下條件全部符合時執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`、提取要求來自同一個儲存庫、不是草稿，而且作者不是 Dependabot。來自分支和 Dependabot 的提取要求不會取得密碼或 OIDC 權杖，因此永遠不會執行此工作。此工作會：

1. 將提取要求中的程式碼部署為名為 <strong>的臨時代理程式</strong> ，方法是在執行器的 `<agent>-pr<number>-<run id>`副本中為服務指定新名稱。每個提取要求都會測試自己的程式碼，絕不會影響正式代理程式。 `azure.yaml`。
2. 對臨時代理程式進行冒煙測試。五個低成本要求會在評估耗用評審 token 前，確認部署正常運作。
3. 以執行專屬的名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建立 <strong>證據</strong> 構件，使用 `evals/evidence.jq`，將摘要表寫入工作，並在檢查關卡未通過時令工作失敗。
5. 無論成功、失敗或取消，都會刪除評估和臨時代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會以通過的資料列數除以資料列總數。失敗、錯誤和略過的資料列都會拉低本次執行的結果，因此一列出錯的影響與一個答案錯誤相同。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，會為每個答案評分，範圍由 1 至 5 分。當資料列的分數達到評估器的門檻時，就視為通過；除非你設定 `initializationParameters.threshold`，否則門檻為 3。重播確認每個評估器的個別門檻都會生效。評審模型來自 `MODEL_DEPLOYMENT`，因此執行不需要其他部署。

重播中有兩項細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應會傳送 `sample.output_items`，而代理程式呼叫託管 MCP 工具的資料列會因此出錯。錯誤的資料列會拉低通過率。
- **首次執行請使用評估名稱，而非其識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新的執行器中的 `create` 總會建立新的評估群組，因此每次執行都會使用自己的名稱，並在結束時將其刪除。

### 結束代碼

Learn 表示，指令在品質未達標或發生操作失敗時會以 1 結束。重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2，在品質未達標時以 **2** 結束，操作錯誤時則以 **1** 結束。工作流程會將任何非零結束代碼視為失敗，因此不會依賴兩者的差異。你自己的指令碼也應如此處理。

### 證據包含的內容

原始匯出檔包含代理程式的完整答案、報告連結和使用者名稱，因此工作流程絕不會上載它。 `evals/evidence.jq` 只會複製允許清單中的內容：閘門設定、執行狀態和數量、Token 用量，以及每一列的查詢、代理程式版本、評估器、分數、閾值、標籤和截短至 300 個字元的評審理由。理由可能會引用答案中的幾個字，因此請將此成品視為敏感資料。它會保留 14 日。原始檔案會在清理步驟中刪除。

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

取得 `<run-id>` 中的 `run start` 輸出。將閘門的結束代碼傳入 `--arg gate_exit`. `export.json` 包含完整答案和報告連結，因此已加入 git 忽略清單。完成後請刪除。在 PowerShell 中，請將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta 版)

Learn 亦介紹了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會使用代理程式 ID 作為 `name:version`。它屬於 **Beta 版**, ，而且這篇課程並未執行它。若要採用，請像此處其他 Action 一樣，固定至已審核的提交。

### 有關 Evals API 的備註

OpenAI Python SDK 會顯示通知，指出 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日關閉。這篇課程的評估執行在 2026 年 12 月 10 日仍然成功，而當日查閱的 Learn 頁面中， `azd ai eval` 和 GitHub Action 均未提及棄用一事。這篇課程使用 `azd ai eval`，這是 Learn 為管道文件記載的做法。開始使用前，請重新閱讀 [參考資料](#sources) 中的 Learn 頁面，並留意相關變更。

## 分支保護

在 `main` 中保護 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 要求合併前先提交提取要求，並要求 Code Owners 批准。新增 `CODEOWNERS` 項目至 `.github/workflows/` ，讓工作流程變更必須由管道負責人審核。
- 要求狀態檢查 <strong>離線檢查</strong> 和 <strong>評估提取要求中的代理程式</strong>.
- 要求分支在合併前保持最新。
- 封鎖強制推送和刪除。

若必須通過的工作 <strong>已跳過</strong> 會回報 `Success` ，而且不會阻止合併。這就是分叉提取要求、草稿提取要求，以及未設定 `AGENT_EVAL_ENABLED` 時仍可通過即時閘門的原因。對於分叉貢獻，請先審核變更，再將分支推送至你的儲存庫，讓提取要求來自同一個儲存庫，並執行閘門。若缺少 `AGENT_EVAL_ENABLED` ，應視為閘門已關閉，而非已通過。

## 成本控制

| 方法 | 範本的用法 |
| --- | --- |
| 路徑篩選器 | 只有在代理程式、評估、冒煙測試案例或工作流程檔案有所變更時，兩個工作流程才會執行。 |
| 並行 | 評估會取消同一提取要求的較舊執行。部署工作則會排隊，因此部署不會在途中遭到中斷。 |
| 略過規則 | 草稿提取要求、分叉提取要求和 Dependabot 提取要求均不會啟動即時工作。 |
| 開關 | 即時工作會保持關閉，直到 `AGENT_EVAL_ENABLED` 為止 `true`. |
| 資料列上限 | `MAX_ROWS` (25) 會在花費任何 Token 前令離線工作失敗。 |
| 小型資料集 | 五列評估使用了約 10,000 至 12,000 個評審 Token，並需時 50 至 75 秒。 |

評審呼叫會計入部署的每分鐘 Token 配額，因此同時評估的兩個提取要求可能會在小型部署上遇到 HTTP 429。若發生這種情況，請為 CI 使用獨立部署。如果執行器在清理步驟前停止，臨時代理程式和評估就會留在原處。請不時清理遺留項目：代理程式名稱為 `<agent>-pr<number>-<run id>`，評估名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它讀取的資料集：重放這篇課程的命令後，名稱為 `eval-data-<timestamp>` 且符合 `evals/dataset.jsonl` 的資料集仍留在專案中，因此也要清理這些資料集 (請參閱 [清理](#clean-up))。不要按排程重新執行提取要求閘門。正式環境的持續評估是 [第 12 課](../lesson-12-production-monitoring/README.md).

## 回復

`rollback.md` 是操作手冊。簡單來說：回復是路由變更，而非重新部署。使用 `azd ai agent endpoint update`將端點固定至最後一個正常版本，然後確認目前由哪個版本作出回應。不要急於刪除有問題的版本。Learn 明確指出，刪除並不等於回復。

## 強化管道

| 做法 | 原因 |
| --- | --- |
| 將每個 Action 固定至完整提交 SHA，並在結尾註解中標示版本 | 標籤會變動。遭入侵的標籤會以你的權限在管道中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方的程式碼片段。它會一併更新 SHA 和註解。 |
| 啟用儲存庫政策，要求 Action 使用完整長度的提交 SHA | 這樣平台就會拒絕未固定版本的 Action，而非依賴審核。 |
| `permissions: {}` 在頂層設定，然後在每個工作中設定 | 工作只能取得它明確要求的權限。 `id-token: write` 只會出現在需要登入 Azure 的工作中。 |
| `persist-credentials: false` 在 checkout 時設定 | 工作使用的 Token 不會留在已 checkout 的儲存庫中。 |
| 切勿使用 `pull_request_target` 執行提取要求中的程式碼 | 它會使用密碼。這些範本使用 `pull_request`. |
| 切勿將 `${{ github.event.* }}` 文字放進 `run:` | 不受信任的標題和分支名稱可能變成 Shell 程式碼。請透過 `env:`. |
| 不要輸出 `azd env get-values` 或原始的 `azd ai agent show` 輸出 | 它們包含 ID 和端點。只輸出所需的兩個欄位。 |
| 不要將 ID 放進無法隱藏的步驟 `env:` 區塊 | GitHub 會在記錄頂部列印步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID `.github/workflows/` 透過 Code Owners 審核 | 同一儲存庫中的提取要求可以修改取得 Azure 存取權的工作流程。 `evaluation` 環境的核准機制是第二道管控措施。 |

Dependabot 只會讀取 `.github/workflows/`下的工作流程，因此請先複製範本。請將此內容儲存為 `.github/dependabot.yml`:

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
| `azure/login` 失敗並顯示 `AADSTS70021`，找不到相符的聯邦身分記錄 | 工作使用的 OIDC 主體沒有聯邦認證。使用 `environment:` 的工作會使用環境主體，而 `azd pipeline config` 不會建立這類認證。 | 為 `repo:<owner>/<repo>:environment:<name>` ([步驟 3](#add-the-environment-credentials)). |
| `azure/login` 無法取得 ID Token | 工作缺少 `id-token: write`. | 只在該工作新增此權限。 |
| `azd deploy` 或 `azd ai agent delete` 失敗並出現授權錯誤 (通常是 HTTP 403) | 該身分在專案中沒有 Foundry User 或 Contributor 角色。 | 在專案範圍指派這兩個角色。 |
| `azd ai agent show` 在全新 azd 環境中失敗 | `show` 會讀取 `azd deploy` 寫入 azd 環境的值，而全新的執行器尚未有任何值。 | 在同一工作中執行 `show` 之後 `azd deploy` 。 `azd ai agent endpoint show` 可在全新環境中運作。 |
| `azd ai agent doctor` (沒有 `--local-only`) 在 <strong>託管代理程式已啟用</strong> | 代理程式尚未部署至該專案。 | 執行 `azd deploy`。管道只會在部署前使用 `--local-only` 。 |
| 「若有較新的提交已加入，則停止」 | 你批准或重新執行了較舊的執行。 | 請批准最新的執行。回復是重新固定版本，而非重新執行 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 失敗 | 可能是實際回歸問題，亦可能只是措辭有所變動。請在工作記錄中查看回覆，並在你的筆記簿電腦上執行相同案例 ([步驟 2](#step-2-replay-the-smoke-cases))，然後修正指示或放寬匹配用的詞句。 |
| 評估有 `errored` 列 | 預設回應對應方式無法處理工具呼叫資料列。 | 將 `response` 對應至 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 失敗 | 首次執行需要評估名稱和 `--path`. | 請像工作流程一樣傳入名稱。 |
| 閘門步驟以 2 結束 | 品質未達標 (請參閱 [結束代碼](#exit-codes)). | 查看工作摘要表，然後修正代理程式或閾值。 |
| `azd ai eval` 警告無法讀取擴充功能狀態 | `delete` 在 azd 專案以外執行。此警告無傷大雅。 | 可忽略。請確認評估已刪除。 |
| 評估遇到 HTTP 429 | 評審部署的配額已用盡。 | 請稍候再試、提高配額，或為 CI 使用獨立部署。 |
| 「沒有測試/測試_*.py」錯誤 | 代理程式沒有單元測試。 | 請新增測試。沒有測試的管道無法把關任何內容。 |
| 名稱為 `<agent>-pr<number>-<run id>` | 的遺留代理程式 | 清理步驟並未執行。 |

## 請在 Foundry 入口網站中刪除它們。

清理

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

如果你為練習建立了實際管道，請移除建立的項目： `dev-onboarding` 第一個命令會刪除 `azure.yaml` 服務在 `azure.yaml`中描述的代理程式及其所有版本。請在代理程式資料夾中執行：azd 會在 `--version <number>` 查找服務名稱，因此代理程式名稱若與服務名稱不同，就會遭拒。新增 `azd ai eval delete` 以刪除單一版本。 `eval-data-<timestamp>` 會移除評估及其執行項目，但不會刪除它讀取的資料集。名稱為 `evals/dataset.jsonl` 且其資料列符合你的 `azure.ai.dataset` 的資料集會保留在專案中，因此也要列出並刪除它們。資料集命令來自獨立的 Beta [擴充功能，而](../lesson-9-agent-optimizer/README.md#clean-up) 第 9 課 **會說明如何安裝、使用相關命令，以及為何在按前綴刪除資料集前要先檢查其資料列。然後在** > <strong>設定</strong> 環境 `AGENT_EVAL_ENABLED` 中刪除環境，並移除複製的工作流程。刪除應用程式註冊項目會移除其聯邦認證。

## 驗證內容

於 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 和 `azure.ai.evaluations` 1.0.0-beta.2 (**Beta 版**).

<strong>即時執行</strong> 在暫用的 Microsoft Foundry 專案中，使用開發人員身分手動執行工作流程中的命令：

- 採用第 4 課的 `azure.yaml` 至臨時資料夾，並使用 `azd ai agent init --template`，然後 `azd deploy --no-prompt`.
- 五個冒煙測試案例 (5 個全部通過)，包括透過 [步驟 2](#step-2-replay-the-smoke-cases) 中的執行器指令碼，以及在 [`rollback.md`](rollback.md)中的一般請求，並分別在 bash 和 PowerShell 中執行。
- 透過 `agent_reference.version`將端點固定至某個版本、部署新版本、升級該版本、檢查提供服務的版本、執行回復，以及 `azd ai agent delete --version`.
- 評估閘門： `.agentignore` 變更：第 4 課本身的 `.agentignore`, `azd package` 會將 `azure.yaml` 放入程式碼套件。排除 `azure.yaml` 後，變更版本選取器並再次執行 `azd deploy --no-prompt` 不會建立新版本。
- 驗證端點版本、部署新版本、升級版本、透過 `create`, `run start`, `run show --wait --fail-on`, `run output export`執行回復，並 `delete`，包括證據篩選器、每個評估器的閾值，以及結束代碼。
- 每個提取要求建立臨時代理程式並在完成後清理的流程。
- `azd ai agent doctor --local-only` (7 個通過、0 個失敗、8 個略過).

**已離線檢查:** `tests/test_agent_cicd.py` 會剖析兩個工作流程，並檢查固定版本、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選器，以及此 README 中的命令和旗標。 `actionlint` 1.7.12，ShellCheck 未對任何一個範本回報問題。

**未執行:**

- 尚未測試 GitHub 託管的工作流程執行，包括環境核准、從執行器使用 OIDC 登入、作業等待核准時的並行行為，以及構件上載。
- `azd pipeline config` 和 `az ad app federated-credential create`。其說明取自說明文字和 azd 原始碼。
- 此 `microsoft/ai-agent-evals` 動作。
- 所需的最低限度 Azure 角色。重播使用了開發人員身分。
- 刪除代理程式是否也會移除其 Entra 代理程式身分。
- 獨立的預備和生產專案。重播在兩個階段使用同一個專案。

## 資料來源

- [設定 CI/使用 Azure Developer CLI 為託管代理程式設定 CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽)
- [設定 CI/為託管代理程式設定 CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Actions 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽)
- [Microsoft Foundry 評估擴充功能概覽](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將託管代理程式升級至生產環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 從 GitHub Actions 向 Azure 驗證](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 對 CI 的支援/CD 管線](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [關於使用 OpenID Connect 強化安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 保持動作最新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制作業執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 代理程式發佈後，監察其狀況： [課程 12：生產環境監察](../lesson-12-production-monitoring/README.md).
- 在下次發佈前，根據代理程式的追蹤資料改善它： [課程 9：Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 對代理程式執行排程工作： [課程 10：例行程序](../lesson-10-routines/README.md).
- 為代理程式提供記憶和技能： [課程 14：記憶和技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->