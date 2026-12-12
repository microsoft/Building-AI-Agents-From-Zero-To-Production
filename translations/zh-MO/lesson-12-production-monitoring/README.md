# 課堂 12：在正式環境監察代理 (追蹤記錄、KQL、持續評估)

> **狀態:** 已於 2026 年 12 月 10 日核實。伺服器端追蹤記錄已正式推出；用戶端
> 追蹤記錄、持續評估和評估警示均屬 **(預覽版)**. 已執行的步驟
> 針對即時 Microsoft Foundry 專案執行的步驟列於 <strong>已驗證項目</strong>.

[課堂 3](../lesson-3-agent-evals/README.md) 教你在推出前評估代理，並
介紹了可觀測性。本課堂講解 <strong>推出後</strong>: 如何得知實際用戶
的使用體驗、速度和成本，以及品質是否有所下降，而無須手動閱讀記錄。

## 你將學到

- 將工作區型 **Application Insights** 資源連線至 Foundry 專案，讓每次代理執行都產生追蹤記錄。
- 新增 <strong>用戶端追蹤記錄</strong> (預覽版) 讓你自己的程式碼和代理執行共用同一個追蹤 ID。
- 使用以下項目查詢遙測資料： **KQL**: 近期執行記錄、延遲百分位數、錯誤率、權杖用量和成本。
- 附加 <strong>持續評估規則</strong> (預覽版) 自動評分部分即時回應，然後查看評分。
- 了解 `azd ai agent monitor` 的用途 (只適用於託管代理) 以及警示的用途。

## 先決條件

- 已完成課堂 1 至 3；有一個 Microsoft Foundry 專案，並具備 `gpt-5.1` 部署； `az login` 已完成。
- Python 3.12+，以及 `pip install -r requirements.txt` 在存放庫根目錄執行，並
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 有權建立 Application Insights 資源和 Log Analytics 工作區， **Log Analytics 讀取者**
  可在其中執行查詢，以及 **Foundry 使用者** 可供專案的受控識別使用 (評估規則所需).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 並填妥預留位置。

## 1. 將 Application Insights 連線至專案

建立 Log Analytics 工作區和工作區型 Application Insights 資源，然後將其連線：
在 Foundry 入口網站中選擇 **操作 > 管理** (或 **建置 > 代理 > 追蹤記錄**) 然後 <strong>連線</strong> 一個
Application Insights 資源。提示和託管代理的伺服器端追蹤記錄隨即會自動傳送；
你無須加入任何程式碼。

入口網站只需按一下即可完成。若要使用指令碼操作，請先建立資源 `az`，然後新增一個類別為
的專案 `AppInsights` (該連線是 ARM 中專案的子項):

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

