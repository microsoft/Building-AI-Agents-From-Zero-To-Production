# 第 12 課：在正式環境中監控代理程式 (追蹤、KQL、持續評估)

> **狀態:** 已於 2026 年 12 月 10 日檢查。伺服器端追蹤已正式推出；用戶端
> 追蹤、持續評估和評估警示目前皆為 **(預覽)**. 已執行的步驟
> 對即時 Microsoft Foundry 專案執行的項目列於 <strong>驗證內容</strong>.

[第 3 課](../lesson-3-agent-evals/README.md) 教你在推出前評估代理程式，並
介紹了可觀測性。本課將說明 <strong>推出後</strong>: 如何了解實際使用者
的體驗、速度與費用，以及品質是否逐漸下降，而不必手動閱讀記錄。

## 你將學到

- 將工作區型 **Application Insights** 資源連線至 Foundry 專案，讓每次代理程式執行都產生追蹤資料。
- 新增 <strong>用戶端追蹤</strong> (預覽) 讓你自己的程式碼與代理程式執行共用一個追蹤 ID。
- 使用以下項目查詢遙測資料： **KQL**: 最近的執行、延遲百分位數、錯誤率、Token 使用量與費用。
- 附加 <strong>持續評估規則</strong> (預覽) 讓系統自動為部分即時回應評分，然後檢視分數。
- 了解 `azd ai agent monitor` 的作用 (僅適用於代管代理程式) 以及警示的用途。

## 先決條件

- 已完成第 1 至 3 課；有一個含有 `gpt-5.1` 部署的 Microsoft Foundry 專案； `az login` 已完成。
- Python 3.12 以上版本，以及 `pip install -r requirements.txt` 位於存放庫根目錄，並且
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 具有建立 Application Insights 資源和 Log Analytics 工作區的權限， **Log Analytics Reader**
  角色，可在這些資源上執行查詢；以及 **Foundry User** 角色，指派給專案的受控識別 (評估規則需要此權限).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填入預留位置。

## 1. 將 Application Insights 連線至專案

建立 Log Analytics 工作區和工作區型 Application Insights 資源，然後將其連線：
在 Foundry 入口網站中選擇 **作業 > 管理** (或 **建置 > 代理程式 > 追蹤**) ，然後 <strong>連線</strong> 一項
Application Insights 資源。接著，提示代理程式和代管代理程式的伺服器端追蹤就會自動傳送；
不必新增任何程式碼。

在入口網站中只需按一下即可完成。若要以指令碼執行，請使用 `az`建立資源，然後新增專案
類別的連線 `AppInsights` (此連線是 ARM 中專案的子項目):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

