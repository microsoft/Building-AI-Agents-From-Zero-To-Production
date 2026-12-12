# 課程 10：使用 routines 依排程或事件執行代理程式 (預覽版)

> **預覽.** Routines 和 `azd ai routine` 擴充功能目前為預覽版，內容可能變更。本課程已於 2026 年 12 月 10 日對照 Microsoft Learn 和正式服務進行確認 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前為止，您都是自行啟動每次代理程式執行。 **routine** 會在觸發條件發生時，指示 Microsoft Foundry 為您呼叫代理程式：在指定時間、依 cron 排程，或收到事件時。本課程將建立一個簡易的「站會摘要」代理程式，透過一次性 routine 和 cron routine 執行、檢視執行記錄，並刪除所有項目。

## 已驗證項目

| 部分 | 狀態 |
|------|--------|
| 離線測試 (`tests/test_routines.py`)：YAML 結構描述、cron 最短間隔、輔助程式邏輯、README 指令、不含識別碼 | 本機通過；CI 會在每個提取要求中執行這些測試 |
| 使用 Python SDK 建立代理程式和 routines；一次性 routine 和 `*/5` cron routine 都已觸發並完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 於 2026 年 12 月 10 日進行即時執行 |
| `azd ai routine create --file`, `show`, `delete` | 即時執行。 `list` 在 routines 存在時仍傳回「找不到任何 routine」；請使用 SDK `list` (請參閱 [疑難排解](#troubleshooting)) |
| 讀取 routine 執行的代理程式回覆 | **未驗證.** 執行記錄會提供一個 `response_id`，但在我們的測試中，從 Responses API 擷取該項目時傳回 404 |
| 事件觸發條件 (`github_issue`、Teams `custom`) | **未執行.** 需要 GitHub 或 Teams 連線；這裡僅根據 Learn 說明 |
| `azd ai routine update`、以及 `create` 搭配 `--trigger/--at/--time-zone` 旗標 | <strong>未進行即時執行</strong> |

## 學習目標

- 說明 routine 是什麼，以及它不是什麼。
- 選擇觸發條件 (一次性、週期性、事件) 並遵守其限制。
- 將 routine 寫成 YAML 檔案，或透過命令列或 Python 建立。
- 讀取執行記錄、暫停 routine，並 <strong>刪除它</strong> 以停止消耗權杖。

## 必要條件

- 課程 1-2 (提示詞代理程式) 而託管案例還需要 [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).
- 具備以下項目的 Microsoft Foundry 專案： `gpt-5.1` 部署，且位於 [支援的區域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (不包括 UK West、Switzerland West、Japan West、UAE North 或 Norway East).
- 專案上的 **Foundry User** 角色 (或更高權限) 。
- Python 3.12 以上版本、Azure CLI (`az login`) 以及 Azure Developer CLI (`azd`) 和 routines 擴充功能： `azd ext install azure.ai.routines`.

> **費用.** routine 會持續觸發，而每次觸發都會執行模型，直到您將其刪除。請刪除您建立的每個 routine。請先在腦中記住 [清理](#clean-up) 這個部分，而不是留到最後。

## 1. routine 是什麼

routine 是一項已儲存的規則： <strong>一個觸發條件</strong> 加上 <strong>一個動作</strong>. 觸發條件發生時，Foundry 會使用您儲存的輸入呼叫代理程式。routine 不是：

| 它不是 | 原因 |
|-----------|-----|
| 一次 [A2A](../lesson-7-multi-agent-a2a/README.md) 呼叫 | A2A 是一個代理程式在您等待時呼叫另一個代理程式。routine 沒有呼叫端：之後由平台擔任呼叫端。 |
| CI 工作或您電腦上的 cron | 它會在 Foundry 中以代理程式的身分執行，即使您的筆記型電腦已關機也一樣。 |
| 託管代理程式本身的迴圈 | 託管代理程式會在被呼叫時執行您的程式碼。routine 則決定 <em>何時</em> 呼叫它。只有託管代理程式能使用的提醒工具，則可讓代理程式自行排程。 |

### 觸發條件

| 觸發條件 `type` | 觸發時機 | 限制 |
|----------------|-------|--------|
| `schedule` | 依 5 欄 cron 運算式執行 | 每次執行間隔至少 5 分鐘 (服務會拒絕 `*/2 * * * *`); `time_zone` 必要的 (IANA 或 Windows 名稱) |
| `timer` | 在 ISO 8601 時間（含 UTC 時差）執行一次 | 僅執行一次；不會重複 |
| `github_issue` | 當 issue 開啟或關閉時 | 需要 GitHub 連線、擁有者、存放庫和 `issue_event` |
| `custom` (Teams) | 收到新的頻道訊息時 | 需要 Teams 連線和頻道詳細資料 |

### 動作、輸入和身分

- 動作是 `invoke_agent_responses_api` (Responses 通訊協定) 或 `invoke_agent_invocations_api`。目標名稱必須且只能使用以下其中一個： `agent_name` 或 `agent_endpoint_id`。提示詞代理程式和託管代理程式可使用；工作流程代理程式則不支援。
- `input` 是代理程式接收的內容。對於事件觸發條件，事件承載會取代它。
- 根據預設，routine 會以 <strong>代理程式的身分</strong>. `authorization.identity: creator` 以您的身分執行，但您只能在建立 routine 時設定此選項。
- 派送失敗時會重試 (最多 5 次)。當代理程式端點以 2xx 狀態碼接受呼叫時，執行就會標記為完成，而不是等代理程式完成工作後才標記。

### YAML 檔案或命令列？

| 使用 | 適用時機 |
|-----|------|
| YAML 檔案 (`--file`或 `manage_routines.py create FILE`) | 方便檢閱、可重複使用，並可納入原始碼控制 |
| 旗標 (`azd ai routine create --trigger ...`) | 快速實驗 |

**欄位名稱會因工具而異.** 位於 [`routines/`](../../../lesson-10-routines/routines) 的檔案使用 camelCase 名稱 `azd` 預期使用 (`cronExpression`, `timeZone`, `agentName`). `azd` 在我們的測試中，使用 snake_case 時遭到拒絕 `--file` 。REST API 和 Python SDK 使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 會為您轉換。

## 2. 建立目標代理程式

範例代理程式只包含指示：將幾則筆記整理成三個項目的站會摘要。設定端點，然後建立代理程式。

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

## 3. 預覽 routine，但不送出

`--dry-run` 會驗證檔案 (cron 最短間隔、時區、單一觸發條件、單一代理程式欄位) 並列印 SDK 要求本文。系統不會建立任何項目。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分鐘後執行一次

`--run-in-minutes` 會將檔案中的佔位日期替換為「現在加上 N 分鐘」的 UTC 時間。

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

建立後不久， `runs` 就已顯示一筆執行記錄， `Running` 處於 `queued`階段。時間經過後再次執行：狀態會變成 `Finished` / `completed`，並顯示 `attempt_source` `timer_delivery`、 `response_id` 以及 `task_id`。在我們的測試中，執行在觸發時間後約一秒結束。

使用 `dispatch`隨選觸發 routine；輸入僅適用於這次執行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 依排程執行，然後暫停

建立每週例行 routine，列出它，接著停用並重新啟用。停用的 routine 絕不會觸發。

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

這兩個 `*.disabled.yaml` 檔案會建立 routines，分別是 `enabled: false`：週五總結，以及使用 `authorization.identity: creator`的 routine。建立時先停用，使用 `show`讀取它們，並只在您確定要啟用時才啟用。

## 6. 使用 `azd`

`azd` 讀取相同的檔案。這些命令需要專案端點 (`-p`或 `azd ai project set`) 以及已登入的 `az` 工作階段。在速度較慢的電腦上，第一次呼叫可能會因登入錯誤而失敗，直到 Azure CLI 權杖已快取為止；請先執行 `az account get-access-token` 一次，然後重試。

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

旗標適合用於快速實驗，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。觸發條件類型、動作類型和派送身分只能在建立時設定； `update` 則會變更其他設定。請執行 `azd ai routine create --help` 查看完整清單。

## 清理

先刪除 **routines，再刪除代理程式**. 留下未刪除的 routine，會讓它持續呼叫已不存在的代理程式；若代理程式仍存在，則會持續消耗權杖。若指定的名稱從未建立，系統只會回報「找不到」。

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

`list` 在刪除代理程式之前，應該看不到任何您建立的項目。

## 測試離線部分

在存放庫根目錄執行： `python -m unittest discover -v -s tests -p test_routines.py`。此操作不需要 Azure 存取權。

## 疑難排解

| 症狀 | 原因與修正方式 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 間隔不到 5 分鐘。請使用 `*/5` 或更長的間隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 您在 `azd` 建立命令中提供了 snake_case 檔案。請使用 camelCase，或改用 `manage_routines.py`. |
| `azd` 時發生錯誤 `AzureDeveloperCLICredential: exit status 1` | 權杖擷取速度較慢。請執行 `az` 一次，然後重試。 `az account get-access-token` 表示「找不到任何 routine」 |
| `azd ai routine list` 在 1.0.0 版中遇過此情況，當時服務中確實有 routines。請使用 | 一次性 routine 從未觸發 `python manage_routines.py list`. |
| 時間已過、沒有 UTC 時差，或 routine 已停用。 | `at` 擷取執行記錄的 |
| 時發生 404 `response_id` | 我們的測試中遇過此情況；請改從 `runs` 讀取執行記錄。 |
| 權限錯誤 | 您需要在專案上具備 Foundry User 或更高權限。 |

## 後續步驟

- 在 [課程 12：正式環境監控](../lesson-12-production-monitoring/README.md).
- 中監控 routine 執行、費用和失敗情況。 [請參閱](../lesson-7-multi-agent-a2a/README.md).

## 比較代理程式對代理程式的呼叫

- [使用 routines 執行代理程式 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [託管代理程式的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->