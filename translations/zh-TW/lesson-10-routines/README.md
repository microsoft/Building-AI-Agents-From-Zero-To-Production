# 課程 10：使用 routines 依排程或事件執行代理程式 (預覽版)

> **預覽版.** Routines 和 `azd ai routine` 擴充功能目前處於預覽版，內容可能有所變更。本課程已於 2026 年 12 月 10 日根據 Microsoft Learn 和正式服務進行檢查 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前為止，您都是自行啟動每次代理程式執行作業。 <strong>例行程序</strong> 會在觸發條件成立時，指示 Microsoft Foundry 為您叫用代理程式：可在指定時間、依 cron 排程，或在收到事件時叫用。在本課程中，您將建立一個簡單的「每日站會摘要」代理程式，透過一次性例行程序和 cron 例行程序執行、檢視執行記錄，並刪除所有項目。

## 已驗證項目

| 部分 | 狀態 |
|------|--------|
| 離線測試 (`tests/test_routines.py`)：YAML 結構描述、cron 最短間隔、輔助程式邏輯、README 指令、不含識別碼 | 本機測試通過；CI 會在每個提取要求中執行這些測試 |
| 使用 Python SDK 建立代理程式和例行程序；一次性例行程序和 `*/5` cron 例行程序都已觸發並完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 於 2026 年 12 月 10 日進行實際執行 |
| `azd ai routine create --file`, `show`, `delete` | 實際執行。 `list` 在例行程序存在時，仍傳回「找不到例行程序」；請使用 SDK `list` (請參閱 [疑難排解](#troubleshooting)) |
| 讀取例行程序執行作業的代理程式回覆 | **未驗證.** 執行記錄會提供 `response_id`，但在我們的測試中，從 Responses API 擷取該記錄時傳回 404 |
| 事件觸發程序 (`github_issue`、Teams `custom`) | **未執行.** 這些功能需要 GitHub 或 Teams 連線；此處僅根據 Learn 說明 |
| `azd ai routine update`，以及 `create` 搭配 `--trigger/--at/--time-zone` 旗標 | <strong>未進行實際執行</strong> |

## 學習目標

- 說明例行程序是什麼，以及它不是什麼。
- 選擇觸發程序 (一次性、週期性、事件) 並遵守其限制。
- 以 YAML 檔案撰寫例行程序，或從命令列或 Python 建立。
- 讀取執行歷程記錄、暫停例行程序，並 <strong>將其刪除</strong> 以停止消耗權杖。

## 必要條件

- 課程 1-2 (提示代理程式) 以及，若使用託管案例， [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).
- 具有下列項目的 Microsoft Foundry 專案： `gpt-5.1` 部署，且位於 [支援的區域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (不包括 UK West、Switzerland West、Japan West、UAE North 或 Norway East).
- 專案上具有 **Foundry User** 角色 (或更高權限) 。
- Python 3.12 以上版本、Azure CLI (`az login`) 以及 Azure Developer CLI (`azd`) 並安裝 routines 擴充功能： `azd ext install azure.ai.routines`.

> **費用.** 例行程序會持續觸發，而每次觸發都會執行模型，直到您將其刪除為止。請刪除您建立的每個例行程序。 [清除](#clean-up) 請把這個步驟放在心上，而不是留到最後才想起。

## 1. 什麼是例行程序

例行程序是儲存的規則： <strong>一個觸發程序</strong> 加上 <strong>一個動作</strong>. 觸發條件成立時，Foundry 會使用您儲存的輸入呼叫代理程式。例行程序並不是：

| 它不是 | 原因 |
|-----------|-----|
| 一個 [A2A](../lesson-7-multi-agent-a2a/README.md) 呼叫 | A2A 是一個代理程式在您等待時呼叫另一個代理程式。例行程序沒有呼叫端：稍後由平台充當呼叫端。 |
| CI 工作或您電腦上的 cron | 它會在 Foundry 中以代理程式的身分執行，即使您的筆記型電腦已關機也一樣。 |
| 託管代理程式本身的迴圈 | 託管代理程式會在收到呼叫時執行您的程式碼。例行程序則決定 <em>何時</em> 呼叫它。僅限託管代理程式使用的提醒工具可讓代理程式自行排程。 |

### 觸發程序

| 觸發程序 `type` | 觸發時機 | 限制 |
|----------------|-------|--------|
| `schedule` | 使用 5 欄位 cron 運算式 | 每次執行至少間隔 5 分鐘 (服務會拒絕 `*/2 * * * *`); `time_zone` 必要的 (IANA 或 Windows 名稱) |
| `timer` | 在帶有 UTC 時差的 ISO 8601 時間執行一次 | 僅執行一次；不會重複 |
| `github_issue` | 問題開啟或關閉時 | 需要 GitHub 連線、擁有者、存放庫和 `issue_event` |
| `custom` (Teams) | 有新的頻道訊息時 | 需要 Teams 連線和頻道詳細資料 |

### 動作、輸入和身分識別

- 動作是 `invoke_agent_responses_api` (Responses 通訊協定) 或 `invoke_agent_invocations_api`。目標名稱必須且只能使用以下其中一個 `agent_name` 或 `agent_endpoint_id`。提示代理程式和託管代理程式可用；工作流程代理程式不可用。
- `input` 是代理程式收到的內容。對於事件觸發程序，事件承載會取代它。
- 根據預設，例行程序會以 <strong>代理程式的身分</strong>. `authorization.identity: creator` 執行，但您只能在建立例行程序時設定此選項。
- 失敗的派送會重試 (最多 5 次)。當代理程式端點以 2xx 狀態碼接受呼叫時，執行作業就會標記為完成，而不是等到代理程式完成工作才標記。

### 使用 YAML 檔案還是命令列？

| 使用 | 適用時機 |
|-----|------|
| YAML 檔案 (`--file`，或 `manage_routines.py create FILE`) | 可供檢閱、可重複使用，並可納入原始碼控制 |
| 旗標 (`azd ai routine create --trigger ...`) | 快速實驗 |

**欄位名稱因工具而異.** 中的檔案 [`routines/`](../../../lesson-10-routines/routines) 使用 camelCase 名稱 `azd` 預期使用 (`cronExpression`, `timeZone`, `agentName`). `azd` 在我們的測試中遭到拒絕 snake_case 採用 `--file` 。REST API 和 Python SDK 則使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 會為您轉換。

## 2. 建立目標代理程式

範例代理程式僅包含指示：將幾則筆記整理成三個項目的每日站會摘要。設定端點，然後建立代理程式。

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

## 3. 預覽例行程序，但不傳送

`--dry-run` 會驗證檔案 (cron 最短間隔、時區、單一觸發程序、單一代理程式欄位) 並列印 SDK 主體。系統不會建立任何項目。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分鐘後執行一次

`--run-in-minutes` 會以 UTC 的「現在時間加 N 分鐘」取代檔案中的佔位日期。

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

建立後立即， `runs` 就會顯示一筆執行記錄， `Running` 其階段為 `queued`。時間到後再次檢查：它會變成 `Finished` / `completed`，並顯示 `attempt_source` `timer_delivery`、 `response_id` 以及 `task_id`。在我們的測試中，執行作業在觸發時間後約一秒結束。

使用以下指令隨選觸發例行程序 `dispatch`；輸入內容僅適用於這次執行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 依排程執行，然後暫停

建立工作日例行程序、列出它，接著停用並重新啟用。停用的例行程序絕不會觸發。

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

這兩個 `*.disabled.yaml` 檔案會顯示使用以下方式建立的例行程序 `enabled: false`：一個是週五摘要，另一個使用 `authorization.identity: creator`。先停用狀態建立它們，再使用以下指令讀取 `show`，並只在確定要啟用時才啟用。

## 6. 使用相同方式搭配 `azd`

`azd` 讀取相同的檔案。這些指令需要專案端點 (`-p`，或 `azd ai project set`) 以及已登入的 `az` 工作階段。在速度較慢的電腦上，第一次呼叫可能會因登入錯誤而失敗，直到 Azure CLI 權杖已快取為止；請執行 `az account get-access-token` 一次後再重試。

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

旗標適合快速實驗，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。觸發程序類型、動作類型和派送身分識別只能在建立時設定； `update` 會變更其餘設定。請執行 `azd ai routine create --help` 以查看完整清單。

## 清除

先刪除 **例行程序，再刪除代理程式**. 留下的例行程序會持續觸發並呼叫已不存在的代理程式；若代理程式仍存在，則會持續消耗權杖。從未建立的名稱只會回報「找不到」。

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

`list` 在刪除代理程式之前，應該不會顯示任何您建立的項目。

## 測試離線部分

在存放庫根目錄中執行： `python -m unittest discover -v -s tests -p test_routines.py`。此測試不需要存取 Azure。

## 疑難排解

| 症狀 | 原因與修正方式 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 間隔短於 5 分鐘。請使用 `*/5` 或更長的間隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 您在 `azd` 建立指令中提供了 snake_case 檔案。請使用 camelCase，或改用以下方式建立： `manage_routines.py`. |
| `azd` 執行失敗，並顯示 `AzureDeveloperCLICredential: exit status 1` | 權杖擷取速度緩慢。請執行 `az` 一次，然後重試。 `az account get-access-token` 一次，然後重試。 |
| `azd ai routine list` 顯示「找不到例行程序」 | 在 1.0.0 版中曾發生此情況，當時服務中確實有例行程序。請使用 `python manage_routines.py list`. |
| 一次性例行程序從未觸發 | `at` 時間已過、沒有 UTC 時差，或例行程序已停用。 |
| 擷取執行記錄時發生 404 `response_id` | 我們的測試中曾發生此情況；請改為從以下位置讀取執行記錄： `runs` 。 |
| 權限錯誤 | 您需要在專案上具有 Foundry User 或更高權限。 |

## 後續步驟

- 在以下位置監控例行程序執行、費用和失敗情況： [課程 12：正式環境監控](../lesson-12-production-monitoring/README.md).
- 請參閱以下內容，比較代理程式對代理程式呼叫： [課程 7：A2A](../lesson-7-multi-agent-a2a/README.md).

## 來源

- [使用 routines 執行代理程式 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [託管代理程式的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->