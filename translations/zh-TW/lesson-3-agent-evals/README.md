# 第 3 課：使用 Microsoft Foundry 評估代理程式

歡迎來到 **"從零開始打造 AI 代理程式並推向正式環境"** 課程的第三課!

在 [第 2 課](../lesson-2-agent-development/README.md) 中，您已建立代理程式。在本課程中，您將學習如何回答一個難得多的問題：
它們到底好不好 **它們到底好不好?** 部署一個能夠
執行的代理程式很容易；但能否判斷它是否正確地進行路由、根據您的資料回答，以及是否妥善使用它的
工具，才是展示用原型與正式環境系統的分野。

本課程將涵蓋：

- 代理程式評估為何重要，以及它與傳統測試有何不同
- 以下概念之間的差異： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 與 <strong>評估</strong>
- 我們將要評量的多代理程式工作流程
- 內建的 **Microsoft Foundry 評估器** (相關性、根據性、工具呼叫準確度、工具輸出利用率)
- 逐步導覽 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行並解讀結果

---

## 為什麼要評估代理程式？

傳統的單元測試會斷言 `add(2, 2) == 4`。代理程式並非如此運作——每次執行時，相同的提示詞可能產生不同措辭，工具呼叫的順序也可能不同，而
「正確」往往有程度之分，而非單純的是非題。您無法對完全相同的字串進行斷言。
「正確」往往有程度之分，而非單純的是非題。您無法對完全相同的字串進行斷言。

相反地，您會依據 <strong>品質面向</strong> 使用以模型為基礎的 <em>評估器</em> (也
稱為「LLM-as-a-judge」) ，並搭配對工具使用情形的確定性檢查，來評估代理程式。這能讓您了解以下事項：

- 回答是否確實切合問題？ (<strong>相關性</strong>)
- 回答是否有擷取到的資料作為依據，還是代理程式捏造了內容？ (<strong>根據性</strong>)
- 代理程式是否使用正確的引數呼叫了正確的工具？ (<strong>工具呼叫準確度</strong>)
- 代理程式是否確實使用了工具傳回的內容？ (<strong>工具輸出利用率</strong>)

### 三個互補的品質層面

這些不是互相競爭的技術——正式環境中的代理程式會同時運用三者：

| 層面 | 回答的問題 | 成本 | 執行時機 | 涵蓋課程 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *代理程式逐步做了什麼?* | 免費 (持續啟用) | 在正式環境中持續進行 | 本課程 |
| <strong>冒煙測試</strong> | *代理程式是否可連線，並遵循基本提示詞?* | 成本低、耗時數秒 | 每次部署 | [第 4 課](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應 <strong>品質</strong> 如何?* | 較耗時，費用依模型用量計算 | 視需要 / 每晚 / 發布前 | 本課程 |

冒煙測試回答「有沒有壞掉？」；評估則回答「品質好不好？」。兩者都不可或缺。

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理程式 + 向量儲存區).
2. 一個 **Microsoft Foundry** 專案。
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已安裝課程相依套件：

   ```bash
   pip install -r ../requirements.txt
   ```

5. 環境變數 (建立一個 `.env` 檔案，放在此資料夾中，或將它們匯出):

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | 您的 Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。代理程式會讀取此設定的 `FoundryChatClient` <strong>與</strong> 評估輔助程式。 |
   | `FOUNDRY_MODEL` | 代理程式所使用的模型部署 <strong>代理程式</strong> 執行於 (例如 `gpt-5.1`). |
   | `VECTOR_STORE_ID` | 在第 2 課建立的員工目錄向量儲存區 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器所使用的模型部署 <strong>評估器</strong> (預設為 `FOUNDRY_MODEL`，接著 `gpt-5.1`) |

