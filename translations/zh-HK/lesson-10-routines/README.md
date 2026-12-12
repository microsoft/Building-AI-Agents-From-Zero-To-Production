# 課堂 10：使用例行程序按排程或事件執行代理程式 (預覽版)

> **預覽版.** 例行程序及 `azd ai routine` 擴充功能仍處於預覽階段，內容可能會有所變更。本課堂已於 2026 年 12 月 10 日根據 Microsoft Learn 和即時服務核實 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前為止，你一直要自行啟動每次代理程式執行。 <strong>例行程序</strong> 會在觸發條件生效時指示 Microsoft Foundry 為你呼叫代理程式：可按指定時間、cron 排程，或在收到事件時觸發。本課堂會建立一個簡單的「站會摘要」代理程式，透過一次性例行程序和 cron 例行程序執行，檢視執行記錄，然後刪除所有內容。

## 已核實項目

| 部分 | 狀態 |
|------|--------|
| 離線測試 (`tests/test_routines.py`)：YAML 結構描述、cron 最短間隔、輔助程式邏輯、README 指令，以及不含識別碼 | 本機測試通過；CI 會在每個提取要求上執行這些測試 |
| 使用 Python SDK 建立代理程式和例行程序；一次性例行程序和 `*/5` cron 例行程序均已觸發並完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 於 2026 年 12 月 10 日進行即時執行 |
| `azd ai routine create --file`, `show`, `delete` | 即時執行。 `list` 在例行程序仍存在時回傳「找不到例行程序」；請使用 SDK `list` (參閱 [疑難排解](#troubleshooting)) |
| 讀取例行程序執行的代理程式回覆 | **未核實.** 執行記錄會提供 `response_id`，但在我們的測試中，從 Responses API 擷取該記錄時回傳了 404 |
| 事件觸發條件 (`github_issue`、Teams `custom`) | **未執行.** 需要 GitHub 或 Teams 連線；本課堂只根據 Learn 作介紹 |
| `azd ai routine update`、以及 `create` 連同 `--trigger/--at/--time-zone` 旗標 | <strong>未進行即時測試</strong> |

## 學習目標

- 說明甚麼是例行程序，以及它不是甚麼。
- 選擇觸發條件 (一次性、定期、事件) 並了解其限制。
- 以 YAML 檔案編寫例行程序，或從命令列或 Python 建立。
- 讀取執行記錄、暫停例行程序，以及 <strong>刪除它</strong> 以停止消耗 token。

## 先決條件

- 課堂 1-2 (提示代理程式) 以及在託管情況下， [課堂 4](../lesson-4-agentdeployment/README.md) 和 [課堂 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry 專案，並具備一個 `gpt-5.1` 部署，且位於 [支援的區域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (不包括 UK West、Switzerland West、Japan West、UAE North 或 Norway East).
- 專案上的 **Foundry User** 角色 (或更高權限) 。
- Python 3.12+、Azure CLI (`az login`) 及 Azure Developer CLI (`azd`) 並安裝 routines 擴充功能： `azd ext install azure.ai.routines`.

> **費用.** 例行程序會持續觸發，而每次觸發都會執行模型，直至你將其刪除。請刪除你建立的所有例行程序。 [清理](#clean-up) 部分應該最先記在心上，而不是留到最後。

## 1. 甚麼是例行程序

例行程序是一條已儲存的規則： <strong>一個觸發條件</strong> 加上 <strong>一個動作</strong>. 觸發條件生效時，Foundry 會使用你儲存的輸入呼叫代理程式。例行程序並不是：

| 它不是 | 原因 |
|-----------|-----|
| 一次 [A2A](../lesson-7-multi-agent-a2a/README.md) 呼叫 | A2A 是一個代理程式在你等待期間呼叫另一個代理程式。例行程序沒有呼叫方：稍後由平台充當呼叫方。 |
| CI 工作或你電腦上的 cron | 它會在 Foundry 中以代理程式的身分執行，即使你的手提電腦已關機也一樣。 |
| 託管代理程式本身的循環 | 託管代理程式會在收到呼叫時執行你的程式碼。例行程序則決定 <em>何時</em> 呼叫它。僅供託管代理程式使用的提醒工具，則可讓代理程式自行排程。 |

### 觸發條件

| 觸發條件 `type` | 觸發時機 | 限制 |
|----------------|-------|--------|
| `schedule` | 根據 5 欄 cron 運算式 | 兩次執行之間至少相隔 5 分鐘 (服務會拒絕 `*/2 * * * *`); `time_zone` 必須提供 (IANA 或 Windows 名稱) |
| `timer` | 在 ISO 8601 時間指定的一次性時間，並包含 UTC 時差 | 只執行一次；不會重複 |
| `github_issue` | 當問題開啟或關閉時 | 需要 GitHub 連線、擁有人、存放庫及 `issue_event` |
| `custom` (Teams) | 收到新的頻道訊息時 | 需要 Teams 連線及頻道詳細資料 |

### 動作、輸入及身分

- 動作為 `invoke_agent_responses_api` (Responses 通訊協定) 或 `invoke_agent_invocations_api`。使用以下其中一項，並且只可有一項，來指定目標 `agent_name` 或 `agent_endpoint_id`。提示代理程式和託管代理程式均適用；工作流程代理程式則不適用。
- `input` 是代理程式接收的內容。對於事件觸發條件，事件承載資料會取代它。
- 預設情況下，例行程序會以 <strong>代理程式的身分</strong>. `authorization.identity: creator` 則會以你的身分執行，但你只能在建立例行程序時設定此項。
- 失敗的派送會重試 (最多 5 次)。當代理程式端點以 2xx 狀態接受呼叫時，執行便會標記為完成，而不是等到代理程式完成工作才標記。

### 使用 YAML 檔案還是命令列？

| 使用 | 適用情況 |
|-----|------|
| YAML 檔案 (`--file`，或 `manage_routines.py create FILE`) | 方便審閱、可重複使用，亦可納入原始碼控制 |
| 旗標 (`azd ai routine create --trigger ...`) | 快速實驗 |

**不同工具的欄位名稱各有不同.** 中的檔案 [`routines/`](../../../lesson-10-routines/routines) 使用 camelCase 名稱 `azd` 需要 (`cronExpression`, `timeZone`, `agentName`). `azd` 會被拒絕 snake_case 在 `--file` 我們的測試中。REST API 和 Python SDK 使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 會為你轉換。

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

## 3. 預覽例行程序，但不傳送

`--dry-run` 會驗證檔案 (cron 最短間隔、時區、單一觸發條件、單一代理程式欄位) 並列印 SDK 主體。系統不會建立任何內容。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分鐘後執行一次

`--run-in-minutes` 會以「UTC 時間的現在加 N 分鐘」取代檔案中的佔位日期。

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

建立後， `runs` 已顯示一次執行記錄， `Running` 處於階段 `queued`。時間過後再執行一次：狀態會變成 `Finished` / `completed`，並附有 `attempt_source` `timer_delivery`、一個 `response_id` 以及一個 `task_id`。在我們的測試中，執行在觸發時間後約一秒便結束。

使用以下指令按需觸發例行程序： `dispatch`；輸入只會套用於這次執行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 按排程執行，然後暫停

建立工作日例行程序、列出它，然後停用並重新啟用。已停用的例行程序不會觸發。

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

兩個 `*.disabled.yaml` 檔案會顯示使用以下項目建立的例行程序： `enabled: false`：一個星期五總結，以及一個使用 `authorization.identity: creator`的例行程序。先以停用狀態建立，再使用 `show`讀取，並只在你確定要啟用時才啟用。

## 6. 使用以下工具執行相同操作： `azd`

`azd` 會讀取相同的檔案。這些指令需要專案端點 (`-p`，或 `azd ai project set`) 以及已登入的 `az` 工作階段。若電腦速度較慢，快取 Azure CLI token 之前，首次呼叫可能會因登入錯誤而失敗；先執行 `az account get-access-token` 一次，然後重試。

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

旗標適用於快速實驗，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。觸發條件類型、動作類型及派送身分只能在建立時設定； `update` 則會變更其餘設定。執行 `azd ai routine create --help` 以查看完整清單。

## 清理

先刪除 **例行程序，再刪除代理程式**. 若留下例行程序，它會繼續觸發已不存在的代理程式；若代理程式仍存在，它則會繼續消耗 token。從未建立的名稱只會顯示「找不到」。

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

`list` 在刪除代理程式前，應該不會顯示任何屬於你的項目。

## 測試離線部分

在存放庫根目錄執行： `python -m unittest discover -v -s tests -p test_routines.py`。此操作不需要存取 Azure。

## 疑難排解

| 症狀 | 原因及修正方法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 間隔少於 5 分鐘。請使用 `*/5` 或更長的間隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 你為 `azd` create 指令提供了 snake_case 檔案。請使用 camelCase，或使用 `manage_routines.py`. |
| `azd` 時失敗，並顯示 `AzureDeveloperCLICredential: exit status 1` | 緩慢的 `az` token 擷取。執行 `az account get-access-token` 一次，然後重試。 |
| `azd ai routine list` 顯示「找不到例行程序」 | 在服務中仍有例行程序時，於 1.0.0 版本遇到此情況。請使用 `python manage_routines.py list`. |
| 一次性例行程序從未觸發 | `at` 時間已過、沒有 UTC 時差，或例行程序已停用。 |
| 擷取執行的 `response_id` | 在我們的測試中遇到；請改為從 `runs` 讀取執行記錄。 |
| 權限錯誤 | 你需要在專案上具備 Foundry User 或更高權限。 |

## 後續步驟

- 在以下課堂查看例行程序執行、費用及失敗情況 [課堂 12：正式環境監控](../lesson-12-production-monitoring/README.md).
- 在以下課堂比較代理程式對代理程式的呼叫 [課堂 7：A2A](../lesson-7-multi-agent-a2a/README.md).

## 資料來源

- [使用例行程序執行代理程式 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [託管代理程式的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->