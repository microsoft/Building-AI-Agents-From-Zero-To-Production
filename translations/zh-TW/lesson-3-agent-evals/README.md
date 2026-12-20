# 課程 3：使用 Microsoft Foundry 評估代理程式

歡迎來到 **"從零到正式環境打造 AI 代理程式"** 課程的第三堂課!

在 [課程 2](../lesson-2-agent-development/README.md) 中，你打造了代理程式。本課程將
學習如何回答一個難得多的問題： **它們表現得好嗎?** 部署一個
能執行的代理程式很簡單；但要知道它是否正確路由、是否以你的資料為依據，以及是否妥善使用
工具，才是展示用範例與正式環境系統的差別。

本課程將涵蓋：

- 為什麼代理程式評估很重要，以及它與傳統測試有何不同
- 以下概念之間的差異： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 以及 <strong>評估</strong>
- 我們將衡量的多代理程式工作流程
- 內建的 **Microsoft Foundry 評估器** (相關性、依據性、工具呼叫準確度、工具輸出運用率)
- 逐步介紹評估流程 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行並解讀結果

---

## 為什麼要評估代理程式？

傳統的單元測試會斷言 `add(2, 2) == 4`。代理程式的運作方式並非如此——同一個
提示每次執行可能產生不同措辭，工具的呼叫順序也可能不同，而且
「正確」往往有程度之分，而非單純的是非題。你無法針對完全相同的字串進行斷言。

相反地，你會從各種 <strong>品質面向</strong> 使用以模型為基礎的 <em>評估器</em> (（也
稱為「LLM 作為裁判」）) 來評估代理程式，並對工具使用情況進行確定性檢查。這能讓你了解以下事項：

- 回答是否確實回應了問題？ (<strong>相關性</strong>)
- 回答是否有擷取到的資料作為依據，還是代理程式產生了幻覺？ (<strong>依據性</strong>)
- 代理程式是否使用正確的引數呼叫正確的工具？ (<strong>工具呼叫準確度</strong>)
- 代理程式是否確實使用了工具傳回的內容？ (<strong>工具輸出運用率</strong>)

### 三個相輔相成的品質層面

這些並非互相競爭的技術——正式環境中的代理程式會同時使用這三者：