將連線字串放入 `.env` 並將元件的 ARM ID 設為 `APPLICATIONINSIGHTS_CONNECTION_STRING` 。建立 App Insights 資源亦會在你的資源群組中建立
`APPINSIGHTS_RESOURCE_ID`。 <em>故障異常</em> 智慧型偵測器
警示規則；請記得在 [清理](#clean-up).

## 2. 建立代理並發出追蹤記錄

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (用戶端追蹤記錄， <strong>預覽版</strong>) 會設定 Azure Monitor 匯出工具，透過專案 Responses 端點提出三條
問題並列印 **追蹤 ID**. 要求必須經由
專案端點，並附上 `agent_reference`；否則持續評估便無法看到這些要求。
除非你傳入 **，否則** 不會記錄提示和答案 `--record-content`；只在開發期間使用此項目。
`--entra-auth` 會使用你的 Entra 身分識別匯出，而非連線字串金鑰 (未經即時驗證).

遙測資料需要幾分鐘才會顯示在 Application Insights 中。等待一次，然後再查詢。連線
Application Insights 後，服務可能需要幾分鐘才會開始將伺服器端跨度傳送至該處：
在即時檢查中，連線後立即傳送的首三次執行只產生了用戶端跨度，而
稍後傳送的執行則同時產生兩者。若缺少伺服器端跨度，請稍等片刻後再提出更多問題。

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

以上價格僅為預留位置；請使用 Foundry 定價頁面上的最新數字。
代理跨度會寫入 `dependencies` 資料表。查詢所用的欄位均已在即時執行中觀察到：

| 中的欄位 `customDimensions` | 含義 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 產生跨度的代理及其版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 要求使用的模型和實際回應的模型 (回應會附帶日期後綴) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型呼叫的權杖數，位於 `chat` 跨度中 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 將追蹤記錄連結至對話或回應 |

有兩點可能令人意外：

- **每次執行會出現兩次.** 服務會發出 `invoke_agent <name>:<version>` 而啟用用戶端追蹤記錄時，
  你的程序也會發出 `invoke_agent <name>`。服務跨度具有 `gen_ai.agent.version`；執行次數、用量和
  錯誤查詢只保留該筆記錄，因此每次執行只會計算一次。
- <strong>模型名稱會帶有日期後綴</strong> (例如 `gpt-5.1-2025-11-13`)，因此應按模型分組，而非按部署名稱分組。

即時執行中觀察到 (3 條問題): `chat` p50 約為 1.7 秒，服務 `invoke_agent` p50 約為 2.5 秒，以及
266 個輸入權杖和 505 個輸出權杖。由於沒有任何失敗，錯誤查詢沒有傳回資料列。工具呼叫
失敗查詢 (`execute_tool`) 寫法相同，但 <strong>未經即時驗證</strong>: 示範代理沒有工具。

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

規則會在 `responseCompleted`時觸發，抽樣一定比例的回應 (`--sampling-rate`) 並透過
`--max-hourly-runs` (限制成本；服務預設為每小時 100 次執行)。每個抽樣回應會成為一項評估
執行，並由評估器評分 (預設評估器：相關性、任務遵循度、暴力內容)。在實際
流量中使用較低的抽樣率。 `scheduled` 變體 (`--interval-hours`, `--max-traces`) 會按時間間隔為近期追蹤記錄評分；此功能屬於
<strong>預覽版</strong> 而且 <strong>未經即時驗證</strong>.

即時結果：三個回應產生了三次已完成的執行。代理正確
拒絕的不相關請求，在相關性方面獲得 1.0 分，並未達到該門檻。這提醒我們，採取行動前應先閱讀失敗項目：
拒絕有時才是正確做法。

**使用哪個 API？?** 本課程使用 `openai_client.evals.create` 加上 `project_client.evaluation_rules.create_or_update`
，因為目前 Learn 的持續評估頁面記載的就是這種做法。OpenAI SDK 會列印
`DeprecationWarning` 訊息，指出 Evals API 已棄用，而 Learn 並未提及該 API。請在
開始建置前重新查看該頁面；本課堂不會臆測替代方案。

## 5. 使用以下項目查看即時記錄： `azd ai agent monitor`

如果是 <strong>託管</strong> 代理 (課堂 4、5 和 8) 你可以串流容器記錄：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

此方法不適用於本課堂的提示代理。這些旗標已參照 `azd ai agent monitor
--help` (azd agents 1.3.1) 進行檢查，但該指令 <strong>未經即時驗證</strong>.

## 6. 警示與儀表板 (後續內容)

除建立 Application Insights 時亦會建立 <em>故障異常</em> 警示規則外，均未經即時驗證。
Foundry 的 **建置 > 代理 > 監察** 索引標籤會顯示定期評估、排程紅隊測試 (預覽版)
和評估警示 (預覽版)。下一步是使用你自己的 KQL 建立 Azure Monitor 警示規則， (例如錯誤率高於
某個門檻) ；請根據 `kql_queries.py`.

## 已驗證項目

於 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，針對即時專案完成驗證：
建立資源、專案連線， `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 以及 `errors` 並以 `gen_ai.agent.version`作為最終篩選條件；已核對
原始的兩種跨度總數； `trace`, `latency` 以及 `tokens` 在較早一次執行中),
`create_evaluation_rule.py` (評估器、continuous、list、results、pause、resume、delete) 和清理。
該 `errors` 查詢沒有傳回資料列，因為沒有任何失敗，因此未在即時環境中測試其失敗路徑。
**未經即時驗證:** 排程規則、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具呼叫失敗查詢、警示規則和入口網站檢視畫面。
`tests/test_production_monitoring.py` 中的離線測試無須連線網絡。

## 清理

請依照以下次序刪除。先刪除排程規則，以停止產生費用：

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
| 查詢沒有傳回資料列 | 執行後等待幾分鐘；確認時間範圍和 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 電腦速度較慢；設定 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 評估執行以失敗告終 | 透過專案 Responses 端點，並附上 `agent_reference`. |
| 評估規則遭拒 | 為專案受控識別授予 **Foundry 使用者** 角色，範圍為 Foundry 資源。 |
| 查詢遭禁止 | 新增 **Log Analytics 讀取者** (以及受保護資料表的 Privileged Monitoring Data Reader). |
| 查詢 API 傳回 HTTP 429 | 輔助程式會退避並重試；請縮短時間範圍。 |
| 計數似乎重複 | 你正在計算用戶端和服務跨度；請按 `gen_ai.agent.version`. |

## 資源

- [為 Foundry 代理設定追蹤記錄](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [用戶端追蹤記錄 (預覽版)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持續評估和排程評估 (預覽版)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [監察代理儀表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 後續步驟

- 在 [課堂 9](../../../lesson-9-agent-optimizer).
- 中使用這些訊號改善代理，並以安全方式推出 [課堂 13](../../../lesson-13-agent-cicd).
- 使用 [課堂 10：例行作業](../lesson-10-routines/README.md) (預覽版).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->