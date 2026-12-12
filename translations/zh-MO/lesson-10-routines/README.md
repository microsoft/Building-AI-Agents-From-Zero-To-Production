# 第 10 課：使用例行程序按排程或事件執行代理程式 (預覽版)

> **預覽版.** 例行程序及 `azd ai routine` 擴充功能目前為預覽版，內容可能會有所變更。本課程已於 2026 年 12 月 10 日根據 Microsoft Learn 和即時服務核對 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前為止，您都是自行啟動每次代理程式執行。 <strong>例行程序</strong> 會在觸發條件發生時，指示 Microsoft Foundry 為您呼叫代理程式：在指定時間、按照 cron 排程，或在收到事件時。本課程會建立一個簡單的「站會摘要」代理程式，透過一次性例行程序和 cron 例行程序執行，檢視執行記錄，並刪除所有項目。

## 已驗證的內容

| 部分 | 狀態 |
|------|--------|
| 離線測試 (`tests/test_routines.py`)：YAML 結構描述、cron 最短間隔、輔助程式邏輯、README 指令、不含識別碼 | 本機測試通過；CI 會在每個提取要求上執行這些測試 |
| 使用 Python SDK 建立代理程式和例行程序；一次性例行程序和 `*/5` cron 例行程序均已觸發並完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 於 2026 年 12 月 10 日即時執行 |
| `azd ai routine create --file`, `show`, `delete` | 即時執行。 `list` 在例行程序存在時仍回傳「找不到例行程序」；請使用 SDK `list` (請參閱 [疑難排解](#troubleshooting)) |
| 讀取例行程序執行記錄中的代理程式回覆 | **未驗證.** 執行記錄會提供 `response_id`，但在我們的測試中，從 Responses API 擷取該記錄時回傳了 404 |
| 事件觸發條件 (`github_issue`、Teams `custom`) | **未執行.** 這些功能需要 GitHub 或 Teams 連線；本課程僅根據 Learn 介紹 |
| `azd ai routine update`、以及 `create` 使用 `--trigger/--at/--time-zone` 旗標 | <strong>未進行即時測試</strong> |

## 學習目標

- 說明甚麼是例行程序，以及它不是甚麼。
- 選擇觸發條件 (一次性、週期性、事件) 並遵守其限制。
- 以 YAML 檔案編寫例行程序，或透過命令列或 Python 建立。
- 讀取執行記錄、暫停例行程序，並 <strong>將其刪除</strong> 以停止消耗 token。

## 先決條件

- 第 1 至 2 課 (提示詞代理程式) 以及在託管情況下， [第 4 課](../lesson-4-agentdeployment/README.md) 和 [第 5 課](../lesson-5-hosted-agents-production/README.md).
- 一個 Microsoft Foundry 專案，其中有一個 `gpt-5.1` 部署，且位於 [支援的區域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (不包括 UK West、Switzerland West、Japan West、UAE North 或 Norway East).
- 專案中的 **Foundry User** 角色 (或更高權限) 。
- Python 3.12 以上版本、Azure CLI (`az login`) 以及 Azure Developer CLI (`azd`) 和 routines 擴充功能： `azd ext install azure.ai.routines`.

> **成本.** 例行程序會持續觸發，而且每次觸發都會執行模型，直到您將其刪除。請刪除您建立的每個例行程序。 [清理](#clean-up) 一節應該先記在心上，而不是留到最後才想起。

## 1. 甚麼是例行程序

例行程序是一項已儲存的規則： <strong>一個觸發條件</strong> 加上 <strong>一個動作</strong>. 觸發條件發生時，Foundry 會使用您儲存的輸入呼叫代理程式。例行程序並不是：

| 它不是 | 原因 |
|-----------|-----|
| 一個 [A2A](../lesson-7-multi-agent-a2a/README.md) 呼叫 | A2A 是一個代理程式在您等候時呼叫另一個代理程式。例行程序沒有呼叫者：稍後由平台擔任呼叫者。 |
| CI 工作或您電腦上的 cron | 它會在 Foundry 中以代理程式的身分執行，即使您的手提電腦已關機也一樣。 |
| 託管代理程式本身的循環 | 託管代理程式會在被呼叫時執行您的程式碼。例行程序會決定 <em>何時</em> 呼叫它。僅限託管代理程式使用的提醒工具，則可讓代理程式自行安排工作。 |

### 觸發條件

| 觸發條件 `type` | 觸發時機 | 限制 |
|----------------|-------|--------|
| `schedule` | 使用 5 欄 cron 運算式 | 每次執行之間至少相隔 5 分鐘 (服務會拒絕 `*/2 * * * *`); `time_zone` 必要 (IANA 或 Windows 名稱) |
| `timer` | 在 ISO 8601 時間和 UTC 時差指定的時間執行一次 | 只執行一次；不會重複 |
| `github_issue` | 在問題開啟或關閉時 | 需要 GitHub 連線、擁有者、存放庫及 `issue_event` |
| `custom` (Teams) | 有新頻道訊息時 | 需要 Teams 連線和頻道詳細資料 |

### 動作、輸入及身分

- 動作為 `invoke_agent_responses_api` (Responses 通訊協定) 或 `invoke_agent_invocations_api`。目標名稱必須恰好使用下列其中一項 `agent_name` 或 `agent_endpoint_id`。提示詞代理程式和託管代理程式均可使用；工作流程代理程式則不適用。
- `input` 是代理程式收到的內容。對於事件觸發條件，事件承載內容會取代它。
- 預設情況下，例行程序會以 <strong>代理程式的身分</strong>. `authorization.identity: creator` 會以您的身分執行，但您只能在建立例行程序時設定此選項。
- 失敗的派送會重試 (最多 5 次)。當代理程式端點以 2xx 狀態碼接受呼叫時，執行即標記為完成，而不是等到代理程式完成工作才標記。

### 使用 YAML 檔案還是命令列？

| 使用方式 | 適用情況 |
|-----|------|
| YAML 檔案 (`--file`，或 `manage_routines.py create FILE`) | 可供檢閱、可重複使用，並可納入原始程式碼控制 |
| 旗標 (`azd ai routine create --trigger ...`) | 快速實驗 |

**不同工具的欄位名稱各有不同.** 中的檔案 [`routines/`](../../../lesson-10-routines/routines) 使用 camelCase 名稱 `azd` 預期使用 (`cronExpression`, `timeZone`, `agentName`). `azd` 遭拒 snake_case 在 `--file` 在我們的測試中。REST API 和 Python SDK 使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 會為您轉換。

## 2. 建立目標代理程式

範例代理程式只包含指示：將幾則筆記整理成三點站會摘要。設定端點，然後建立代理程式。

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. 預覽例行程序，但不觸發執行

`--dry-run` 會驗證檔案 (cron 最短間隔、時區、單一觸發條件、一個代理程式欄位) 並列印 SDK 主體。系統不會建立任何項目。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分鐘後執行一次

`--run-in-minutes` 會將檔案中的預留日期替換為以 UTC 表示的「現在加 N 分鐘」。

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

建立後隨即， `runs` 已顯示一筆執行記錄， `Running` 處於階段 `queued`。時間過後再查看：它會變成 `Finished` / `completed`，並包含 `attempt_source` `timer_delivery`、一個 `response_id` 及一個 `task_id`。在我們的測試中，執行在觸發時間後約一秒結束。

使用以下方式按需觸發例行程序 `dispatch`；輸入內容只適用於這次執行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 按排程執行，然後暫停

建立每週工作日例行程序、列出它，然後將其停用再重新啟用。已停用的例行程序絕不會觸發。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

兩個 `*.disabled.yaml` 檔案會顯示使用 `enabled: false`建立的例行程序：一個星期五總結，以及一個使用 `authorization.identity: creator`的例行程序。先以停用狀態建立，使用 `show`讀取，並只在確定要啟用時才啟用。

## 6. 使用 `azd`

`azd` 會讀取相同的檔案。這些指令需要專案端點 (`-p`，或 `azd ai project set`) 以及已登入的 `az` 工作階段。在較慢的電腦上，Azure CLI token 尚未快取前，首次呼叫可能會因登入錯誤而失敗；請先執行 `az account get-access-token` 一次，然後重試。

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

旗標適合用於快速實驗，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。觸發條件類型、動作類型和派送身分只能在建立時設定； `update` 會變更其餘設定。執行 `azd ai routine create --help` 以查看完整清單。

## 清理

先刪除 **例行程序，再刪除代理程式**. 若留下例行程序，它會繼續觸發並呼叫已不存在的代理程式；若代理程式仍存在，它則會持續消耗 token。從未建立的名稱只會回報「找不到」。

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` 在刪除代理程式之前，應該顯示沒有任何屬於您的項目。

## 測試離線部分

在存放庫根目錄執行： `python -m unittest discover -v -s tests -p test_routines.py`。它不需要 Azure 存取權。

## 疑難排解

| 徵狀 | 原因及修正方法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 間隔少於 5 分鐘。請使用 `*/5` 或更長的間隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 您提供給 `azd` 建立指令的是一個 snake_case 檔案。請使用 camelCase，或使用 `manage_routines.py`. |
| `azd` 建立時失敗，並顯示 `AzureDeveloperCLICredential: exit status 1` | 的 token 擷取速度較慢。請執行 `az` 一次，然後重試。 `az account get-access-token` 一次，然後重試。 |
| `azd ai routine list` 顯示「找不到例行程序」 | 在 1.0.0 版本中曾出現此情況，當時服務中已有例行程序。請使用 `python manage_routines.py list`. |
| 一次性例行程序從未觸發 | `at` 時間已過、沒有 UTC 時差，或例行程序已停用。 |
| 擷取執行記錄的 `response_id` | 在我們的測試中曾出現；請改為從 `runs` 讀取執行記錄。 |
| 權限錯誤 | 您需要在專案中擁有 Foundry User 或更高權限。 |

## 後續步驟

- 在以下課程中監察例行程序執行、成本及失敗情況： [第 12 課：正式環境監察](../lesson-12-production-monitoring/README.md).
- 在以下課程中與代理程式間呼叫作比較： [第 7 課：A2A](../lesson-7-multi-agent-a2a/README.md).

## 資料來源

- [使用例行程序執行代理程式 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [託管代理程式的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->