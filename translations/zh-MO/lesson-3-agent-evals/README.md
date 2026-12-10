# 課程 3：使用 Microsoft Foundry 評估代理

歡迎來到 **"從零開始構建 AI 代理並投入生產"** 課程的第三課!

在 [課程 2](../lesson-2-agent-development/README.md) 中，你構建了代理。在本課中，你
將學習如何回答一個困難得多的問題： **它們的表現好嗎?** 交付一個
能夠運行的代理很容易；但要知道它是否正確路由、以你的資料為依據，以及是否
正確使用工具，才是區分演示和生產系統的關鍵。

本課將涵蓋：

- 為甚麼代理評估很重要，以及它與傳統測試有何不同
- 以下各項之間的分別： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 和 <strong>評估</strong>
- 我們將要衡量的多代理工作流程
- 內建的 **Microsoft Foundry 評估器** (相關性、依據性、工具呼叫準確性、工具輸出使用情況)
- 逐步講解評估管線，見 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何運行管線並解讀結果

---

## 為甚麼要評估代理？

傳統單元測試會斷言 `add(2, 2) == 4`。代理並非以這種方式運作——同一個
提示詞每次運行都可能產生不同的措辭，工具可能以不同順序呼叫，而
「正確」往往是程度問題，而非布林值。你無法斷言字串完全一致。

因此，你要從多個 <strong>品質維度</strong> 使用基於模型的 <em>評估器</em> (亦
稱為「LLM-as-a-judge」) ，並結合對工具使用情況的確定性檢查來評估代理。這讓你了解以下問題：

- 回答是否真正回應了問題？ (<strong>相關性</strong>)
- 回答是否有檢索到的資料支持，還是代理產生了幻覺？ (<strong>依據性</strong>)
- 代理是否使用正確的參數呼叫了正確的工具？ (<strong>工具呼叫準確性</strong>)
- 代理是否真正使用了工具返回的內容？ (<strong>工具輸出使用情況</strong>)

### 三個互補的品質層面

這些技術並非互相競爭——生產環境中的代理會同時使用三者：

| 層面 | 解答的問題 | 成本 | 運行時機 | 涵蓋於 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *代理逐步做了甚麼?* | 免費 (持續啟用) | 在生產環境中持續運行 | 本課 |
| <strong>冒煙測試</strong> | *代理是否可連接並遵循其基本提示詞?* | 成本低，數秒 | 每次部署 | [課程 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應有多 <strong>好</strong> 呢?* | 較慢，按模型用量計費 | 按需 / 每晚 / 發佈前 | 本課 |

冒煙測試回答「它壞了嗎？」；評估回答「它好嗎？」。你需要兩者。

---

## 先決條件

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理及向量儲存).
2. 一個 **Microsoft Foundry** 專案。
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 及已安裝的課程依賴項：

   ```bash
   pip install -r ../requirements.txt
   ```

5. 環境變數 (在此資料夾中建立一個 `.env` 檔案，或將它們匯出):

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。由代理的 `FoundryChatClient` <strong>及</strong> 評估輔助程式讀取。 |
   | `FOUNDRY_MODEL` | 供 <strong>代理</strong> 運行的模型部署 (例如 `gpt-5.1`). |
   | `VECTOR_STORE_ID` | 在課程 2 中建立的員工目錄向量儲存 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 由 <strong>評估器</strong> (使用的模型部署，預設為 `FOUNDRY_MODEL`，然後是 `gpt-5.1`) |

