# 課程 10：使用 routines 按排程或事件執行代理程式 (預覽版)

> **預覽版.** Routines 和 `azd ai routine` extension 仍處於預覽階段，內容可能會變更。本課程已於 2026 年 12 月 10 日根據 Microsoft Learn 和即時服務核對 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前為止，你都是自行啟動每次代理程式執行。 **Routine** 會在觸發條件發生時，指示 Microsoft Foundry 為你呼叫代理程式：可在指定時間、按 cron 排程，或在收到事件時觸發。本課程會建立一個簡單的「站立會議摘要」代理程式，透過一次性 routine 和 cron routine 執行、檢視執行記錄，並刪除所有內容。

## 已驗證的項目

| 部分 | 狀態 |
|------|--------|
| 離線測試 (`tests/test_routines.py`)：YAML 結構描述、cron 最短間隔、輔助程式邏輯、README 指令、不含識別碼 | 本機測試通過；CI 會在每個 pull request 上執行這些測試 |
| 使用 Python SDK 建立代理程式和 routines；一次性 routine 和 `*/5` cron routine 都已觸發並完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 於 2026 年 12 月 10 日即時執行 |
| `azd ai routine create --file`, `show`, `delete` | 即時執行。 `list` 在 routines 存在時仍傳回「No routines found」；請使用 SDK `list` (參閱 [疑難排解](#troubleshooting)) |
| 讀取 routine 執行的代理程式回覆 | **未驗證.** 執行記錄提供 `response_id`，但在我們的測試中，從 Responses API 擷取時傳回 404 |
| 事件觸發條件 (`github_issue`Teams `custom`) | **未執行.** 需要 GitHub 或 Teams 連線；此處僅根據 Learn 說明 |
| `azd ai routine update`、以及 `create` 搭配 `--trigger/--at/--time-zone` 旗標 | <strong>未即時執行</strong> |

## 學習目標

- 說明 routine 是甚麼，以及它不是甚麼。
- 選擇觸發條件 (一次性、定期、事件) 並遵守其限制。
- 將 routine 撰寫為 YAML 檔案，或從命令列或 Python 建立。
- 讀取執行記錄、暫停 routine，並 <strong>刪除它</strong> 以停止消耗 token。

## 先決條件

- 課程 1–2 (提示代理程式) 而且，若要使用代管方案，還需 [課程 4](../lesson-4-agentdeployment/README.md) 和 [課程 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry 專案，並具備 `gpt-5.1` 部署，且位於 [支援的區域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (英國西部、瑞士西部、日本西部、阿聯酋北部或挪威東部除外).
- 專案上具有 **Foundry User** 角色 (或更高權限) 。
- Python 3.12+、Azure CLI (`az login`) 和 Azure Developer CLI (`azd`) 並安裝 routines 擴充功能： `azd ext install azure.ai.routines`.

> **成本.** Routine 會持續觸發，而每次觸發都會執行模型，直到你將它刪除。請刪除你建立的每個 routine。請先把 [清理](#clean-up) 放在心上，而不是留待最後。

## 1. 甚麼是 routine

Routine 是一項已儲存的規則： <strong>一個觸發條件</strong> 加上 <strong>一個動作</strong>. 觸發條件發生時，Foundry 會使用你儲存的輸入呼叫代理程式。Routine 並不是：

| 並非 | 原因 |
|-----------|-----|
| 一次 [A2A](../lesson-7-multi-agent-a2a/README.md) 呼叫 | A2A 是一個代理程式在你等待期間呼叫另一個代理程式。Routine 沒有呼叫者：平台會在稍後充當呼叫者。 |
| CI 工作或你電腦上的 cron | 它會在 Foundry 中以代理程式的身分執行，即使你的手提電腦已關機也一樣。 |
| 代管代理程式本身的迴圈 | 代管代理程式在被呼叫時會執行你的程式碼。Routine 則決定 <em>何時</em> 呼叫它。僅供代管代理程式使用的提醒工具，則可讓代理程式自行排程。 |

### 觸發條件

| 觸發條件 `type` | 觸發時機 | 限制 |
|----------------|-------|--------|
| `schedule` | 使用 5 欄 cron 運算式 | 兩次執行至少相隔 5 分鐘 (服務會拒絕 `*/2 * * * *`); `time_zone` 必須提供 (IANA 或 Windows 名稱) |
| `timer` | 在 ISO 8601 時間及 UTC 時差指定的時間執行一次 | 只執行一次；不會重複 |
| `github_issue` | 問題開啟或關閉時 | 需要 GitHub 連線、擁有者、存放庫及 `issue_event` |
| `custom` (Teams) | 有新頻道訊息時 | 需要 Teams 連線和頻道詳細資料 |

### 動作、輸入和身分

- 動作採用 `invoke_agent_responses_api` (Responses 通訊協定) 或 `invoke_agent_invocations_api`。目標名稱必須恰好使用以下其中一項 `agent_name` 或 `agent_endpoint_id`。提示代理程式和代管代理程式均可使用；工作流程代理程式則不適用。
- `input` 是代理程式收到的內容。對於事件觸發條件，事件承載資料會取代它。
- 根據預設，routine 會以 <strong>代理程式的身分</strong>. `authorization.identity: creator` 執行；但只有在建立 routine 時才能將它設為以你的身分執行。
- 失敗的派送會重試 (最多 5 次)。當代理程式端點以 2xx 狀態接受呼叫時，執行便會標記為已完成，而不是等代理程式完成工作後才標記。

### 使用 YAML 檔案還是命令列？

| 使用 | 適用情況 |
|-----|------|
| YAML 檔案 (`--file`，或 `manage_routines.py create FILE`) | 可供檢閱、可重複使用，並可納入原始碼控制 |
| 旗標 (`azd ai routine create --trigger ...`) | 快速實驗 |

**欄位名稱會因工具而異.** 中的檔案 [`routines/`](../../../lesson-10-routines/routines) 使用 camelCase 名稱 `azd` 要求使用 (`cronExpression`, `timeZone`, `agentName`). `azd` 在測試中遭到拒絕 snake_case 在 `--file` 。REST API 和 Python SDK 使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 會為你轉換。

## 2. 建立目標代理程式

範例代理程式只有指示：將幾則筆記整理成三點站立會議摘要。設定端點，然後建立代理程式。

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

## 3. 預覽 routine，但不傳送

`--dry-run` 會驗證檔案 (cron 最短間隔、時區、單一觸發條件、單一代理程式欄位) 並列印 SDK 主體。系統不會建立任何項目。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分鐘後執行一次

`--run-in-minutes` 會以「現在加上 N 分鐘」的 UTC 時間，取代檔案中的佔位日期。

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

建立後不久， `runs` 已會顯示一次執行， `Running` 處於 `queued`階段。時間過後再執行一次：狀態會變成 `Finished` / `completed`，並顯示 `attempt_source` `timer_delivery`、 `response_id` 和 `task_id`。在我們的測試中，執行在觸發時間約一秒後結束。

使用以下指令隨選觸發 routine `dispatch`；輸入只適用於這次執行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 按排程執行，然後暫停

建立工作日 routine、列出它，然後停用再重新啟用。停用的 routine 永遠不會觸發。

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

兩個 `*.disabled.yaml` 檔案展示使用 `enabled: false`建立的 routines：一個星期五總結，以及一個使用 `authorization.identity: creator`的 routine。建立時先停用它們，使用 `show`讀取它們，並只在有意啟用時才啟用。

## 6. 使用 `azd`

`azd` 會讀取相同的檔案。這些指令需要專案端點 (`-p`，或 `azd ai project set`) 以及已登入的 `az` 工作階段。在速度較慢的電腦上，第一次呼叫可能會因尚未快取 Azure CLI token 而出現登入錯誤；請執行 `az account get-access-token` 一次，然後重試。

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

旗標適合用於快速實驗，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。觸發條件類型、動作類型和派送身分只能在建立時設定； `update` 可變更其餘設定。執行 `azd ai routine create --help` 以查看完整清單。

## 清理

先刪除 **routines，然後刪除代理程式**. 若留下 routine，它會繼續觸發已不存在的代理程式；若代理程式仍在，則會繼續消耗 token。從未建立的名稱只會回報「not found」。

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

`list` 在刪除代理程式之前，應確認其中沒有任何屬於你的項目。

## 測試離線部分

在存放庫根目錄執行： `python -m unittest discover -v -s tests -p test_routines.py`。此操作不需要 Azure 存取權。

## 疑難排解

| 症狀 | 原因及修正方法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 間隔少於 5 分鐘。請使用 `*/5` 或更長的間隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 你在 `azd` create 指令中提供了 snake_case 檔案。請使用 camelCase，或改用 `manage_routines.py`. |
| `azd` 時出現 `AzureDeveloperCLICredential: exit status 1` | 緩慢的 `az` token 擷取。請先執行 `az account get-access-token` 一次，然後重試。 |
| `azd ai routine list` 顯示「No routines found」 | 在 1.0.0 中曾出現此情況，當時服務中有 routines。請使用 `python manage_routines.py list`. |
| 一次性 routine 永不觸發 | `at` 時間已過、沒有 UTC 時差，或 routine 已停用。 |
| 擷取執行記錄時出現 404 `response_id` | 在我們的測試中曾出現；請改為從 `runs` 讀取執行記錄。 |
| 權限錯誤 | 你需要在專案上具有 Foundry User 或更高權限。 |

## 後續步驟

- 在以下位置監察 routine 執行、成本和失敗情況： [課程 12：正式環境監察](../lesson-12-production-monitoring/README.md).
- 在以下課程中比較代理程式對代理程式呼叫： [課程 7：A2A](../lesson-7-multi-agent-a2a/README.md).

## 資料來源

- [使用 routines 執行代理程式 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [代管代理程式的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->