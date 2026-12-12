# 課程 12：在正式環境中監控代理程式 (追蹤、KQL、持續評估)

> **狀態:** 已於 2026 年 12 月 10 日檢查。伺服器端追蹤已正式推出；用戶端
> 追蹤、持續評估和評估警示皆為 **(預覽)**. 已執行的步驟
> 針對即時 Microsoft Foundry 專案執行的步驟列於 <strong>已驗證項目</strong>.

[課程 3](../lesson-3-agent-evals/README.md) 教你如何在推出前評估代理程式，並
介紹了可觀測性。本課程將說明 <strong>推出後</strong>: 如何了解實際使用者的
使用體驗、速度和成本，以及品質是否逐漸偏移，而不必手動讀取記錄。

## 你將學到什麼

- 將以工作區為基礎的 **Application Insights** 資源連線至 Foundry 專案，讓每次代理程式執行都產生追蹤資料。
- 新增 <strong>用戶端追蹤</strong> (預覽) 讓你自己的程式碼和代理程式執行共用一個追蹤 ID。
- 使用 **KQL**: 查詢遙測資料，包括近期執行、延遲百分位數、錯誤率、權杖用量和成本。
- 附加 <strong>持續評估規則</strong> (預覽) 自動評分部分即時回應，接著檢視評分。
- 了解 `azd ai agent monitor` 的作用 (僅限代管代理程式) 以及警示的用途。

## 先決條件

- 已完成課程 1–3；具備含有 `gpt-5.1` 部署的 Microsoft Foundry 專案； `az login` 已完成。
- Python 3.12 以上版本，且在存放庫根目錄中有 `pip install -r requirements.txt` 以及
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 具備建立 Application Insights 資源和 Log Analytics 工作區的權限， **Log Analytics Reader**
  角色以執行查詢，並具備 **Foundry User** 角色，授予專案的受控識別 (評估規則所需).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填入預留位置。

## 1. 將 Application Insights 連線至專案

建立 Log Analytics 工作區和以工作區為基礎的 Application Insights 資源，然後將其連線：
在 Foundry 入口網站中選擇 **操作 > 管理** (或 **建置 > 代理程式 > 追蹤**) 並 <strong>連線</strong> 一個
Application Insights 資源。接著，提示和代管代理程式的伺服器端追蹤資料便會自動流入；
不需新增任何程式碼。

入口網站只需按一下即可完成。若要用指令碼操作，請使用 `az`建立資源，然後新增專案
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