| 層面 | 要回答的問題 | 成本 | 執行時機 | 涵蓋課程 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *代理程式逐步做了什麼?* | 遙測資料的擷取與保留可能會產生費用 | 設定完成後，在正式環境中持續執行 | 本課程 |
| <strong>冒煙測試</strong> | *代理程式是否可連線，並遵循基本提示?* | 一次或多次即時模型呼叫 | 本課程中於部署後手動執行 | [課程 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回答的 <strong>品質</strong> 如何?* | 速度較慢，費用依模型用量計算 | 視需要 / 每晚 / 發布前 | 本課程 |

冒煙測試回答「有沒有故障？」；評估回答「表現好不好？」兩者都不可或缺。

---

## 先決條件

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理程式與向量儲存區).
2. 一個 **Microsoft Foundry** 專案，並具備 **Foundry 使用者** 角色，以及供評審使用的聊天部署。請查看 [雲端評估先決條件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已啟用課程 2 的虛擬環境。請在儲存庫根目錄執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 沿用儲存庫根目錄中的 `.env`:

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。代理程式會讀取 `FoundryChatClient` <strong>以及</strong> 評估輔助程式。 |
   | `FOUNDRY_MODEL` | 代理程式所使用的 <strong>模型</strong> 部署 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用於程式設計請求的部署 (預設為 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 在課程 2 中建立的員工目錄向量儲存區 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器使用的模型部署 <strong>由</strong> (預設為 `FOUNDRY_MODEL`，接著 `gpt-5.1`) |

> 評估器本身也是由模型驅動，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 會控制用於評審的部署——不必與你的
> 代理程式使用的模型相同。

---

## 我們要評估的工作流程

若要評估某個項目，首先必須執行它。本課程會重複使用 <strong>開發人員入職</strong>
多代理程式工作流程：由一個 <strong>分流</strong> 協調器交接給三個專家代理程式。

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

此工作流程使用 Microsoft Agent Framework 的 <strong>交接</strong> 協調流程建置。評估的關鍵
概念是 <strong>每個代理程式回合都會在伺服器端保存</strong> 並以一個
`response_id`識別。這些 ID 就是我們傳給評估服務的資料。

---

## 逐步介紹評估流程

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 會實作六個步驟的流程。以下說明各步驟的作用
及其原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

範例會在每個代理程式的預設選項中傳入 `store=True` ，然後執行 `workflow.run(query, stream=True)`。範例會記錄每個代理程式的每個不重複 `AgentResponseUpdate.response_id`。回應 ID 代表一筆已儲存的模型回應，而不是整段對話。已保存的回應是評估的原始
素材——你評分的是 <em>真實的</em> 正式環境型態回應，而非重新產生的
回應。

### 步驟 2 — 摘要已擷取的內容

快速摘要會列印每個代理程式產生的回應數量，讓你確認工作流程
確實執行了你打算評分的代理程式。

### 步驟 3 — 擷取最終回應

會透過專案的 OpenAI 相容 `response_id` 用戶端擷取每個代理程式的最後一個
， (`project_client.get_openai_client().responses.retrieve(...)`) 以便預覽
將接受評審的文字。

### 步驟 4 — 建立評估

建立評估時會使用四個 **Foundry 內建評估器**:

| 評估器 | `evaluator_name` | 衡量內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應是否處理了使用者的請求？ |
| 依據性 | `builtin.groundedness` | 回應是否有擷取到的/工具資料作為依據 (而非憑空捏造？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 是否使用正確的引數呼叫了正確的工具？ |
| 工具輸出運用率 | `builtin.tool_output_utilization` | 代理程式是否確實在回答中使用了工具結果？ |

每個評估器都會使用由以下項目指定的部署進行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **為什麼選這四項？?** 相關性和依據性衡量的是 <em>回答品質</em>; 兩個工具
> 評估器衡量的是 <em>代理程式行為</em> ——這是傳統 NLP 指標完全無法涵蓋的部分。對於
> 使用工具的多代理程式系統而言，工具指標往往最能揭露真正的退步。

### 步驟 5 — 執行評估

擷取到的 `response_id`會作為資料來源傳入 `evals.runs.create(...)` 。此
服務會使用每個評估器重新評估每筆已儲存的回應。

### 步驟 6 — 監控並讀取結果

完成後，範例會列印結果數量和一個
**`report_url`** ——可直接連至 Foundry 入口網站的深層連結，供你檢視各指標的分數、
通過/與失敗的數量，以及個別評審過的回應。執行失敗或遭取消時會引發錯誤。範例會在輪詢 15 分鐘後停止；但這 <strong>不會</strong> 取消雲端執行。請使用列印出的 ID 前往入口網站查看。

---

## 執行

```bash
python lesson-3-agent-evals/agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外還提供兩個用於學習和程式設計的範例查詢
，位於 `run_evaluation_workflow()` ——替換 `query` 變數即可嘗試會路由至更多代理程式的情境
，在單次執行中測試更多代理程式。

預期的主控台流程：

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## 可觀測性與追蹤

評估會告訴你 <em>回答的品質</em> 如何； <strong>可觀測性</strong> 則會告訴你 <em>發生了什麼事</em>
才產生這些回答。評估指令碼會使用已儲存的回應 ID，不會啟用追蹤，也不需要 Application Insights 資源。若要選擇啟用，請將 Application Insights 連線至專案，在虛擬環境中安裝選用的匯出工具，並在 `create_agents`中建構完成後立即啟用一次 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

使用追蹤調查低分的原因：例如，員工代理程式是否完全沒有呼叫檔案搜尋？處理真實員工資料時，請勿啟用敏感內容記錄。遙測資料的擷取與保留可能會產生費用。

---

## 從「能執行」到「表現好」：如何在實務中運用

- **發布前檢查關卡.** 在
  升級新提示或模型之前，先使用固定且具代表性的查詢集執行評估。將分數與先前版本比較——分數下降應視為
  退步。
- **每晚品質指標.** 排程執行評估，以便偵測資料或相依項目的
  變更所造成的偏移。
- **搭配冒煙測試.** 對已部署的端點執行 [課程 4 的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  。定期排程評估，或在發布前執行，以深入檢查品質；在本課程中，這兩種即時檢查都不會在每次合併時自動執行。

---

## SDK 相容性注意事項

範例使用專案範圍的 OpenAI 用戶端，以及 [已儲存回應的評估合約](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。依照教學操作時，請使用課程中固定的相依項目版本。如果某項工具專用指標沒有分數，請確認該回應是否真的包含工具呼叫或其輸出；只有交接的回覆並不算完整答案。

OpenAI 用戶端程式庫可能會針對 OpenAI 的 Evals API 發出已棄用警告。此範例呼叫的是 **你的 Foundry 專案端點**, 而不是 `api.openai.com`；Azure 服務合約請參閱上方的 Microsoft Foundry 指南。

---

## 接下來的方向

評估不會在推出後就此結束。 [課程 12](../lesson-12-production-monitoring/README.md) 會透過持續評估為即時流量評分， [課程 9](../lesson-9-agent-optimizer/README.md) 會使用評估資料集自動改進代理程式 (預覽)，而 [課程 13](../lesson-13-agent-cicd/README.md) 則會將評估和冒煙測試設為提取要求的檢查關卡。

---

## 資源

- [評估生成式 AI 模型與應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 的內建評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理程式交接協調流程](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與代管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [代理程式追蹤概觀與成本考量](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->