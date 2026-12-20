# 課程 12：在正式環境監察代理程式 (追蹤、KQL、連續評估)

> **狀態:** 已於 2026 年 12 月 10 日核實。伺服器端追蹤已正式推出；用戶端
> 追蹤、連續評估和評估警示均為 **(預覽)**. 已執行的步驟
> 針對即時 Microsoft Foundry 專案執行的步驟列於 <strong>已核實內容</strong>.

[課程 3](../lesson-3-agent-evals/README.md) 教你如何在推出前評估代理程式，並
介紹了可觀測性。本課程會講解代理程式推出 <strong>後</strong>: 如何了解真實用戶的
使用體驗、速度和成本，以及品質是否有所下降，而無須手動閱讀記錄。

## 你將學到

- 將工作區型 **Application Insights** 資源連接至 Foundry 專案，讓每次代理程式執行都產生追蹤資料。
- 加入 <strong>用戶端追蹤</strong> (預覽) 讓你自己的程式碼和代理程式執行共用同一個追蹤 ID。
- 使用 **KQL**: 查詢遙測資料，包括最近的執行、延遲百分位數、錯誤率、Token 用量和成本。
- 附加 <strong>連續評估規則</strong> (預覽) 以自動評分部分即時回應，然後查看評分。
- 了解 `azd ai agent monitor` 的作用 (僅限託管代理程式) 以及警示的用途。

## 先決條件

- 已完成課程 1 至 3；有一個 Microsoft Foundry 專案，並已 `gpt-5.1` 部署； `az login` 已完成。
- Python 3.12+，以及在存放庫根目錄執行 `pip install -r requirements.txt` ，另外還要
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 有權建立 Application Insights 資源和 Log Analytics 工作區， **Log Analytics Reader**
  角色以在其中執行查詢，以及 **Foundry User** 角色供專案的受控識別使用 (（評估規則需要此角色）).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填入預留位置。

## 1. 將 Application Insights 連接至專案

建立 Log Analytics 工作區和工作區型 Application Insights 資源，然後連接兩者：
在 Foundry 入口網站中選擇 **作業 > 管理** (或 **建置 > 代理程式 > 追蹤**) ，然後 <strong>連接</strong> 一個
Application Insights 資源。之後，提示和託管代理程式的伺服器端追蹤資料便會自動流入；
你無須加入程式碼。

入口網站只需按一下即可完成。若要使用指令碼，請先建立資源 `az`，然後加入專案
類別的連線 `AppInsights` (該連線是 ARM 中專案的子項):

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

