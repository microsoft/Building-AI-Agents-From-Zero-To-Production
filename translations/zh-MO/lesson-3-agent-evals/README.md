# 課堂 3：使用 Microsoft Foundry 評估代理程式

歡迎來到 **"由零開始構建 AI 代理程式並投入生產"** 課程的第三課!

在 [課堂 2](../lesson-2-agent-development/README.md) 中，你構建了代理程式。本課將
學習如何回答一個難得多的問題： **它們表現得好嗎?** 部署一個能夠
運行的代理程式很容易；但要知道它是否正確路由、是否以你的資料為依據，以及是否妥善使用其
工具，才是示範與生產系統的分野。

本課將涵蓋：

- 為何代理程式評估至關重要，以及它與傳統測試有何不同
- 以下概念之間的分別： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 與 <strong>評估</strong>
- 我們將衡量的多代理程式工作流程
- 內置的 **Microsoft Foundry 評估器** (相關性、依據性、工具呼叫準確度、工具輸出利用率)
- 評估管道的逐步介紹，當中會用到 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行及閱讀結果

---

## 為何要評估代理程式？

傳統的單元測試會斷言 `add(2, 2) == 4`。代理程式並非如此運作——每次執行時，同一個
提示可以產生不同的措辭，工具可以按不同次序呼叫，而
「正確」往往是程度問題，而非布林值。你無法對精確字串作出斷言。

相反，你會從多個 <strong>品質維度</strong> 運用基於模型的 <em>評估器</em> (（亦
稱為「LLM 作為評審」）) 以及對工具使用情況作確定性檢查，來評估代理程式。這可以讓你了解以下事項：

- 回答是否真的切合問題？ (<strong>相關性</strong>)
- 回答是否有檢索到的資料支持，還是代理程式產生了幻覺？ (<strong>依據性</strong>)
- 代理程式是否以正確的參數呼叫了正確的工具？ (<strong>工具呼叫準確度</strong>)
- 代理程式是否真的使用了工具傳回的內容？ (<strong>工具輸出利用率</strong>)

### 三個互補的品質層面

這些並非互相競爭的技術——生產環境中的代理程式會同時使用三者：