> 代理使用 `FoundryChatClient`，它會從帶有 `FOUNDRY_`前綴的
> 變數中讀取設定 (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`)。雲端評估輔助程式
> 使用 `azure-ai-projects` SDK，如果 `FOUNDRY_PROJECT_ENDPOINT` 未設定，便會回退至
> `AZURE_AI_PROJECT_ENDPOINT` ——因此，這兩個 `FOUNDRY_` 變數已足以
> 運行整個課程。
>
> 評估器本身也是由模型驅動，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 決定由哪個部署進行評判——它不一定要與你的
> 代理使用相同的模型。

---

## 我們要評估的工作流程

要評估某個流程，首先必須運行它。本課重用 <strong>開發人員入職</strong>
多代理工作流程：一個 <strong>分流</strong> 協調代理會將工作移交給三個專責代理。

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

此工作流程使用 Microsoft Agent Framework 的 <strong>移交</strong> 協調機制構建。對評估而言，
關鍵概念是 <strong>每個代理回合都會在伺服器端持久儲存</strong> ，並以一個
`response_id`識別。我們會將這些 ID 交給評估服務。

---

## 逐步解析評估管線

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 實作了一條六步管線。以下介紹每一步的作用
及其原因。

### 步驟 1——運行工作流程並追蹤回應 ID

工作流程使用 `run_stream(...)`執行，隨着事件以串流形式返回，程式碼會記錄每個代理產生的
`response_id` 及 `conversation_id` 。持久儲存的回應是評估的原始
材料——你評分的是 <em>真實</em> 且具有生產環境形式的回應，而非重新產生的
回應。

### 步驟 2——總結所擷取的內容

快速摘要會列印每個代理產生了多少個回應，讓你確認工作流程
確實運行了你打算評分的代理。

### 步驟 3——擷取最終回應

對每個代理，透過專案的 OpenAI 相容 `response_id` 用戶端擷取最後一個
的回應 (`project_client.get_openai_client().responses.retrieve(...)`) ，讓你預覽將要接受評判的
文字。

### 步驟 4——建立評估

建立評估時使用四個 **內建 Foundry 評估器**:

| 評估器 | `evaluator_name` | 衡量內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應是否回應了使用者的請求？ |
| 依據性 | `builtin.groundedness` | 回應是否有檢索到的/工具資料支持 (而非幻覺)? |
| 工具呼叫準確性 | `builtin.tool_call_accuracy` | 是否使用正確的參數呼叫了正確的工具？ |
| 工具輸出使用情況 | `builtin.tool_output_utilization` | 代理是否在回答中真正使用了工具結果？ |

每個評估器都以以下變數指定的部署進行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **為甚麼選這四個?** 相關性和依據性衡量 <em>回答品質</em>; 兩個工具
> 評估器則衡量 <em>代理行為</em> ——這是傳統 NLP 指標完全忽略的部分。對於
> 使用工具的多代理系統，工具指標往往能揭示真正的效能退化。

### 步驟 5——運行評估

所擷取的 `response_id`項會傳遞至 `evals.runs.create(...)` 作為資料來源。
服務會將每個儲存的回應交由每個評估器重新處理。

### 步驟 6——監察並讀取結果

程式碼會輪詢運行狀態，直至其為 `completed` 或 `failed`，然後列印結果數量及一個
**`report_url`** ——即直接連至 Foundry 入口網站的深層連結，讓你查看各指標的分數、
通過/失敗數量，以及各個接受評判的回應。

---

## 運行範例

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

預設情況下，它會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外兩個多意圖範例查詢
包含在 `run_evaluation_workflow()` 中——更改 `query` 變數，即可嘗試在單次運行中
涉及更多代理的路由情境。

預期的主控台輸出流程：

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

評估告訴你回應 <em>有多好</em> ； <strong>可觀測性</strong> 則告訴你 <em>發生了甚麼</em>
才產生這些回應——包括每次代理移交、工具呼叫、Token 數量和延遲。在 Microsoft Foundry 中，
代理運行會產生可在入口網站中查看的 OpenTelemetry 追蹤，而 Agent Framework 可以
只需一次呼叫，便將它們匯出至 Azure Monitor / Application Insights：

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

使用追蹤來 <strong>偵錯</strong> 低評估分數：當依據性下降時，追蹤會顯示
檔案搜尋工具是否沒有返回結果，或是返回了資料但代理隨後忽略了它 (這正是
工具輸出使用情況所評分的內容).

---

## 從「能運行」到「表現好」：如何在實務中使用

- **發佈前關卡.** 在推廣新的提示詞或模型之前，先針對一組固定且具代表性的查詢
  運行評估。將分數與上一版本比較——把分數下降視為
  退化。
- **每晚品質訊號.** 排程運行評估，以偵測資料或依賴項變更造成的
  偏移。
- **配合冒煙測試.** 來自 [課程 4 的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  是每次部署時的快速關卡；評估則是較慢但更深入的品質關卡。每次合併時運行成本低的測試，
  並按排程或在發佈前運行成本較高的評估。

---

## 現代化遷移說明

此範例正遷移至目前的 Microsoft Agent Framework Foundry API 介面
(`agent_framework.foundry`)。如果你正在更新程式碼，請參閱儲存庫根目錄中的
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) ，了解已驗證的遷移前/遷移後匯入及用戶端
對應關係 (例如 `AzureAIClient` -> `FoundryChatClient`，以及透過以下方式構建託管工具：
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`)。上述評估概念和
六步管線不受此次遷移影響。

---

## 資源

- [評估生成式 AI 模型和應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 的內建評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理移交協調](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->