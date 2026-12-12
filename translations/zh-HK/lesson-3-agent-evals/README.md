# 第 3 課：使用 Microsoft Foundry 評估智能代理

歡迎來到 **"由零開始建構 AI 智能代理並投入生產"** 課程的第三課!

在 [第 2 課](../lesson-2-agent-development/README.md) 中，你建構了智能代理。在本課中，你
將學習如何回答一個難得多的問題： **它們表現得好嗎?** 部署一個
能夠執行的智能代理很容易；但要知道它能否正確路由、能否以你的資料為依據，以及是否妥善使用其
工具，才是示範與生產系統的分野。

本課將涵蓋：

- 為何智能代理評估很重要，以及它與傳統測試有何不同
- 以下概念的分別： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 和 <strong>評估</strong>
- 我們將會量度的多智能代理工作流程
- 內置的 **Microsoft Foundry 評估器** (相關性、基礎性、工具呼叫準確度、工具輸出利用率)
- 評估流程的逐步講解，當中會用到 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行及解讀結果

---

## 為何要評估智能代理？

傳統單元測試會斷言 `add(2, 2) == 4`。智能代理並非如此運作——同一個
提示詞每次執行都可能產生不同措辭，工具呼叫次序也可能不同，而
「正確」往往是程度問題，而非布林值。你無法針對完全相同的字串作出斷言。

相反，你會從以下方面評估智能代理的 <strong>品質維度</strong> 並使用基於模型的 <em>評估器</em> (亦
稱為「LLM 作裁判」) 以及對工具使用情況進行確定性檢查。這會告訴你：

- 答案有否真正回應問題？ (<strong>相關性</strong>)
- 答案是否有檢索到的資料支持，還是智能代理產生了幻覺？ (<strong>基礎性</strong>)
- 智能代理有否使用正確的引數呼叫正確的工具？ (<strong>工具呼叫準確度</strong>)
- 智能代理有否真正使用工具傳回的內容？ (<strong>工具輸出利用率</strong>)

### 三個互補的品質層面

這些並非互相競爭的技術——生產環境中的智能代理會同時使用三者：