| 層面 | 所回答的問題 | 成本 | 執行時機 | 本課涵蓋 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *代理程式逐步做了甚麼?* | 遙測資料的匯入及保留可能會產生費用 | 設定後在生產環境中持續執行 | 本課 |
| <strong>冒煙測試</strong> | *代理程式是否可連線並遵循基本提示?* | 一次或多次即時模型呼叫 | 本課程中於部署後手動執行 | [課堂 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應有多 <strong>好</strong> ？?* | 速度較慢，按模型用量計費 | 按需 / 每晚 / 發佈前 | 本課 |

冒煙測試回答「是否出問題了？」；評估則回答「表現好嗎？」兩者都需要。

---

## 先決條件

1. 已完成 [課堂 2](../lesson-2-agent-development/README.md) (代理程式及向量儲存庫).
2. 一個 **Microsoft Foundry** 專案，並配有 **Foundry 使用者** 角色，以及供評審使用的聊天部署。請查看 [雲端評估先決條件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已啟用課堂 2 的虛擬環境。在儲存庫根目錄中執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 沿用儲存庫根目錄中的 `.env`:

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。代理程式會讀取 `FoundryChatClient` <strong>及</strong> 評估輔助程式會讀取。 |
   | `FOUNDRY_MODEL` | 代理程式所使用的 <strong>模型部署</strong> 預設值為 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用於程式編寫請求的部署 (預設為 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 在課堂 2 中建立的員工目錄向量儲存庫 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器使用的模型部署 <strong>部署</strong> (預設為 `FOUNDRY_MODEL`，然後 `gpt-5.1`) |

> 評估器本身亦由模型提供支援，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 用來指定負責評審的部署——不必與你的
> 代理程式所使用的模型相同。

---

## 我們要評估的工作流程

要評估某項功能，首先必須執行它。本課沿用 <strong>開發人員入職指引</strong>
多代理程式工作流程：一個 <strong>分流</strong> 協調器會將工作交給三個專業代理程式。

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

此工作流程使用 Microsoft Agent Framework 的 <strong>交接式</strong> 協調機制構建。評估的關鍵
概念是 <strong>每個代理程式回合都會儲存在伺服器端</strong> 並以一個
`response_id`識別。這些 ID 會交給評估服務。

---

## 逐步執行評估管道

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 實作了由六個步驟組成的管道。以下說明各步驟的作用
及其原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

範例會在每個代理程式的預設選項中傳入 `store=True` ，並執行 `workflow.run(query, stream=True)`。對於每個代理程式，它會記錄每個獨立的 `AgentResponseUpdate.response_id`。回應 ID 用以識別一個已儲存的模型回應，而非整段對話。已儲存的回應是評估的原始
素材——你評分的是 <em>真實的</em> 生產環境式回應，而不是重新生成的
回應。

### 步驟 2 — 總結已擷取的內容

簡短摘要會列印每個代理程式產生了多少個回應，讓你確認工作流程
確實運行了你打算評分的代理程式。

### 步驟 3 — 擷取最終回應

系統會透過專案的 OpenAI 相容 `response_id` 用戶端
擷取每個代理程式的最後一個 (`project_client.get_openai_client().responses.retrieve(...)`) ，讓你預覽
將會接受評審的文字。

### 步驟 4 — 建立評估

建立評估時會使用四個 **Foundry 內置評估器**:

| 評估器 | `evaluator_name` | 衡量內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應是否切合使用者的請求？ |
| 依據性 | `builtin.groundedness` | 回應是否有檢索到的/工具資料 (支持，而非憑空捏造？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 是否以正確的參數呼叫了正確的工具？ |
| 工具輸出利用率 | `builtin.tool_output_utilization` | 代理程式是否真的在回答中使用了工具結果？ |

每個評估器都會使用由以下項目指定的部署進行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **為何選用這四項?** 相關性和依據性衡量 <em>回答品質</em>; 另外兩個工具
> 評估器則衡量 <em>代理程式行為</em> ——這是傳統 NLP 指標完全無法涵蓋的部分。對於
> 使用工具的多代理程式系統，工具指標往往最能揭示真正的回歸問題。

### 步驟 5 — 執行評估

已擷取的 `response_id`回應 `evals.runs.create(...)` 會作為資料來源傳入。
服務會透過每個評估器重新處理每個已儲存的回應。

### 步驟 6 — 監察並閱讀結果

完成後，範例會列印結果數量及一個
**`report_url`** ——可直接連結至 Foundry 入口網站，讓你查看各項指標分數、
通過/及失敗次數，以及個別受評審的回應。執行失敗或取消時會引發錯誤。範例會在 15 分鐘後停止輪詢；這並 <strong>不會</strong> 取消雲端執行。請使用列印出的 ID 到入口網站查看。

---

## 執行

```bash
python lesson-3-agent-evals/agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另有兩個用於學習和程式編寫的範例查詢
包含在 `run_evaluation_workflow()` 中——更換 `query` 變數以嘗試不同的路由情境
，讓單次執行涵蓋更多代理程式。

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

評估會告訴你 <em>回應表現有多好</em> ； <strong>可觀測性</strong> 則會告訴你 <em>發生了甚麼事</em>
才產生這些回應。評估指令碼使用已儲存的回應 ID，不會啟用追蹤，也不需要 Application Insights 資源。如要選擇啟用，請將 Application Insights 連線至專案，在虛擬環境中安裝可選的匯出工具，並在構建 `create_agents`後立即啟用一次 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

使用追蹤調查低分原因：例如，員工代理程式是否曾呼叫檔案搜尋？處理真實員工資料時，請關閉敏感內容記錄。遙測資料的匯入及保留可能會產生費用。

---

## 從「能執行」到「表現良好」：實際應用方法

- **發佈前關卡.** 在將新提示或模型
  升級前，先針對固定的一組具代表性查詢執行評估。將分數與上一版本比較——分數下降應視為
  回歸。
- **每晚品質訊號.** 安排評估執行，以偵測資料或相依項目
  變更帶來的偏移。
- **配合冒煙測試.** 使用 [課堂 4 的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  測試已部署的端點。深度品質檢查可透過定期安排或在發佈前執行評估；本課程中，這兩種即時檢查都不會在每次合併時自動執行。

---

## SDK 相容性注意事項

範例使用專案範圍的 OpenAI 用戶端，以及 [已儲存回應評估合約](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。按照本逐步指南操作時，請保留課程中鎖定的相依項目。如果某項工具專屬指標沒有分數，請檢查該回應是否真的包含工具呼叫或其輸出；僅有交接的回覆並非完整答案。

OpenAI 用戶端程式庫可能會就 OpenAI Evals API 發出棄用警告。此範例呼叫 **你的 Foundry 專案端點**, 而非 `api.openai.com`；Azure 服務合約請參閱上方的 Microsoft Foundry 指引。

---

## 下一步

評估不會在上線後停止。 [課堂 12](../lesson-12-production-monitoring/README.md) 會透過持續評估為即時流量評分； [課堂 9](../lesson-9-agent-optimizer/README.md) 則會使用評估資料集自動改進代理程式，當中提供 (預覽)；而 [課堂 13](../lesson-13-agent-cicd/README.md) 會將評估及冒煙測試設為提取要求關卡。

---

## 資源

- [評估生成式 AI 模型及應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 內置評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理程式交接協調](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [代理程式追蹤概覽及成本考量](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->