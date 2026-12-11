# 第 12 課：在正式環境監察代理程式 (追蹤、KQL、持續評估)

> **狀態:** 已於 2026 年 12 月 10 日核對。伺服器端追蹤已正式推出；用戶端
> 追蹤、持續評估及 Evaluation Alerts 均為 **(預覽版)**. 已執行的步驟
> 在即時 Microsoft Foundry 專案中執行的步驟列於 <strong>已驗證內容</strong>.

[第 3 課](../lesson-3-agent-evals/README.md) 教你在推出前評估代理程式，並
介紹了可觀測性。本課講解推出 <strong>之後</strong>: 如何得知真實用戶的
使用體驗、速度和成本，以及品質是否逐漸下降，而無需手動閱讀記錄。

## 你將學到

- 將以工作區為基礎的 **Application Insights** 資源連線至 Foundry 專案，讓每次代理程式執行都產生追蹤資料。
- 加入 <strong>用戶端追蹤</strong> (預覽版) 讓你自己的程式碼和代理程式執行共用同一個追蹤 ID。
- 使用 **KQL**: 查詢遙測資料，包括近期執行、延遲百分位數、錯誤率、Token 用量和成本。
- 附加 <strong>持續評估規則</strong> (預覽版) 自動評分部分即時回應，然後查看評分。
- 了解 `azd ai agent monitor` 的作用 (僅適用於代管代理程式) 以及警示的用途。

## 先決條件

- 已完成第 1 至 3 課；有一個 Microsoft Foundry 專案，並已 `gpt-5.1` 部署； `az login` 已完成。
- Python 3.12+，並在 `pip install -r requirements.txt` 存放庫根目錄執行，另需
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 有權建立 Application Insights 資源和 Log Analytics 工作區， **Log Analytics Reader**
  角色以執行查詢，並有 **Foundry User** 角色指派給專案的受控識別 (（評估規則所需）).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填妥佔位符。

## 1. 將 Application Insights 連線至專案

建立 Log Analytics 工作區和以工作區為基礎的 Application Insights 資源，然後將它連線：
在 Foundry 入口網站中選擇 **操作 > 管理** (或 **建置 > 代理程式 > 追蹤**) 然後 <strong>連線</strong> 一個
Application Insights 資源。之後，提示詞代理程式和代管代理程式的伺服器端追蹤資料便會自動流入；
你無需加入任何程式碼。

在入口網站中只需按一下即可完成。若要以指令碼操作，請使用 `az`建立資源，然後新增專案
類別的連線 `AppInsights` (此連線在 ARM 中是專案的子項):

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
`APPINSIGHTS_RESOURCE_ID`。建立 App Insights 資源時亦會在資源群組中建立 *Failure Anomalies* 智慧型偵測器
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

`enable_tracing.py` (用戶端追蹤， <strong>預覽版</strong>) 會設定 Azure Monitor 匯出工具，透過專案 Responses 端點提出三條
問題，並顯示 **追蹤 ID**. 請求必須透過
專案端點，並包含 `agent_reference`，否則持續評估便無法看到這些請求。
除非你傳入 <strong>否則</strong> 不會記錄 `--record-content`；只應在開發期間使用。
`--entra-auth` 以你的 Entra 身分而非連線字串金鑰匯出 (未經即時驗證).

遙測資料要幾分鐘才會出現在 Application Insights。等候一次，然後再查詢。連線 Application Insights 後，
服務可能需要幾分鐘才會開始將伺服器端跨度資料路由至該處：
在即時檢查中，連線後立即傳送的首三次執行只產生了用戶端跨度資料，而
稍後傳送的執行則同時產生兩者。如果缺少伺服器端跨度資料，請稍等片刻後再傳送更多問題。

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

以上價格只是佔位數字；請使用 Foundry 定價頁面的最新數字。
代理程式跨度資料會寫入 `dependencies` 資料表。查詢所用欄位均已在即時執行中觀察到：