將連線字串放入 `.env` 作為 `APPLICATIONINSIGHTS_CONNECTION_STRING` 並將元件的 ARM ID 放入
`APPINSIGHTS_RESOURCE_ID`。建立 App Insights 資源時也會在資源群組中建立 <em>失敗異常</em> 智慧偵測器
警示規則；請在 [清除](#clean-up).

## 2. 建立代理程式並發出追蹤資料

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (用戶端追蹤， <strong>預覽</strong>) 會設定 Azure Monitor 匯出工具、透過專案 Responses 端點提出三個
問題，並輸出一個 **追蹤 ID**. 要求必須透過
專案端點並附上 `agent_reference`，否則持續評估無法看到這些要求。
除非傳入 <strong>否則不會</strong> 記錄提示和回答；僅在開發環境中使用。 `--record-content`；使用 Entra 身分而非連線字串金鑰進行匯出
`--entra-auth` 未經即時驗證 (遙測資料需要幾分鐘才會顯示在 Application Insights 中。稍等片刻後再查詢。就在你).

連線 Application Insights 後，服務可能需要幾分鐘才會開始將伺服器端跨度路由至此：
在即時檢查中，連線後立即送出的前三次執行只產生了用戶端跨度，
稍後送出的執行則同時產生兩種跨度。若缺少伺服器端跨度，請稍等片刻後再提出更多問題。
3. 使用 KQL 查詢遙測資料

## 以上價格僅為預留數值；請使用 Foundry 定價頁面上的最新數值。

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

代理程式跨度會寫入
資料表。查詢所用的欄位皆已在即時執行中觀察到： `dependencies` 欄位名稱：

| 欄位 `customDimensions` | 意義 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生此跨度的代理程式及版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型及實際回應的模型 (回應包含日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的權杖數，在 `chat` 跨度上 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤資料連結至對話或回應 |

有兩件事常讓人感到意外：

- **每次執行會出現兩次.** 服務會產生 `invoke_agent <name>:<version>` 而啟用用戶端追蹤時，
  你的程序也會產生 `invoke_agent <name>`。服務跨度包含 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只保留其中一筆，因此每次執行只會計算一次。
- <strong>模型名稱帶有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此請依模型分組，而不是依部署名稱分組。

即時執行的觀察結果 (3 個問題): `chat` p50 約 1.7 秒，服務端 `invoke_agent` p50 約 2.5 秒，以及
266 個輸入權杖加上 505 個輸出權杖。由於沒有發生錯誤，錯誤查詢沒有傳回任何資料列。工具呼叫
失敗查詢 (`execute_tool`) 寫法相同，但 <strong>未經即時驗證</strong>: 示範代理程式沒有工具。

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

規則會在 `responseCompleted`觸發，對一定百分比的回應進行抽樣， (`--sampling-rate`) 並透過
`--max-hourly-runs` (限制成本；服務預設值為每小時 100 次執行)。每個抽樣回應都會成為一次評估
執行，並由評估器評分 (預設項目：關聯性、任務遵循度、暴力內容)。在實際
流量中使用低抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會定時為近期追蹤資料評分；此功能為
<strong>預覽</strong> 且 <strong>未經即時驗證</strong>.

即時結果：三個回應產生了三次已完成的執行。代理程式正確
拒絕的離題要求，在關聯性上得到 1.0 分，且未達到該門檻。這提醒我們，採取行動前應先檢視失敗項目：
拒絕可能是正確的行為。

**使用哪個 API？?** 本課程使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
，因為這是 Learn 持續評估頁面目前所記載的方式。OpenAI SDK 會顯示一則訊息，
`DeprecationWarning` 指出 Evals API 已淘汰，而 Learn 並未提及此 API。採用前請重新確認該頁面；
本課程不會猜測替代方案。

## 5. 使用以下方式查看即時記錄： `azd ai agent monitor`

對於 <strong>代管</strong> 代理程式 (課程 4、5 和 8) 你可以串流處理容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

本課程中的提示代理程式不適用。這些旗標已依據 `azd ai agent monitor
--help` (azd agents 1.3.1) 進行檢查，但此命令 <strong>未經即時驗證</strong>.

## 6. 警示和儀表板 (接下來的方向)

未經即時驗證，唯一例外是建立 Application Insights 時也會建立 <em>失敗異常</em> 警示規則。
Foundry 的 **建置 > 代理程式 > 監控** 索引標籤會顯示週期性評估、排程式紅隊測試 (預覽)
和評估警示 (預覽)。根據你自己的 KQL 設定 Azure Monitor 警示規則， (例如錯誤率超過
某個門檻) ，是下一步；可根據 `kql_queries.py`.

## 已驗證項目

中的查詢建立。
已於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，針對即時專案完成驗證：
建立資源、專案連線、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 和 `errors` 並在 `gen_ai.agent.version`上套用最終篩選條件，已進行檢查
並與兩種跨度的原始計數進行比對； `trace`, `latency` 以及 `tokens` 於較早的一次執行),
`create_evaluation_rule.py` (評估器、continuous、list、results、pause、resume、delete) 和清除。
此 `errors` 查詢沒有傳回任何資料列，因為沒有發生錯誤，因此未在即時環境中測試其失敗情境。
**未經即時驗證:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則和入口網站檢視畫面。
`tests/test_production_monitoring.py` 中的離線測試不需要網路。

## 清除

請依照以下順序刪除。先刪除排程規則，以停止計費：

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

| 症狀 | 修正方式 |
|---|---|
| 查詢沒有傳回任何資料列 | 執行後等待幾分鐘；確認時間範圍和 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 電腦速度較慢；設定 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評估執行以失敗結束 | 使用帶有 `agent_reference`. |
| 的專案 Responses 端點呼叫代理程式 | 評估規則遭到拒絕 <strong>授予專案受控識別</strong> Foundry 資源上的 Foundry User 角色。 |
| 查詢遭到禁止 | 新增 **Log Analytics Reader** (角色；若要存取受保護資料表，還需 Privileged Monitoring Data Reader). |
| 查詢 API 傳回 HTTP 429 | 輔助程式會退避並重試；請縮小時間範圍。 |
| 計數看起來重複 | 你同時計算了用戶端和服務端跨度；請依 `gen_ai.agent.version`. |

## 來源

- [設定 Foundry 代理程式追蹤](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持續與排程式評估 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [監控代理程式儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 後續步驟

- 使用這些訊號改善代理程式，請參閱 [課程 9](../../../lesson-9-agent-optimizer).
- 根據評估設定版本發佈門檻，並安全地發佈，請參閱 [課程 13](../../../lesson-13-agent-cicd).
- 使用以下內容排程週期性或事件驅動的執行： [課程 10：例行作業](../lesson-10-routines/README.md) (預覽).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->