| 層面 | 要回答的問題 | 成本 | 執行時機 | 本課涵蓋 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *智能代理逐步做了甚麼?* | 擷取及保留遙測資料可能會產生費用 | 設定完成後，在生產環境中持續執行 | 本課 |
| <strong>冒煙測試</strong> | *智能代理是否可連線，並遵循基本提示詞?* | 一次或多次即時模型呼叫 | 本課程會在部署後手動執行 | [第 4 課](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應的 <strong>品質</strong> 如何?* | 較慢，按模型用量計費 | 按需要 / 每晚 / 發布前 | 本課 |

冒煙測試回答「有沒有出問題？」；評估則回答「表現好不好？」兩者都不可或缺。

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (的智能代理和向量儲存).
2. 一個 **Microsoft Foundry** 專案，並為評審模型設定 **Foundry User** 角色及聊天部署。請查看 [雲端評估先決條件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已啟用第 2 課的虛擬環境。請在存放庫根目錄執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 重用存放庫根目錄中的 `.env`:

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。智能代理的 `FoundryChatClient` <strong>和</strong> 評估輔助程式會讀取此值。 |
   | `FOUNDRY_MODEL` | 智能代理所用的 <strong>模型部署</strong> 預設使用 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用於編碼請求的部署 (預設為 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 在第 2 課建立的員工名錄向量儲存 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器所用的模型部署 <strong>由評估器使用</strong> (預設為 `FOUNDRY_MODEL`，然後 `gpt-5.1`) |

> 評估器本身亦由模型驅動，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 用來指定負責評審的部署——不一定要與你的
> 智能代理所用的模型相同。

---

## 我們要評估的工作流程

要評估某個項目，首先要執行它。本課會重用 <strong>開發人員入職流程</strong>
多智能代理工作流程：一個 <strong>分流</strong> 協調器會交接工作給三個專家智能代理。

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

此工作流程使用 Microsoft Agent Framework 的 <strong>交接</strong> 協調機制建構。評估的關鍵
概念是 <strong>每個智能代理回合都會在伺服器端保存</strong> 並以一個
`response_id`識別。這些 ID 就是我們交給評估服務的資料。

---

## 逐步了解評估流程

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 會實作一個六步驟流程。以下說明每個步驟的作用
及其原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

範例會在每個智能代理的預設選項中傳入 `store=True` ，然後執行 `workflow.run(query, stream=True)`。對於每個智能代理，它會記錄每個獨立的 `AgentResponseUpdate.response_id`。回應 ID 用來識別一個已儲存的模型回應，而非整段對話。已保存的回應是評估的原始
素材——你評分的是 <em>真實</em> 、符合生產環境特性的回應，而非重新產生的
回應。

### 步驟 2 — 摘要已擷取的內容

快速摘要會列印每個智能代理產生了多少個回應，讓你確認工作流程
確實執行了你打算評分的智能代理。

### 步驟 3 — 擷取最終回應

每個智能代理的最後一個 `response_id` 會透過專案的 OpenAI 相容
用戶端擷取 (`project_client.get_openai_client().responses.retrieve(...)`) 讓你預覽
將接受評審的文字。

### 步驟 4 — 建立評估

評估會使用四個 **內置 Foundry 評估器建立**:

| 評估器 | `evaluator_name` | 量度內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應有否回應使用者的要求？ |
| 基礎性 | `builtin.groundedness` | 回應是否有檢索到的/工具資料 (支持，而非憑空捏造？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 有否使用正確的引數呼叫正確的工具？ |
| 工具輸出利用率 | `builtin.tool_output_utilization` | 智能代理有否在答案中真正使用工具結果？ |

每個評估器都會使用由以下項目指定的部署進行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **為甚麼選這四項?** 相關性和基礎性量度的是 <em>答案品質</em>; 而兩個工具
> 評估器量度的是 <em>智能代理行為</em> ——這正是傳統 NLP 指標完全無法捕捉的部分。對於
> 使用工具的多智能代理系統，工具指標往往最能揭示真正的回歸問題。

### 步驟 5 — 執行評估

已擷取的 `response_id`會傳入 `evals.runs.create(...)` 作為資料來源。
服務會使用每個評估器重新評估每個已儲存的回應。

### 步驟 6 — 監察並查看結果

完成後，範例會列印結果數目及一個
**`report_url`** ——這是通往 Foundry 入口網站的深層連結，你可在其中查看各項指標的分數、
通過/和失敗數目，以及個別經評審的回應。執行失敗或取消時會引發錯誤。範例會在 15 分鐘後停止輪詢；但這並不會 <strong>取消</strong> 雲端執行。請使用列印出的 ID 到入口網站查看。

---

## 執行

```bash
python lesson-3-agent-evals/agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外還有兩個用於學習和編碼的範例查詢
收錄於 `run_evaluation_workflow()` ——更換 `query` 變數即可嘗試會執行更多智能代理的路由情境
在一次執行中。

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

評估會告訴你 <em>回應表現如何</em> ； <strong>可觀測性</strong> 則會告訴你 <em>發生了甚麼事</em>
才產生這些回應。評估指令碼使用已儲存的回應 ID，不會啟用追蹤，也不需要 Application Insights 資源。如要選擇啟用，請將 Application Insights 連接至專案，在虛擬環境中安裝可選的匯出工具，並在 `create_agents`中建構 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

後立即啟用一次。使用追蹤調查低分原因：例如，員工智能代理有否呼叫檔案搜尋？處理真實員工資料時，請勿記錄敏感內容。擷取及保留遙測資料可能會產生費用。

---

## 從「能執行」到「表現好」：如何在實務中運用

- **發布前關卡.** 在推廣新提示詞或模型之前，先使用一組具代表性的固定查詢執行評估
  。將分數與上一個版本比較——若分數下降，應視為
  回歸問題。
- **每晚品質訊號.** 安排評估執行，以偵測資料或相依項目變更所造成的
  漂移。
- **配合冒煙測試.** 針對已部署端點執行 [第 4 課的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  。按排程或在發布前執行評估，以深入檢查品質；在本課程中，兩種即時檢查都不會在每次合併時自動執行。

---

## SDK 相容性注意事項

範例使用專案範圍的 OpenAI 用戶端及 [已儲存回應評估合約](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。跟隨教學時，請保留課程指定版本的相依項目。如果某項工具專屬指標沒有分數，請檢查該回應是否真的包含工具呼叫或工具輸出；只有交接的回覆並非完整答案。

OpenAI 用戶端程式庫可能會就 OpenAI Evals API 發出棄用警告。本範例呼叫的是 **你的 Foundry 專案端點**, ，而非 `api.openai.com`；Azure 服務合約請參閱上方的 Microsoft Foundry 指南。

---

## 下一步

評估不會在推出後就此結束。 [第 12 課](../lesson-12-production-monitoring/README.md) 會透過持續評估為即時流量評分， [第 9 課](../lesson-9-agent-optimizer/README.md) 則會使用評估資料集自動改進智能代理 (預覽版)，而 [第 13 課](../lesson-13-agent-cicd/README.md) 會將評估和冒煙測試設為提取要求關卡。

---

## 資源

- [評估生成式 AI 模型及應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 的內置評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [智能代理交接協調機制](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示詞智能代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示詞智能代理中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管智能代理的韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 智能代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式智能代理與自訂引擎智能代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [智能代理追蹤概覽及成本考量](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->