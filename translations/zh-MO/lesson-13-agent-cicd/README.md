# 課堂 13：透過 CI/CD 發佈代理程式/CI/CD

在第 4 課和第 5 課中，你曾手動部署 Developer Onboarding 代理程式，使用 `azd deploy`。這適用於首次發佈，但第十次就不行了：沒有人記得目前上線的是哪個版本、沒有人重新執行檢查，而且錯誤的提示變更會在任何人查看前到達使用者。

本課將為同一個代理程式建立一條管線。每個提取要求都會經過評估。每次合併都會建置、測試、部署至預備環境、進行冒煙測試，並只在有人批准後才推進至正式環境。你會取得兩個可直接複製的 GitHub Actions 工作流程、一個可在手提電腦上重播的冒煙測試檔、一項小型評估，以及一份回復操作手冊。

> **狀態:** 已於 2026 年 12 月 10 日核實。 `azd ai eval` 命令 (擴充功能 `azure.ai.evaluations` 1.0.0-beta.2) 以及 `microsoft/ai-agent-evals` GitHub Action 均屬於 **Beta 版**, ，而 Learn CI/CD 指引中有關託管代理程式的部分標示為 **(預覽版)**. 命令和輸出可能會變更。Learn 頁面列於 [來源](#sources).

> **已驗證內容:** 中的離線測試 `tests/test_agent_cicd.py` 及 `actionlint` 均會檢查兩個工作流程範本。工作流程執行的命令已使用 azd 1.40.2，手動對臨時 Microsoft Foundry 專案重播；該專案採用 `azure.ai.agents` 1.3.1. **並沒有執行 GitHub 託管的工作流程，而且 `azd pipeline config` 亦未有執行.** 完整清單載於 [已驗證內容](#what-is-validated).

## 學習目標

完成本課後，你將能夠：

- 解釋交付代理程式與交付一般應用程式有何不同。
- 設定 GitHub 與 Azure 之間的無密碼登入 (OIDC)，並準確了解 `azd pipeline config` 會建立甚麼。
- 使用以下方式設定提取要求閘門，以通過評估的比率作為條件： `azd ai eval`.
- 部署至預備環境、進行冒煙測試，並在取得批准後推進至正式環境，不會將流量導向未經測試的版本。
- 透過將端點指向已知良好的版本來回復。
- 讓管線保持低成本，避免對分支提取要求造成安全風險，並強化供應鏈安全。

## 先決條件

| 你需要 | 原因 |
| --- | --- |
| 第 4 課的託管代理程式，且至少已部署一次 | 管線會部署 `lesson-4-agentdeployment/hosted-agent`. |
| [第 3 課](../lesson-3-agent-evals/README.md) (評估) | 閘門會重用由評審評分的評估器概念。 |
| 一個你可管理、並已設定環境的 GitHub 存放庫 | 環境用於設定批准及各階段的變數。GitHub Free 方案只為公開存放庫提供環境功能。 |
| Azure Developer CLI (`azd`) 1.40.2 或更新版本 | 範本會固定使用 1.40.2。 |
| 此 `azure.ai.agents` 擴充功能 (1.3.1) | 請使用以下方式安裝： `azd extension install azure.ai.agents --version 1.3.1`. |
| 此 `azure.ai.evaluations` 擴充功能 (**Beta 版**, 1.0.0-beta.2) | 請使用以下方式安裝： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。此 `microsoft.foundry` 擴充功能套件並不包含它，因此請明確安裝。 |
| Python 3.13 | 第 4 課代理程式的測試在 CI 中使用 3.13 執行。 |
| GitHub CLI (`gh`) | 用於設定變數並驗證 Action 固定版本。 |
| `jq` 及 `yq` (可選) | 在你的電腦上重播工作流程步驟。範本會使用 GitHub 託管執行器上已有的副本。 |
| 建立 Microsoft Entra 應用程式註冊，並在 Foundry 專案上指派角色的權限 | OIDC 需要為管線建立身分識別。如你無法自行建立，請向管理員求助。 |

範本會從 `MODEL_DEPLOYMENT` 變數讀取模型部署名稱，而課程使用 `gpt-5.1` 作為聊天模型及評估評審模型。模型會按已公佈的時間表退役，因此在選擇要在管線中使用數月的部署前，請先查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理程式交付與應用程式交付有何不同

代理程式管線與其他管線一樣，包含建置、測試、部署、發佈等階段。不同之處在於每個階段能夠保證甚麼。

| 關注事項 | 一般應用程式管線 | 代理程式管線 |
| --- | --- | --- |
| 通過測試代表甚麼 | 相同輸入、相同輸出。你會驗證兩者相等。 | 相同提示每次都會得到不同措辭的回覆。 <strong>冒煙測試案例</strong> 會使用寬鬆且不區分大小寫的子字串斷言，確認代理程式正常運作且沒有偏離範圍。 <strong>評估</strong> 會評分品質：評審模型會對資料集中的答案評分，而閘門依據的是通過率，不是「全部顯示綠色」。 |
| 沒有提交變更時有何變化 | 幾乎沒有：相依項目已鎖定。 | 模型部署 (版本會退役、配額會變動)，工具端點和向量儲存庫內容也會改變。同一個提交在下星期可能會有不同表現，因此亦應按排程執行檢查 ([第 12 課](../lesson-12-production-monitoring/README.md)). |
| 部署與發佈 | 部署就是發佈。 | `azd deploy` 會建立新的不可變代理程式 <strong>版本</strong>. 除非固定指定版本，否則代理程式端點會提供最新版本。發佈是路由變更，因此應先固定正式環境所用的版本。 |
| 回復 | 重新部署舊建置。 | 將端點指向較舊版本。除非刪除，否則版本會保留，而且版本號不會重複使用。 |
| 身分識別 | 一個部署身分識別。 | 管線身分識別負責部署。每個代理程式自己的身分識別則會在執行時呼叫模型和工具。只授予各身分識別所需的角色。 |
| 環境 | 通常是一個應用程式搭配多個插槽。 | Learn 建議每個環境使用一個 Foundry 專案。 |
| 測試執行成本 | CPU 分鐘數。 | 還包括模型 Token。本課重播時，一項五列評估使用了約 10,000 至 12,000 個評審 Token，耗時約一分鐘。 |

## 本課內容

| 路徑 | 內容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送至 `main`：建置和測試、部署至預備環境、進行冒煙測試，然後在取得批准後推進至正式環境。 |
| `workflows/evaluate-agent.yml` | 提取要求閘門：所有人都會執行離線檢查，同一存放庫的提取要求則會執行即時評估。 |
| `smoke-cases.json` | 五個可重播的冒煙測試案例，格式與課程冒煙工作流程所用的相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 評估定義及其五列資料集。 |
| `evals/evidence.jq` | 根據允許清單建立證據成品，確保代理程式答案不會離開本次執行。 |
| `rollback.md` | 回復操作手冊。 |

工作流程位於此資料夾，而非 `.github/workflows/`，因此不會在課程存放庫中執行。將它們複製到你自己的存放庫即可使用 ([步驟 5](#step-5-copy-and-adapt-the-templates)).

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
| `azd ai agent doctor --local-only` | `build-test` | 專案定義或封裝檔案有問題。無需登入 Azure。 |
| 冒煙測試案例 | `deploy-staging`, `promote-production` | 已部署的版本沒有回應，或偏離其角色。 |
| 評估通過率 | `live-eval` | 少於 80% 的資料列通過。 |
| 環境批准 | `evaluation`, `production` | 尚未取得所需審閱者的批准。 |
| 提供版本檢查 | `promote-production` | 端點並未提供你剛推進的版本。 |

## 步驟 1：在你的電腦上執行檢查

執行 `build-test` 工作所執行的內容，這樣管線失敗時你就不會感到意外。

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

接着執行離線專案檢查。無需登入：以佔位值代替 Foundry 專案值。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

至少有一項檢查通過且沒有失敗時，命令會以 0 結束；任何檢查失敗時以 1 結束；所有檢查均略過時則以 2 結束。 `azd env new` 會將新環境設為預設環境，因此完成後請刪除 `.azure/offline` 資料夾，並執行 `azd env select <your-environment>` 以返回你自己的環境。

## 步驟 2：重播冒煙測試案例

`smoke-cases.json` 的格式與課程冒煙工作流程所用檔案相同。每個案例都會向代理程式的 Responses 端點傳送提示，並檢查回覆：

| 斷言 | 意思 |
| --- | --- |
| `status` | HTTP 狀態必須符合預期。 |
| `contains_any` | 必須至少出現其中一個詞語。 |
| `contains_all` | 必須出現所有詞語。 |
| `contains_none` | 不得出現任何詞語。 |

比對時不區分大小寫，因此即使代理程式改用其他措辭回答，也可以通過。 `save_response_id_as` 及 `use_previous_response_id` 會串連兩輪對話，這正是 `threading-turn-2` 用來檢查代理程式是否記得你所說內容的方式。

冒煙測試案例應保持精簡且成本低廉。它們用來確認代理程式是否正常運作且沒有偏離範圍；評估則用來評判品質。

管線會使用 `JFolberth/ai-smoketest` 動作執行這些案例。你可以在手提電腦上執行同一個執行器指令碼，並固定使用相同提交。首先部署代理程式，並讀取其建立的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

此 `show` 輸出包含識別碼，因此只需讀取你需要的欄位： `name`, `version` 及 `status`.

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

將 `--agent-version 1` 替換為回報的版本 `show` 。若要測試端點目前提供的版本，請省略此旗標。設定 `FOUNDRY_PROJECT_ENDPOINT` 為 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成後請刪除 `smoke-tests.py` 。這是下載的副本，並非本課的一部分。

## 步驟 3：讓 GitHub 無需密碼即可登入 Azure

OpenID Connect (OIDC) 讓工作流程以短期有效的 GitHub Token 換取 Azure Token。你無需儲存密碼。Azure 會信任一個 <strong>聯合認證</strong> ，當中指定來自這個存放庫、具有這個主體的 Token，可代表這個應用程式執行操作。 `azure/login` 動作會進行交換。 `azd config set auth.useAzCliAuth true` 接着會令 azd 重用該 Azure CLI 工作階段。

你可以透過以下兩種方式建立身分識別：

| | `azd pipeline config` | 手動 (入口網站或 `az`) |
| --- | --- | --- |
| 所需工作 | 一個互動式命令。 | 步驟較多。 |
| 角色 | 預設授予訂閱項目的 Contributor 和 User Access Administrator 角色。 `--principal-role` 可變更角色。 | 你需授予 Learn 列出的角色： **Foundry User** 及 **Contributor** （範圍為 Foundry 專案）。 |
| 聯合認證 | 只適用於分支和提取要求主體。 | 每個所用主體各需一個，包括環境主體。 |
| 變數 | 會寫入存放庫變數。 | 由你自行寫入。 |
| 適合用途 | 在沙盒訂閱項目中學習。 | 共用及正式環境訂閱項目。 |

### 甚麼 `azd pipeline config` 會執行

`azd pipeline config` 屬於互動式操作。即使 azd 在 CI 中自行啟用免提示模式，也不能搭配 `--no-prompt`使用。由於此命令會變更你的租用戶，本課並 <strong>沒有</strong> 執行它。以下說明來自命令說明及 azd 1.40.2 原始碼。

```bash
azd pipeline config
```

該命令會：

1. 建立或重用 (`--principal-id`, `--principal-name`)Microsoft Entra 應用程式註冊和服務主體。
2. 為它指派角色。預設會在你的訂閱項目上授予 Contributor 和 User Access Administrator，權限遠超部署管線所需。
3. 新增聯合認證，並使用發行者 `https://token.actions.githubusercontent.com` 及對象 `api://AzureADTokenExchange`。主體包括 `repo:<owner>/<repo>:pull_request`、你目前的分支，以及 `main`.
4. 設定存放庫 <strong>變數</strong>, 而非密碼： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 及 `AZURE_CLIENT_ID`。這些識別碼並非認證資料。只有在 `pipeline.secrets` 中的 `azure.yaml`.
5. 會在你的存放庫尚未有工作流程時，新增入門 `.github/workflows/azure-dev.yml` 。它未有固定版本，且在最上層有 `id-token: write`，因此請改用本課的範本。

它 <strong>不會</strong> 為 GitHub 環境建立聯合憑證。如果你使用較舊版本的 azd，而 Bicep 或 Terraform 參數包含引號、反斜線或換行，請在升級至 azd 1.40.2 後再次執行，因為此版本改變了這些值的儲存方式 (請參閱 [來源](#sources)).

請勿使用 `--auth-type client-credentials` 用於此管道。它會建立長期有效的密鑰，而這正是 OIDC 要避免的情況。

### 新增環境憑證

宣告 `environment:` 的作業會取得 OIDC 主體 `repo:<owner>/<repo>:environment:<name>`。範本中的三個環境各自都需要一個聯合憑證：

| 作業 | 環境 | 主體 |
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

然後授予該身分 Learn 列出的程式碼部署角色， **Foundry 使用者** 及 <strong>參與者</strong>, 並將角色指派範圍設為目標 Foundry 專案，而非訂用帳戶。容器部署需要額外的 Azure Container Registry 角色。請為正式環境使用獨立的 Foundry 專案，最好也使用獨立的身分。

## 步驟 4：建立環境和變數

在 <strong>設定</strong> > <strong>環境</strong>:

| 環境 | 用途 | 保護措施 |
| --- | --- | --- |
| `evaluation` | 提取要求的即時評估 | 必要審核者。同一儲存庫中的提取要求可以修改工作流程檔案，因此這項核准措施能防止未經審核的程式碼存取 Azure。 |
| `staging` | 部署至預備環境 | 部署分支： `main` 僅限。 |
| `production` | 推進至正式環境 | 必要審核者 (最多六位), <strong>禁止自行審核</strong>, 部署分支： `main` 僅限。 |

作業的 `environment:` 會決定它讀取哪個環境的變數和密鑰，而環境密鑰只有在通過核准後才會提供給作業。這就是範本會從各個環境讀取 Foundry 值的原因。唯一的例外是 `AGENT_EVAL_ENABLED`： `live-eval` 作業的 `if:` 會在環境尚未確定前進行評估，因此這個切換項必須是 <strong>儲存庫</strong> 變數。

將以下變數新增至 <strong>每個</strong> 環境，並填入該環境專用的值。使用 `gh variable set` 或設定頁面：

| 名稱 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 應用程式註冊的應用程式 (用戶端) 識別碼。 |
| `AZURE_TENANT_ID` | 你的 Entra 租戶識別碼。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 專案的訂用帳戶。 |
| `AZURE_LOCATION` | 專案的區域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 專案的 Azure 資源識別碼， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 該專案中的模型部署名稱，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理程式會搜尋的向量存放區。 |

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
| 用戶端、租戶及訂用帳戶識別碼 | 變數 (如果你的組織較喜歡，也可以設為環境密鑰) | 這些值用於識別身分，並非憑證：誰能登入是由聯合憑證的主體決定。範本會讀取 `secrets.X || vars.X`，所以兩種方式都可行。 |
| Foundry 端點、專案識別碼、模型名稱 | 變數 | 設定。 |
| 密碼、金鑰、用戶端密鑰 | 不應存放。 | OIDC 可免除這些資料。如要新增，請將其存為環境密鑰，並且絕不要列印出來。 |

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

推送之前請先修改以下項目：

| 位置 | 內容 |
| --- | --- |
| `env:` 在每個檔案頂部的 | `AGENT_DIR`, `SERVICE` (中的服務名稱 `azure.yaml`), `SMOKE_CASES`以及固定的版本。 |
| `paths:` 篩選條件 | 篩選條件無法讀取 `env`，因此也請修改字面路徑。 |
| `PASS_RATE`, `MAX_ROWS` | 中的門檻值和資料集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的資料集。 |

範本中的每個動作都固定至完整的提交 SHA，並在尾隨註解中標示版本。請自行檢查每個固定版本。此命令會列印標籤指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

對於 `actions/checkout` 在 `v7.0.1` 它會列印 `3d3c42e5aac5ba805825da76410c181273ba90b1`，也就是範本中的值。

## 部署工作流程的運作方式

`deploy-hosted-agent.yml` 會在推送時執行，但只限於代理程式、冒煙測試案例或工作流程有所變更時；也可以手動觸發。其頂層的 `main` 為空。每個作業只要求所需的權限，而只有兩個部署作業會取得 `permissions` 建置與測試 `id-token: write`.

### 建置與測試

`build-test` 不會存取 Azure。它會安裝代理程式的依賴項、執行單元測試 (若沒有任何測試便會失敗，因為沒有測試的管道無法作為任何項目的閘門)，驗證 `smoke-cases.json` 並使用 `jq`執行 `azd ai agent doctor --local-only` 並填入佔位值。

### 部署至預備環境

`deploy-staging` 會在 `staging` 環境中執行，而且一次只執行一個 (`cancel-in-progress: false`，因此較新的執行會等候，不會在部署中途打斷它)。它會使用 OIDC 登入，然後：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 會在全新的執行器上執行，因此工作流程會設定代理程式的 `azure.yaml` 所需的所有值：租戶、專案端點和識別碼、模型部署，以及向量存放區。工作流程會將 `show` 輸出寫入 `$RUNNER_TEMP` 下的檔案，並且只列印版本和狀態。狀態必須是 `active`。接著，冒煙測試案例會針對完全相同的版本執行。

在部署之前，工作流程會確認 `azure.yaml` 已列在代理程式的 `.agentignore`中。azd 會將套件 `azure.yaml` 連同程式碼一起封裝（除非你將其排除），而正式環境作業會在執行器的工作區中修改 `azure.yaml` 。若不排除該項目，路由變更便會改變套件並建立新版本。

### 推進至正式環境

`promote-production` 會等候審核者。審核者可能在推送數小時後才核准，因此作業一開始會先執行防護檢查：如果 `main` 比此次執行所建置的提交更新，作業便會停止。請改為核准較新的執行。然後：

1. **找出目前正式環境提供服務的版本.** 全新的執行器沒有代理程式的 azd 狀態，因此作業會查詢 Foundry REST API，取得端點目前提供服務的版本。404 表示這是首次發佈。
2. **將正式環境固定至該版本.** 除非版本選取器另有指定，否則端點會使用最新版本，而 `azd deploy` 會在 `azure.yaml`套用選取器。因此，作業會將目前版本的 100% 規則寫入 `azure.yaml`，然後執行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 並使用 `azd ai agent endpoint show "$SERVICE" -o json`檢查結果。此步驟不會建立新版本。
3. **部署候選版本.** `azd deploy --no-prompt` 會建立新版本。正式環境仍會提供固定版本的服務。
4. <strong>對候選版本執行冒煙測試</strong> 透過固定版本的工作階段進行。固定版本的工作階段會在運算執行期間維持使用候選版本。在閒置逾時後 (預設為 15 分鐘) 工作階段會恢復使用端點的版本。
5. **推進.** 為候選版本寫入 100% 規則，並再次執行 `endpoint update` 。
6. **驗證.** 不帶工作階段的新要求必須由已推進的版本處理。回應會在 `agent_reference.version`.
7. **中回報版本。**, 按照用戶端的使用方式再次執行冒煙測試
8. **失敗時復原.** 如果推進後的任何步驟失敗，作業會再次將正式環境固定至先前版本。它絕不會刪除候選版本。請參閱 [rollback.md](rollback.md).

有三項細節很重要，而本課程的重播都驗證了這些情況：

- 選取器是字面值。azd 不會展開 `${VAR}` 中的變數 `agentEndpoint`，因此作業會在執行器的工作區中修改檔案。這項修改永遠不會提交。
- 選取器只接受一條 100% 規則。包含兩條規則的分流設定會收到 HTTP 400 錯誤，因此範本會將所有流量導向單一版本。
- 首次發佈無法設閘。沒有可供固定的版本，而預設選取器會提供最新版本。核准措施和預備環境冒煙測試仍會提供保護。

## 步驟 6：以評估結果作為提取要求的閘門

`evaluate-agent.yml` 有兩個作業。

**`offline-checks`** 會對每個提取要求執行，包括來自分支的提取要求。它會執行代理程式的測試、驗證冒煙測試案例、檢查評估定義是否只有一個代理程式目標及至少一個評估器，並在資料集為空、存在沒有 `query`的列，或列數超過 `MAX_ROWS` 列時失敗。它不會消耗任何 token。

**`live-eval`** 只有在以下條件全部成立時才會執行：儲存庫變數 `AGENT_EVAL_ENABLED` 為 `true`、提取要求來自同一個儲存庫、不是草稿，而且作者不是 Dependabot。來自分支及 Dependabot 的提取要求不會取得密鑰或 OIDC 權杖，因此不會執行此作業。此作業會：

1. 將提取要求的程式碼部署為一個 <strong>臨時代理程式</strong> ，名稱為 `<agent>-pr<number>-<run id>`，方法是在執行器中的 `azure.yaml`副本裡為服務設定新名稱。每個提取要求都會測試自己的程式碼，絕不會影響真正的代理程式。
2. 對臨時代理程式執行冒煙測試。在評估消耗裁判 token 之前，五個低成本要求會先確認部署正常運作。
3. 以每次執行皆唯一的名稱註冊評估、啟動評估並等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 建立一個 <strong>證據</strong> 成品，並使用 `evals/evidence.jq`，將摘要表寫入作業，若閘門未通過便讓檢查失敗。
5. 無論是否失敗或取消，都會刪除評估和臨時代理程式：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通過率的計算方式

`--fail-on "pass-rate=0.8"` 會以通過的資料列數除以總資料列數。失敗、錯誤和略過的資料列都會拉低本次執行的結果，因此一筆故障資料列的影響等同於一個錯誤答案。

中的定義 `evals/azure.eval.yaml` 使用內建的 `builtin.relevance` 評估器，會為每個答案評分，範圍為 1 至 5。當資料列的分數達到評估器的門檻時便算通過；除非你設定 `initializationParameters.threshold`，否則門檻為 3。重播確認了每個評估器的個別門檻均會生效。裁判模型取自 `MODEL_DEPLOYMENT`，因此執行時不需要其他部署。

重播中有兩項細節耗費了時間：

- **將回應對應至 `{{sample.output_text}}`.** 預設對應會傳送 `sample.output_items`，而在代理程式呼叫託管 MCP 工具的資料列中會因此出錯。錯誤資料列會拉低通過率。
- **首次執行時使用評估名稱，而非其識別碼.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新執行器的 `create` 一律會建立新的評估群組，因此每次執行都會使用自己的名稱並將其刪除。

### 結束代碼

Learn 表示，若品質未達標或發生作業失敗，命令會以 1 結束。重播中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2，在品質未達標時以 **2** 結束，而在作業錯誤時以 **1** 結束。工作流程會將任何非零結束代碼視為失敗，因此不依賴兩者之間的差異。你自己的指令碼也應採用相同做法。

### 證據包含的內容

原始匯出檔包含代理程式的完整回答、報告連結及使用者名稱，因此工作流程不會上載該檔案。 `evals/evidence.jq` 只複製允許清單中的資料：閘門設定、執行狀態及數量、token 用量，以及每一列的查詢、代理程式版本、評估器、分數、閾值、標籤和截取至 300 個字元的裁判理由。理由可能會引用回答中的幾個字，因此請將該檔案視為敏感資料。該檔案會保留 14 天。原始檔案會在清理步驟中刪除。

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

取得 `<run-id>` 的 `run start` 輸出。將閘門的結束代碼傳給 `--arg gate_exit`. `export.json` 包含完整回答及報告連結，因此已加入 git 忽略清單。完成後請將其刪除。在 PowerShell 中，將 `"$FOUNDRY_PROJECT_ENDPOINT"` 替換為 `$env:FOUNDRY_PROJECT_ENDPOINT` 並使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (測試版)

Learn 亦介紹了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它會將代理程式 ID 作為 `name:version`。它目前是 <strong>測試版</strong>, 這是一個持續變動的標籤，而且本課程未有執行它。如要採用，請像此處的其他 Action 一樣，將其固定至已審核的提交。

### 關於 Evals API 的說明

OpenAI Python SDK 會顯示通知，指出 OpenAI 平台的 Evals API 已棄用，並將於 2026 年 11 月 30 日停止服務。本課程的評估執行在 2026 年 12 月 10 日仍然成功，而當日查閱的 Learn 頁面中， `azd ai eval` 及 GitHub Action 均沒有提及此棄用事項。本課程使用 `azd ai eval`，這是 Learn 為管道所記載的做法。開始採用前，請重新查閱 [來源](#sources) ，並留意有否變更。

## 分支保護

在 `main` 中的 <strong>設定</strong> > <strong>分支</strong> (或規則集):

- 要求合併前先提交提取要求，並要求 Code Owners 核准。加入 `CODEOWNERS` 的項目 `.github/workflows/` ，以便工作流程變更須由管道的負責人審核。
- 要求狀態檢查 <strong>離線檢查</strong> 及 <strong>評估提取要求中的代理程式</strong>.
- 要求合併前分支必須是最新版本。
- 封鎖強制推送及刪除操作。

若必要工作 <strong>遭略過</strong> 會回報 `Success` ，且不會阻止合併。這就是分支複本提取要求、草稿提取要求，以及未設定的 `AGENT_EVAL_ENABLED` 可以通過即時閘門的原因。對於分支複本的貢獻，請先審核變更，然後將分支推送至你的儲存庫，讓提取要求來自同一個儲存庫並執行閘門。請將缺少 `AGENT_EVAL_ENABLED` 視為閘門已關閉，而不是檢查已通過。

## 成本控制

| 措施 | 範本的用法 |
| --- | --- |
| 路徑篩選器 | 只有代理程式、評估、冒煙測試案例或工作流程檔案有變更時，兩個工作流程才會執行。 |
| 並行控制 | 評估會取消同一提取要求較早的執行。部署工作則會排入佇列，因此部署不會在進行途中被中斷。 |
| 略過規則 | 草稿提取要求、分支複本提取要求及 Dependabot 提取要求均不會啟動即時工作。 |
| 開關 | 即時工作會保持關閉，直至 `AGENT_EVAL_ENABLED` 為 `true`. |
| 列數上限 | `MAX_ROWS` (25) 會在花費任何 token 之前，令離線工作失敗。 |
| 小型資料集 | 一次包含五列的評估約使用 1 萬至 1.2 萬個裁判 token，需時 50 至 75 秒。 |

裁判呼叫會計入部署的每分鐘 token 配額，因此如果同時有兩個提取要求進行評估，小型部署可能會收到 HTTP 429。若發生這種情況，請為 CI 使用獨立部署。如果執行程式在清理步驟之前停止，臨時代理程式和評估便會遺留。請不時清理遺留項目：代理程式名稱為 `<agent>-pr<number>-<run id>`，評估名稱為 `pr<number>-<run id>-<attempt>`。刪除評估不會刪除它讀取的資料集：重播本課程的指令後，名稱為 `eval-data-<timestamp>` 且符合 `evals/dataset.jsonl` 的資料集仍留在專案中，因此也請一併清理 (參閱 [清理](#clean-up))。不要按排程重新執行提取要求閘門。對正式環境進行持續評估是 [第 12 課](../lesson-12-production-monitoring/README.md).

## 回復

`rollback.md` 是操作手冊。簡而言之：回復是路由變更，而非重新部署。使用 `azd ai agent endpoint update`將端點固定至上一個正常版本，然後確認目前提供回應的版本。不要匆忙刪除有問題的版本。Learn 明確指出，刪除並不等於回復。

## 強化管道

| 做法 | 原因 |
| --- | --- |
| 將每個 Action 固定至完整提交 SHA，並在後置註解中標示版本 | 標籤會變動。遭入侵的標籤會以你的權限在管道中執行。 |
| 讓 Dependabot 更新固定版本 | 請參閱下方的程式碼片段。它會一併更新 SHA 和註解。 |
| 啟用儲存庫政策，要求 Action 使用完整長度的提交 SHA | 這樣平台便會拒絕未固定版本的 Action，而不只是依賴審核。 |
| `permissions: {}` 置於頂部，然後逐項工作設定 | 工作不會取得任何未有要求的權限。 `id-token: write` 只會出現在登入 Azure 的工作中。 |
| `persist-credentials: false` 於 checkout 時 | 工作使用的 token 不會留在已 checkout 的儲存庫中。 |
| 切勿使用 `pull_request_target` 處理提取要求中的程式碼 | 這會在有密碼的情況下執行。這些範本使用 `pull_request`. |
| 切勿將 `${{ github.event.* }}` 文字放入 `run:` | 不可信任的標題和分支名稱會變成 shell 程式碼。請透過 `env:`. |
| 不要輸出 `azd env get-values` 或原始 `azd ai agent show` 輸出 | 其中包含 ID 和端點。請只輸出所需的兩個欄位。 |
| 避免將 ID 放入步驟 `env:` 中無法隱藏的區塊 | GitHub 會在日誌頂部輸出步驟的 `env:` 值，因此範本會透過 `$RUNNER_TEMP`. |
| 中的檔案傳遞執行 ID `.github/workflows/` 透過 Code Owners 審核 | 同一儲存庫中的提取要求可以修改取得 Azure 存取權的工作流程。 `evaluation` 環境的核准是第二道控制。 |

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
| `azure/login` 失敗，並顯示 `AADSTS70021`，沒有相符的聯合身分識別記錄 | 工作的 OIDC 主體沒有聯合認證。使用 `environment:` 的工作會採用環境主體，而 `azd pipeline config` 不會建立這些主體。 | 為 `repo:<owner>/<repo>:environment:<name>` ([第 3 步](#add-the-environment-credentials)). |
| `azure/login` 無法取得 ID token | 工作缺少 `id-token: write`. | 只將權限新增至該工作。 |
| `azd deploy` 或 `azd ai agent delete` 失敗並顯示授權錯誤 (通常是 HTTP 403) | 該身分識別在專案中缺少 Foundry User 或 Contributor 角色。 | 在專案範圍指派這兩個角色。 |
| `azd ai agent show` 在新的 azd 環境中失敗 | `show` 會讀取 `azd deploy` 寫入 azd 環境的值，而新的執行程式尚未有這些值。 | 執行 `show` 之後 `azd deploy` 在同一個工作中執行 `azd ai agent endpoint show` 可在新的環境中運作。 |
| `azd ai agent doctor` (沒有 `--local-only`) 在以下情況失敗 <strong>託管代理程式已啟用</strong> | 代理程式尚未部署至該專案。 | 執行 `azd deploy`。管道只會在部署之前使用 `--local-only` 。 |
| 「有較新的提交時停止」 | 你核准或重新執行了較舊的執行。 | 請核准最新一次執行。回復是重新固定版本，而非重新執行 ([rollback.md](rollback.md)). |
| 冒煙測試案例在 `contains_any` | 中失敗 | 可能是真正的回歸問題，也可能只是措辭有變。 ([第 2 步](#step-2-replay-the-smoke-cases))請在工作日誌中查看回覆，使用手提電腦執行相同案例，然後修正指示或放寬字詞。 |
| 評估有 `errored` 列 | 預設的回應對應方式會在工具呼叫列上出錯。 | 將 `response` 對應至 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 失敗 | 首次執行需要評估名稱和 `--path`. | 請像工作流程一樣傳入名稱。 |
| 閘門步驟以 2 結束 | 品質未達標 (請參閱 [結束代碼](#exit-codes)). | 查看工作摘要表，然後修正代理程式或閾值。 |
| `azd ai eval` 顯示警告，指出無法讀取擴充功能狀態 | `delete` 在 azd 專案之外執行了。這個警告不影響操作。 | 可忽略。請確認評估已刪除。 |
| 評估遇到 HTTP 429 | 裁判部署的配額已用盡。 | 請稍候並重新執行、提高配額，或為 CI 使用獨立部署。 |
| 「沒有測試/test_*.py」錯誤 | 代理程式沒有單元測試。 | 請新增測試。沒有測試的管道不會閘控任何內容。 |
| 名稱為 `<agent>-pr<number>-<run id>` | 的代理程式遺留 | 清理步驟未有執行。 |

## 請在 Foundry 入口網站中刪除它們。

清理

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

如果你在練習中建立了實際管道，請移除所建立的內容： `dev-onboarding` 第一個指令會刪除 `azure.yaml` 服務在 `azure.yaml`中所描述的代理程式及其所有版本。請在代理程式資料夾中執行：azd 會在 `--version <number>` 中查找服務名稱，因此代理程式名稱若與服務名稱不同便會被拒絕。加入 `azd ai eval delete` 以刪除單一版本。 `eval-data-<timestamp>` 會移除評估及其執行記錄，但不會移除它讀取的資料集。名稱為 `evals/dataset.jsonl` 且其資料列符合你的 `azure.ai.dataset` 的資料集仍會留在專案中，因此請一併列出並刪除。資料集指令來自獨立的測試版 [擴充功能，而](../lesson-9-agent-optimizer/README.md#clean-up) 第 9 課 **會介紹如何安裝、使用相關指令，以及為何應先檢查資料集的資料列，再按前綴刪除。然後在** > <strong>設定</strong> 環境 `AGENT_EVAL_ENABLED` 中刪除環境，並移除複製過來的工作流程。刪除應用程式註冊會一併移除其聯合認證。

## 驗證內容

於 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 及 `azure.ai.evaluations` 1.0.0-beta.2 (<strong>測試版</strong>).

<strong>即時執行</strong> 對象為臨時 Microsoft Foundry 專案；以開發人員身分手動執行工作流程所執行的指令：

- 採用第 4 課的 `azure.yaml` 並配合 `azd ai agent init --template`放入暫存資料夾，然後 `azd deploy --no-prompt`.
- 五個冒煙測試案例 (5 個中有 5 個通過)，透過位於 [第 2 步](#step-2-replay-the-smoke-cases) 的執行程式指令碼執行，亦以 [`rollback.md`](rollback.md)中的一般請求執行；在 bash 和 PowerShell 中均成功。
- 將端點固定至某個版本、部署新版本、提升該版本、透過 `agent_reference.version`檢查所提供的版本、回復，以及 `azd ai agent delete --version`.
- 評估閘門： `.agentignore` 的變更：使用第 4 課本身的 `.agentignore`, `azd package` 會在程式碼套件中放入 `azure.yaml` 。排除 `azure.yaml` 後，變更版本選擇器並再次執行 `azd deploy --no-prompt` 不會建立新版本。
- 評估閘門： `create`, `run start`, `run show --wait --fail-on`, `run output export`，以及 `delete`，包括證據篩選器、各評估器的閾值及結束代碼。
- 每個提取要求使用臨時代理程式並進行清理的流程。
- `azd ai agent doctor --local-only` (7 個通過，0 個失敗，8 個略過).

**已在離線狀態下檢查:** `tests/test_agent_cicd.py` 可剖析兩個工作流程，並檢查版本固定、權限、觸發條件、冒煙測試案例、評估檔案、證據篩選器，以及本 README 中的命令和旗標。 `actionlint` 使用 ShellCheck 1.7.12 檢查兩個範本，均未回報任何問題。

**未執行:**

- 未測試由 GitHub 託管的工作流程執行，因此環境核准、執行器的 OIDC 登入、工作在等待核准期間的並行行為，以及構件上載均未經測試。
- `azd pipeline config` 和 `az ad app federated-credential create`。其描述來自說明文字和 azd 原始碼。
- 此 `microsoft/ai-agent-evals` 動作。
- Azure 角色的最低集合。重播時使用了開發人員身分。
- 刪除代理程式時，是否也會移除其 Entra 代理程式身分。
- 分開的預備和生產專案。重播時兩個階段使用同一個專案。

## 資料來源

- [設定 CI/CD：使用 Azure Developer CLI 部署託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (預覽版)
- [設定 CI/CD：部署託管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中執行評估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (預覽版)
- [使用 azd CLI 執行代理程式評估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (預覽版)
- [Microsoft Foundry 評估擴充功能概覽](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 將託管代理程式推廣至生產環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理程式開發生命週期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 從 GitHub Actions 向 Azure 驗證](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [了解 Azure Developer CLI 對 CI/CD 管道的支援](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 版本資訊](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [使用 OpenID Connect 強化安全性的相關資訊](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署環境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用參考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 保持 Actions 更新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用條件控制工作執行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 後續步驟

- 發佈後監察代理程式： [課程 12：生產環境監察](../lesson-12-production-monitoring/README.md).
- 在下次發佈前，根據代理程式的追蹤記錄改善代理程式： [課程 9：Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 對代理程式執行排程工作： [課程 10：例行程序](../lesson-10-routines/README.md).
- 為代理程式加入記憶和技能： [課程 14：記憶和技能](../lesson-14-memory-and-skills/README.md).
- 重新檢視部署本身： [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->