將連線字串放入 `.env` 作為 `APPLICATIONINSIGHTS_CONNECTION_STRING` 並將元件的 ARM ID 設為
`APPINSIGHTS_RESOURCE_ID`。建立 App Insights 資源時也會在你的資源群組中建立 *Failure Anomalies* 智慧型偵測器
警示規則；請記得在 [清除](#clean-up).

## 2. 建立代理程式並發出追蹤資料

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (用戶端追蹤、 <strong>預覽</strong>) 會設定 Azure Monitor 匯出工具、透過專案 Responses 端點提出三個
問題，並列印 **追蹤 ID**. 要求必須透過
含有 `agent_reference`的專案端點傳送，否則持續評估將無法看到這些要求。
除非你傳入 **，否則提示和回答** 不會 `--record-content`被記錄；僅在開發時使用。
`--entra-auth` 使用你的 Entra 身分，而非連線字串金鑰進行匯出 (未經即時驗證).

遙測資料需要幾分鐘才會出現在 Application Insights 中。等待一次，然後再查詢。剛
連線 Application Insights 後，服務可能需要幾分鐘才會開始將伺服器端跨度路由至其中：
在即時檢查中，連線後立即傳送的前三次執行只產生了用戶端跨度，而
稍後傳送的執行則同時產生兩者。如果缺少伺服器端跨度，請稍等片刻後再提出更多問題。

## 3. 使用 KQL 查詢遙測資料

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

上述價格為預留值；請使用 Foundry 定價頁面上的最新數值。
代理程式跨度會寫入 `dependencies` 資料表。查詢使用的欄位皆在即時執行中觀察到：

| 中的欄位 `customDimensions` | 意義 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生跨度的代理程式及其版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型，以及實際回應的模型 (回應包含日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的 Token 數，位於 `chat` 跨度中 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤與對話或回應建立關聯 |

有兩件事常讓人感到意外：

- **每次執行會出現兩次.** 服務會發出 `invoke_agent <name>:<version>` 而且啟用用戶端追蹤時，
  你的程序也會發出 `invoke_agent <name>`。服務跨度具有 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只會保留該項，因此每次執行只會計算一次。
- <strong>模型名稱會帶有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此請依模型分組，而非依部署名稱分組。

即時執行中觀察到 (3 個問題): `chat` p50 約為 1.7 秒，服務端 `invoke_agent` p50 約為 2.5 秒，且
輸入 Token 266 個、輸出 Token 505 個。由於沒有發生失敗，錯誤查詢沒有傳回任何資料列。工具呼叫
失敗查詢 (`execute_tool`) 的撰寫方式相同，但 <strong>未經即時驗證</strong>: 此示範代理程式沒有工具。

## 4. 使用持續評估為即時流量評分 (預覽)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

規則會在 `responseCompleted`觸發，並抽樣一定百分比的回應 (`--sampling-rate`) 且以
`--max-hourly-runs` (限制費用；服務預設值為每小時 100 次執行)。每個抽樣回應都會成為一個評估
執行項目，並由評估器評分 (預設為關聯性、任務遵循度、暴力內容)。在實際
流量中請使用較低的抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會依排程為最近的追蹤評分；此功能為
<strong>預覽</strong> ，且 <strong>未經即時驗證</strong>.

即時結果：三個回應產生了三個已完成的執行項目。代理程式正確
拒絕的不相關要求在關聯性上的得分為 1.0，並未達到該門檻。這提醒我們，在採取行動前，應先檢視失敗項目：
拒絕回應有時才是正確的做法。

**使用哪個 API?** 本課程使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
，因為這是 Learn 持續評估頁面目前記載的方式。OpenAI SDK 會列印
`DeprecationWarning` 指出 Evals API 已被取代的訊息，而 Learn 並未提及此 API。請在
開始建置前重新查看該頁面；本課不會臆測替代方案。

## 5. 使用 `azd ai agent monitor`

檢視即時記錄 <strong>代管</strong> 代理程式 (第 4、5 和 8 課中的) 你可以串流容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

這不適用於本課的提示代理程式。這些旗標已依照 `azd ai agent monitor
--help` (azd agents 1.3.1) 進行檢查，但該指令 <strong>未經即時驗證</strong>.

## 6. 警示與儀表板 (接下來的內容)

除了建立 Application Insights 時也會建立 *Failure Anomalies* 警示規則外，未經即時驗證。
Foundry 的 **建置 > 代理程式 > 監控** 索引標籤會顯示定期評估、排程式紅隊測試 (預覽)
以及評估警示 (預覽)。以你自己的 KQL 建立 Azure Monitor 警示規則，例如 (錯誤率高於
某個門檻) ，就是下一步；請根據 `kql_queries.py`.

## 驗證內容

已於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，在即時專案中完成驗證：
建立資源、專案連線、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 和 `errors` 並以最終篩選條件 `gen_ai.agent.version`進行檢查
時，結果與兩種跨度的原始計數相符； `trace`, `latency` 以及 `tokens` 在較早的一次執行中),
`create_evaluation_rule.py` (評估器、continuous、list、results、pause、resume、delete) 及清除。
該 `errors` 查詢沒有傳回任何資料列，因為沒有發生失敗，因此未在即時環境中測試其失敗路徑。
**未經即時驗證:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則和入口網站檢視畫面。
`tests/test_production_monitoring.py` 中的離線測試不需要網路。

## 清除

請依照以下順序刪除。先刪除排程規則，讓它們停止計費：

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## 疑難排解

| 症狀 | 修正方法 |
|---|---|
| 查詢沒有傳回任何資料列 | 執行後等待幾分鐘；確認時間範圍和 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 電腦速度較慢；設定 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評估執行項目以失敗結束 | 透過含有 `agent_reference`. |
| 的專案 Responses 端點呼叫代理程式 | 評估規則遭拒 <strong>將</strong> Foundry User |
| 角色授予專案受控識別，並指派於 Foundry 資源上。 | 查詢遭拒 <strong>新增</strong> (Log Analytics Reader). |
| 角色；若要存取受保護的資料表，也需新增 Privileged Monitoring Data Reader | 查詢 API 傳回 HTTP 429 |
| 協助程式會延遲後重試；請縮小時間範圍。 | 計數似乎加倍 `gen_ai.agent.version`. |

## 你正在同時計算用戶端和服務跨度；請依照

- [設定 Foundry 代理程式的追蹤](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持續評估與排程評估 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [監控代理程式儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 後續步驟

- 在 [第 9 課](../../../lesson-9-agent-optimizer).
- 中使用這些訊號來改善代理程式。 [在第 13 課中以評估結果作為發佈門檻，安全地推出版本。](../../../lesson-13-agent-cicd).
- 使用 [第 10 課：例行工作](../lesson-10-routines/README.md) (預覽).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->