| 中的欄位 `customDimensions` | 意思 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生跨度資料的代理程式及其版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型和實際作答的模型 (回應會附有日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的 Token 數量，位於 `chat` 跨度資料 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤資料與對話或回應連結 |

有兩點可能令人意外：

- **每次執行會出現兩次.** 服務會產生 `invoke_agent <name>:<version>` 而使用用戶端追蹤時，
  你的程序亦會產生 `invoke_agent <name>`。服務跨度資料會有 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只會保留該筆資料，讓每次執行只計算一次。
- <strong>模型名稱會附有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此應按模型分組，而非按部署名稱分組。

即時執行中的觀察結果 (3 條問題): `chat` p50 約為 1.7 秒；服務端 `invoke_agent` p50 約為 2.5 秒；以及
266 個輸入 Token 加 505 個輸出 Token。錯誤查詢沒有傳回任何資料列，因為沒有發生錯誤。工具呼叫
失敗查詢 (`execute_tool`) 寫法相同，但 <strong>未經即時驗證</strong>: 示範代理程式沒有工具。

## 4. 使用持續評估為即時流量評分 (預覽版)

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

規則會在 `responseCompleted`觸發，抽樣一定百分比的回應 (`--sampling-rate`) 並以
`--max-hourly-runs` (限制成本；服務預設為每小時 100 次執行)。每個經抽樣的回應都會成為一次評估
執行，並由評估器評分 (預設評估器：關聯性、任務遵循度、暴力內容)。在真實
流量中應使用較低的抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會定時為近期追蹤資料評分；此功能為
<strong>預覽版</strong> 而且 <strong>未經即時驗證</strong>.

即時結果：三個回應產生了三次已完成的執行。代理程式正確
拒絕的離題請求在關聯性方面得分為 1.0，未達該門檻。這提醒我們，在採取行動前，應先閱讀失敗結果：
拒絕回應也可能是正確的做法。

**使用哪個 API？?** 本課使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
因為目前 Learn 的持續評估頁面記載的是這種做法。OpenAI SDK 會顯示一則訊息，指出
`DeprecationWarning` Evals API 已遭棄用，而 Learn 並未提及該 API。請在
開始採用前重新查看該頁面；本課不會猜測替代方案。

## 5. 使用 `azd ai agent monitor`

查看即時記錄 <strong>代管</strong> 代理程式， (第 4、5 和 8 課) 可讓你串流容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

本課的提示詞代理程式不適用。這些旗標已對照 `azd ai agent monitor
--help` (azd agents 1.3.1) 檢查，但指令 <strong>未經即時驗證</strong>.

## 6. 警示和儀表板 (下一步)

未經即時驗證；但建立 Application Insights 時亦會建立 *Failure Anomalies* 警示規則。
Foundry 的 **建置 > 代理程式 > 監察** 索引標籤會顯示定期評估、排程式紅隊測試 (預覽版)
和 Evaluation Alerts (預覽版)。在你自己的 KQL 上設定 Azure Monitor 警示規則， (例如錯誤率高於
某個門檻，) 是下一步；請使用 `kql_queries.py`.

## 已驗證內容

已於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，在即時專案中完成驗證：
建立資源、專案連線、 `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 和 `errors` 並在 `gen_ai.agent.version`上使用最終篩選條件進行檢查；
與兩種跨度資料的原始計數核對； `trace`, `latency` 和 `tokens` 在較早一次執行中),
`create_evaluation_rule.py` (評估器、continuous、list、results、pause、resume、delete) 及清理。
該 `errors` 查詢沒有傳回任何資料列，因為沒有發生錯誤，因此未能在即時環境中測試其錯誤路徑。
**未經即時驗證:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則和入口網站檢視。
`tests/test_production_monitoring.py` 中的離線測試無需網絡連線。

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
| `Failed to invoke the Azure CLI` | 機器速度較慢；設定 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評估執行以失敗告終 | 使用包含 `agent_reference`. |
| 的專案 Responses 端點呼叫代理程式 | 評估規則被拒絕 <strong>將</strong> Foundry User |
| 角色授予專案的受控識別 | 查詢遭拒 <strong>新增</strong> (Log Analytics Reader). |
| 和 Privileged Monitoring Data Reader 角色，以讀取受保護的資料表 | 查詢 API 傳回 HTTP 429 |
| 輔助程式會等待後重試；請縮短時間範圍。 | 計數看起來重複 `gen_ai.agent.version`. |

## 你同時計算了用戶端和服務端跨度資料；請按

- [設定 Foundry 代理程式的追蹤](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤 (預覽版)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持續評估和排程評估 (預覽版)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [代理程式監察儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 下一步

- 在 [第 9 課](../../../lesson-9-agent-optimizer).
- 中使用這些訊號改善代理程式， [並在第 13 課](../../../lesson-13-agent-cicd).
- 中以評估作為推出閘門，安全地發佈 [使用](../lesson-10-routines/README.md) (第 10 課：例行工作（預覽版）).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->