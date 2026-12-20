# 第 12 課：在正式環境監控代理程式 (追蹤、KQL、持續評估)

> **狀態:** 已於 2026 年 12 月 10 日檢查。伺服器端追蹤已正式推出；用戶端
> 追蹤、持續評估及評估警示均為 **(預覽)**. 已執行的步驟
> 針對即時 Microsoft Foundry 專案所做的檢查列於 <strong>已驗證項目</strong>.

[第 3 課](../lesson-3-agent-evals/README.md) 教你在代理程式推出前評估它，並
介紹了可觀測性。本課將介紹 <strong>推出後</strong>: 了解真實使用者的
使用體驗、速度和成本，以及品質是否出現偏移，而無須手動閱讀記錄。

## 你將學到

- 將工作區型 **Application Insights** 資源連接至 Foundry 專案，讓每次代理程式執行都產生追蹤資料。
- 加入 <strong>用戶端追蹤</strong> (預覽) 讓你自己的程式碼和代理程式執行共用同一個追蹤 ID。
- 使用 **KQL**: 查詢遙測資料，包括近期執行、延遲百分位數、錯誤率、權杖用量及成本。
- 附加 <strong>持續評估規則</strong> (預覽) 以自動評分部分即時回應，然後查看評分。
- 了解 `azd ai agent monitor` 的用途 (僅限代管代理程式) 以及警示的適用位置。

## 先決條件

- 已完成第 1 至 3 課；有一個含有 `gpt-5.1` 部署的 Microsoft Foundry 專案； `az login` 已完成。
- Python 3.12+，以及位於存放庫根目錄的 `pip install -r requirements.txt` ，另須
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 有權建立 Application Insights 資源和 Log Analytics 工作區， **Log Analytics Reader**
  這兩者上的角色，以執行查詢；以及 **Foundry User** 專案受控識別的角色 (評估規則需要此角色).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填妥預留位置。

## 1. 將 Application Insights 連接至專案

建立 Log Analytics 工作區和工作區型 Application Insights 資源，然後連接它們：
在 Foundry 入口網站中選擇 **操作 > 管理** (或 **建置 > 代理程式 > 追蹤**) ，然後 <strong>連接</strong> 一個
Application Insights 資源。之後，提示代理程式和代管代理程式的伺服器端追蹤資料會自動流入；
你無須加入任何程式碼。

在入口網站中只需按一下即可完成。若要以指令碼操作，請先建立資源 `az`，然後新增一個專案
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

將連線字串放入 `.env` 作為 `APPLICATIONINSIGHTS_CONNECTION_STRING` ，並將元件的 ARM ID 設為
`APPINSIGHTS_RESOURCE_ID`。建立 App Insights 資源時，也會在你的資源群組中建立一個 *Failure Anomalies* 智慧型偵測器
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

`enable_tracing.py` (用戶端追蹤， <strong>預覽</strong>) 會設定 Azure Monitor 匯出器、透過專案 Responses 端點提出三個
問題，並印出一個 **追蹤 ID**. 要求必須透過
專案端點，並帶有 `agent_reference`，否則持續評估將無法看到這些要求。
除非你傳入 <strong>否則</strong> 不會記錄提示和答案 `--record-content`；只在開發期間使用此選項。
`--entra-auth` 使用你的 Entra 身分而非連線字串金鑰進行匯出 (未經即時驗證).

遙測資料需要幾分鐘才會出現在 Application Insights 中。等候一次，然後再查詢。連接 Application Insights 後，
服務可能需要幾分鐘才開始將伺服器端跨度路由至其中：
在即時檢查中，連接後立即送出的首三次執行只產生了用戶端跨度，而
稍後送出的執行則同時產生兩者。如果缺少伺服器端跨度，請稍等片刻後再提出更多問題。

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

上述價格僅為預留位置；請使用 Foundry 定價頁面上的最新數字。
代理程式跨度會寫入 `dependencies` 資料表。查詢所用欄位均已在即時執行中觀察到：