將連線字串放入 `.env` 作為 `APPLICATIONINSIGHTS_CONNECTION_STRING` ，並將元件的 ARM ID 放入
`APPINSIGHTS_RESOURCE_ID`。建立 App Insights 資源時亦會在你的資源群組中建立 <em>失敗異常</em> 智慧偵測器
警示規則；請在 [清理](#clean-up).

## 2. 建立代理程式並發出追蹤資料

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (用戶端追蹤， <strong>預覽</strong>) 會設定 Azure Monitor 匯出工具，透過專案 Responses 端點提出三個
問題，並列印 **追蹤 ID**. 要求必須經由
專案端點，並帶有 `agent_reference`，否則連續評估便無法看到這些要求。
除非你傳入 <strong>否則不會</strong> 記錄提示和答案； `--record-content`；只應在開發期間使用。
`--entra-auth` 使用你的 Entra 身分而非連線字串金鑰進行匯出 (未經即時核實).

遙測資料要幾分鐘才會出現在 Application Insights。等候一次，然後再查詢。連接 Application Insights 後，
服務可能需要數分鐘才會開始將伺服器端跨度路由至該處：
在即時檢查中，連接後立即送出的首三次執行只有用戶端跨度，
稍後送出的執行則同時產生兩種跨度。若缺少伺服器端跨度，請稍等片刻後再提出更多問題。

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

以上價格只是預留數值；請使用 Foundry 定價頁面的最新數字。
代理程式跨度會寫入 `dependencies` 資料表。以下是查詢所用的欄位，全部均在即時執行中觀察到：

| 中的欄位 `customDimensions` | 含義 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生該跨度的代理程式和版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型，以及實際回應的模型 (回應中的模型名稱帶有日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的 Token 數目，位於 `chat` 跨度 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤資料連接至對話或回應 |

有兩點令人意外：

- **每次執行會出現兩次.** 服務會發出 `invoke_agent <name>:<version>` 而啟用用戶端追蹤時，
  你的程序亦會發出 `invoke_agent <name>`。服務跨度有 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只保留該跨度，確保每次執行只計算一次。
- <strong>模型名稱帶有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此應按模型分組，而非按部署名稱分組。

即時執行中觀察到 (3 個問題): `chat` p50 約 1.7 秒，服務 `invoke_agent` p50 約 2.5 秒，以及
266 個輸入 Token 加 505 個輸出 Token。由於沒有發生錯誤，錯誤查詢沒有傳回任何資料列。工具呼叫
失敗查詢 (`execute_tool`) 以相同方式撰寫，但 <strong>未經即時核實</strong>: 示範代理程式沒有工具。

## 4. 使用連續評估為即時流量評分 (預覽)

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

規則會在 `responseCompleted`時觸發，並抽樣一定百分比的回應 (`--sampling-rate`) ，同時以
`--max-hourly-runs` (限制成本（服務預設為每小時 100 次執行）)。每個抽樣回應都會成為一次評估
執行，並由評估器評分 (（預設：相關性、任務遵循度、暴力內容）)。在實際
流量中請使用較低的抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會定時為最近的追蹤資料評分；此功能為
<strong>預覽</strong> ，而且 <strong>未經即時核實</strong>.

即時結果：三個回應產生三次已完成的執行。代理程式正確
拒絕的離題要求，相關性評分為 1.0，並未達到該門檻。這提醒我們，在採取行動前應先閱讀失敗項目：
拒絕要求可能是正確的做法。

**使用哪個 API？?** 本課程使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
，因為目前 Learn 的連續評估頁面記錄的就是這種做法。OpenAI SDK 會列印訊息
`DeprecationWarning` 指出 Evals API 已被取代，而 Learn 並未提及此 API。請在
開始建置前重新查看該頁面；本課程不會猜測替代方案。

## 5. 使用 `azd ai agent monitor`

即時監看記錄 <strong>託管</strong> 代理程式 (課程 4、5 和 8) 可串流容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

本課程的提示代理程式不適用。這些旗標已對照 `azd ai agent monitor
--help` (azd agents 1.3.1) 進行檢查，但指令 <strong>未經即時核實</strong>.

## 6. 警示和儀表板 (下一步)

未經即時核實，只有建立 Application Insights 時亦會建立 <em>失敗異常</em> 警示規則這點除外。
Foundry 的 **建置 > 代理程式 > 監察** 索引標籤會顯示定期評估、排程式紅隊測試 (預覽)
和評估警示 (預覽)。你也可以在自己的 KQL 上建立 Azure Monitor 警示規則， (例如錯誤率高於
某個門檻) ；下一步就是根據 `kql_queries.py`.

## 已核實內容

於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，針對即時專案進行核實：
建立資源、專案連線、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 以及 `errors` ，並以 `gen_ai.agent.version`作為最後的篩選條件進行檢查
與兩種跨度的原始計數比較； `trace`, `latency` 以及 `tokens` 在較早的一次執行中),
`create_evaluation_rule.py` (評估器、連續評估、列出、結果、暫停、恢復、刪除) 和清理。
該 `errors` 查詢沒有傳回任何資料列，因為沒有任何項目失敗，所以未能在即時環境中測試其失敗路徑。
**未經即時核實:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則和入口網站檢視。
`tests/test_production_monitoring.py` 中的離線測試無須連接網絡。

## 清理

請按以下次序刪除。先刪除排程規則，以停止產生費用：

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
| 查詢沒有傳回任何資料列 | 執行後等候幾分鐘；確認時間範圍和 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 電腦較慢；設定 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評估執行以失敗結束 | 透過專案 Responses 端點呼叫代理程式，並帶有 `agent_reference`. |
| 評估規則遭拒 | 授予專案受控識別 **Foundry User** 角色，並在 Foundry 資源上套用。 |
| 查詢遭禁止 | 加入 **Log Analytics Reader** (以及受保護資料表所需的 Privileged Monitoring Data Reader). |
| 查詢 API 傳回 HTTP 429 | 輔助程式會暫停後重試；請縮短時間範圍。 |
| 計數看來加倍 | 你正在計算用戶端和服務跨度；請使用篩選條件 `gen_ai.agent.version`. |

## 資料來源

- [設定 Foundry 代理程式的追蹤](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [連續及排程評估 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [監察代理程式儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 下一步

- 在 [課程 9](../../../lesson-9-agent-optimizer).
- 中使用這些訊號改善代理程式，並以評估結果作為發佈閘門，安全地推出 [課程 13](../../../lesson-13-agent-cicd).
- 使用 [課程 10：例行程序](../lesson-10-routines/README.md) (預覽).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->