> 代理程式使用 `FoundryChatClient`，它會從 `FOUNDRY_`前綴的
> 變數 (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`)讀取設定。雲端評估輔助程式
> 使用 `azure-ai-projects` SDK，並會在以下項目未設定時改用 `FOUNDRY_PROJECT_ENDPOINT` 若
> `AZURE_AI_PROJECT_ENDPOINT` 未設定——因此只要設定這兩個 `FOUNDRY_` 變數，就足以
> 執行整個課程。
>
> 評估器本身也是由模型提供支援，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 可控制哪個部署會負責評判——它不必與您的代理程式使用相同的模型。
> 可控制哪個部署會負責評判——它不必與您的代理程式使用相同的模型。

---

## 我們要評估的工作流程

要評估某項功能，您得先執行它。本課程會沿用 <strong>開發人員入門</strong>
多代理程式工作流程：由 <strong>分類</strong> 協調器將工作交接給三個專業代理程式。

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
`response_id`識別。這些 ID 會傳給評估服務。

---

## 逐步說明評估流程

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 會實作由六個步驟組成的流程。以下說明各步驟的作用
以及原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

工作流程會使用 `run_stream(...)`執行；事件串流傳回時，程式碼會記錄每個代理程式所產生的
`response_id` 與 `conversation_id` 。已保存的回應是評估的原始
素材——評分的對象是 <em>真實的</em> 正式環境風格回應，而不是重新產生的
回應。

### 步驟 2 — 摘要已擷取的內容

簡短摘要會列印每個代理程式產生了多少個回應，讓您確認工作流程
確實執行了預計評分的代理程式。

### 步驟 3 — 擷取最終回應

會透過專案的 OpenAI 相容 `response_id` 用戶端，擷取每個代理程式最後一個
用戶端 (`project_client.get_openai_client().responses.retrieve(...)`) ，讓您預覽
將接受評判的文字。

### 步驟 4 — 建立評估

建立評估時會加入四個 **Foundry 內建評估器**:

| 評估器 | `evaluator_name` | 衡量內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應是否切合使用者的要求？ |
| 根據性 | `builtin.groundedness` | 回應是否有擷取到的/工具資料 (作為依據，而非捏造？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 是否使用正確的引數呼叫了正確的工具？ |
| 工具輸出利用率 | `builtin.tool_output_utilization` | 代理程式是否確實在回答中使用了工具結果？ |

每個評估器都會使用 `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **為什麼是這四項？?** 相關性與根據性衡量的是 <em>回答品質</em>; 而兩個工具
> 評估器衡量的是 <em>代理程式行為</em> ——這是傳統 NLP 指標完全無法涵蓋的部分。對於
> 使用工具的多代理程式系統而言，真正的退步往往藏在工具指標中。

### 步驟 5 — 執行評估

已擷取的 `response_id`會傳入 `evals.runs.create(...)` 作為資料來源。
服務會將每個已儲存的回應重新交由每個評估器評量。

### 步驟 6 — 監控並讀取結果

程式碼會輪詢執行狀態，直到狀態變為 `completed` 或 `failed`，然後列印結果數量與
**`report_url`** ——可直接連結至 Foundry 入口網站，供您檢視各項指標的分數、
通過/與未通過的數量，以及個別受評判的回應。

---

## 執行

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外也提供兩個多意圖範例查詢
於 `run_evaluation_workflow()` ——替換 `query` 變數即可嘗試會觸發更多代理程式的路由情境
，在一次執行中測試更多代理程式。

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

評估會告訴您回應 <em>品質如何</em> ；而 <strong>可觀測性</strong> 則會告訴您 <em>發生了什麼</em>
才產生這些回應——每次代理程式交接、工具呼叫、權杖數量與延遲時間。在 Microsoft Foundry 中，
代理程式執行會產生 OpenTelemetry 追蹤，您可以在入口網站中檢視；Agent Framework 也能
透過一次呼叫，將它們匯出至 Azure Monitor / Application Insights：

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

使用追蹤來 <strong>偵錯</strong> 評估分數不佳的情況：當根據性下降時，追蹤會顯示
檔案搜尋工具是否沒有傳回任何內容，或是傳回了代理程式接著忽略的資料 (而這
正是工具輸出利用率評分的內容).

---

## 從「能執行」到「品質好」：如何在實務中運用

- **發布前的品質關卡.** 在推廣新的提示詞或模型之前，先針對固定的一組代表性查詢執行評估。比較新舊版本的分數——若分數下降，應視為
  退步。
  退步。
- **每晚品質指標.** 排程執行評估，以偵測資料或相依性變更所造成的偏移
  。
- **搭配冒煙測試.** 「 [第 4 課的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  」是每次部署時快速執行的品質關卡；評估則是較慢、深入的品質關卡。每次合併時執行成本低的
  測試，並依排程或發布前執行成本較高的測試。

---

## 現代化更新說明

此範例正在移轉至最新版 Microsoft Agent Framework Foundry API
(`agent_framework.foundry`)。若您正在更新程式碼，請參閱儲存庫根目錄中的
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) ，以查看經驗證的移轉前後/匯入與用戶端
對應 (，例如 `AzureAIClient` -> `FoundryChatClient`，以及透過
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`)建構代管工具。上述評估概念與
六步驟流程不會因這次移轉而改變。

---

## 資源

- [評估生成式 AI 模型與應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 內建評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理程式交接協調流程](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->