| 中的欄位 `customDimensions` | 含義 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生該跨度的代理程式及版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型，以及實際回應的模型 (回應會附帶日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的權杖數，位於 `chat` 跨度中 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤連結至對話或回應 |

有兩點可能會令人意外：

- **每次執行會出現兩次.** 服務會發出 `invoke_agent <name>:<version>` 而啟用用戶端追蹤時，
  你的程序也會發出 `invoke_agent <name>`。服務跨度有 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只會保留其中一個，因此每次執行只會計算一次。
- <strong>模型名稱會帶有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此應按模型分組，而非按部署名稱分組。

即時執行中的觀察結果 (3 個問題): `chat` p50 約為 1.7 秒，服務 `invoke_agent` p50 約為 2.5 秒，以及
266 個輸入權杖加 505 個輸出權杖。由於沒有失敗，錯誤查詢沒有傳回任何資料列。工具呼叫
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

規則會在 `responseCompleted`時觸發，並抽樣一定百分比的回應 (`--sampling-rate`) 並透過
`--max-hourly-runs` (服務預設值為每小時 100 次執行)。每個抽樣回應會成為一次評估
由評估器評分的執行 (預設評估器：相關性、任務遵循度、暴力內容)。在真實
流量中使用較低的抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會定時為近期追蹤資料評分；此功能為
<strong>預覽</strong> ，而且 <strong>未經即時驗證</strong>.

即時結果：三個回應產生了三次已完成的執行。代理程式正確
拒絕的離題要求，在相關性方面獲得 1.0 分，並未達到該門檻。這提醒我們，在採取
行動前要先閱讀失敗項目：拒絕有時才是正確做法。

**使用哪個 API？?** 課程使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
，因為這是 Learn 持續評估頁面目前記載的做法。OpenAI SDK 會印出一則
`DeprecationWarning` Evals API 已淘汰的訊息，而 Learn 並未提及該 API。請重新查看頁面
再據此建置；本課不會猜測替代方案。

## 5. 使用 `azd ai agent monitor`

監看即時記錄 <strong>代管</strong> 代理程式而言 (第 4、5 和 8 課) 你可以串流容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

此功能不適用於本課的提示代理程式。這些旗標已根據 `azd ai agent monitor
--help` (azd agents 1.3.1) 進行檢查，但此命令 <strong>未經即時驗證</strong>.

## 6. 警示和儀表板 (接下來可做甚麼)

除了建立 Application Insights 也會建立一個 *Failure Anomalies* 警示規則之外，均未經即時驗證。
Foundry 的 **建置 > 代理程式 > 監控** 索引標籤會顯示週期性評估、排程式紅隊測試 (預覽)
和評估警示 (預覽)。你自己的 KQL 查詢所設定的 Azure Monitor 警示規則，例如錯誤率高於 (某個
門檻) ，就是下一步；請根據 `kql_queries.py`.

## 已驗證項目

於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 及 openai 3.63.0，針對即時專案完成驗證：
建立資源、專案連線， `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 以及 `errors` 使用最終篩選條件，篩選 `gen_ai.agent.version`；已檢查
與兩種跨度的原始計數相符； `trace`, `latency` 和 `tokens` 曾在較早的一次執行中),
`create_evaluation_rule.py` (評估器、持續評估、列出、結果、暫停、恢復、刪除) 及清理。
此 `errors` 查詢沒有傳回任何資料列，因為沒有失敗，因此未能在即時環境中測試其失敗路徑。
**未經即時驗證:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則及入口網站檢視畫面。在
`tests/test_production_monitoring.py` 中的離線測試無須網絡。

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
| 評估執行以失敗結束 | 使用帶有 `agent_reference`. |
| 的專案 Responses 端點呼叫代理程式 | 評估規則遭拒 <strong>為專案受控識別授予</strong> Foundry 資源上的角色。 |
| 查詢遭禁止 | 新增 **Log Analytics Reader** (以及受保護資料表所需的 Privileged Monitoring Data Reader). |
| 查詢 API 傳回 HTTP 429 | 輔助程式會退避並重試；請縮短時間範圍。 |
| 計數看起來重複 | 你同時在計算用戶端和服務跨度；請使用篩選條件 `gen_ai.agent.version`. |

## 資料來源

- [設定 Foundry 代理程式的追蹤](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持續及排程評估 (預覽)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [代理程式監控儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 後續步驟

- 在以下課程中使用這些訊號來改進代理程式： [第 9 課](../../../lesson-9-agent-optimizer).
- 以評估結果作為發佈閘道，並在以下課程中安全地發佈： [第 13 課](../../../lesson-13-agent-cicd).
- 使用以下課程排程週期性或事件觸發的執行： [第 10 課：例行程序](../lesson-10-routines/README.md) (預覽).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->