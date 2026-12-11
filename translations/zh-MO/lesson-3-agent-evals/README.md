# 第 3 課：使用 Microsoft Foundry 評估代理

歡迎來到 **"《從零開始構建 AI 代理並投入正式環境》"** 課程的第三課!

在 [第 2 課](../lesson-2-agent-development/README.md) 中，你構建了代理。在本課中，你
將學習如何回答一個難得多的問題： **它們的表現究竟如何?** 部署一個能夠
運作的代理很容易；但要知道它是否能正確路由、是否以你的資料為依據，以及是否能妥善使用其
工具，才是示範與正式環境系統的分別。

本課將涵蓋：

- 為何代理評估很重要，以及它與傳統測試有何不同
- 以下概念的分別： <strong>可觀測性</strong>, <strong>冒煙測試</strong>, 與 <strong>評估</strong>
- 我們將會度量的多代理工作流程
- 內置的 **Microsoft Foundry 評估器** (相關性、基礎性、工具呼叫準確度、工具輸出利用率)
- 評估流程的逐步講解，位於 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行及解讀結果

---

## 為何要評估代理？

傳統單元測試會斷言 `add(2, 2) == 4`。代理的運作方式並非如此——同一個
提示每次執行都可能產生不同措辭，工具的呼叫次序也可能不同，而且
「正確」往往有程度之分，而非簡單的是非題。你無法對完全相同的字串作出斷言。

相反，你會根據 <strong>品質維度</strong> 使用以模型為基礎的 <em>評估器</em> (（亦
稱為「LLM 作為評判者」）) 來評估代理，並對工具使用情況進行確定性檢查。這能讓你了解以下事項：

- 答案是否確實回應了問題？ (<strong>相關性</strong>)
- 答案是否有檢索到的資料作為依據，還是代理產生了幻覺？ (<strong>基礎性</strong>)
- 代理是否使用正確引數呼叫了正確工具？ (<strong>工具呼叫準確度</strong>)
- 代理是否確實使用了工具傳回的內容？ (<strong>工具輸出利用率</strong>)

### 三個互補的品質層面

這些並非互相競爭的技術——正式環境中的代理會同時使用三者：

| 層面 | 要回答的問題 | 成本 | 執行時機 | 本課涵蓋 |
|-------|--------------------|------|--------------|------------|
| **可觀測性 / 追蹤** | *代理逐步做了甚麼?* | 遙測資料的擷取與保留可能會產生費用 | 設定後，在正式環境中持續進行 | 本課 |
| <strong>冒煙測試</strong> | *代理是否可連線並遵循基本提示?* | 一次或多次即時模型呼叫 | 本課程中於部署後手動執行 | [第 4 課](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應 <strong>品質</strong> 如何?* | 速度較慢，並按模型用量計費 | 按需 / 每晚 / 發布前 | 本課 |

冒煙測試回答「有沒有故障？」；評估回答「表現好不好？」兩者都不可或缺。

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理 + 向量儲存區).
2. 一個 **Microsoft Foundry** 專案，並具備 **Foundry User** 角色，以及供評判使用的聊天部署。請查看 [雲端評估先決條件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已登入： `az login`.
4. **Python 3.12+** 並已啟用第 2 課的虛擬環境。在儲存庫根目錄執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 沿用儲存庫根目錄中的 `.env`:

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。代理會讀取此值，以供 `FoundryChatClient` <strong>和</strong> 評估輔助程式使用。 |
   | `FOUNDRY_MODEL` | 代理所用的模型部署 <strong>代理</strong> 會在此部署上執行 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用於編碼請求的部署 (預設為 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 在第 2 課中建立的員工名錄向量儲存區 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器所用的模型部署 <strong>評估器</strong> (預設為 `FOUNDRY_MODEL`，然後 `gpt-5.1`) |

> 評估器本身也由模型驅動，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 會控制用哪個部署進行評判——不一定要使用代理所用的同一個模型。
> 代理使用。

---

## 我們要評估的工作流程

要評估某項內容，首先必須執行它。本課會重用 <strong>開發人員入職指引</strong>
多代理工作流程：一個 <strong>分流</strong> 協調器會將工作交接給三個專家代理。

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

此工作流程以 Microsoft Agent Framework 的 <strong>交接</strong> 協調流程構建。評估的關鍵
概念是 <strong>每個代理回合都會在伺服器端持久化儲存</strong> 並以一個
`response_id`識別。這些 ID 就是我們交給評估服務的內容。

---

## 逐步了解評估流程

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 實作了六步驟流程。以下說明每個步驟的作用
及其原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

範例會在每個代理的預設選項中傳入 `store=True` ，然後執行 `workflow.run(query, stream=True)`。對每個代理，範例都會記錄每個獨立的 `AgentResponseUpdate.response_id`。回應 ID 識別的是一個已儲存的模型回應，而非整段對話。已持久化儲存的回應是評估的原始
素材——你評分的是 <em>實際</em> 符合正式環境情況的回應，而不是重新生成的
回應。

### 步驟 2 — 摘要已擷取的內容

簡短摘要會顯示每個代理產生了多少個回應，讓你確認工作流程
確實執行了你打算評分的代理。

### 步驟 3 — 擷取最終回應

會透過專案的 OpenAI 相容 `response_id` 用戶端
擷取每個代理的最後一個 (`project_client.get_openai_client().responses.retrieve(...)`) ，讓你預覽
將要接受評判的文字。

### 步驟 4 — 建立評估

建立評估時會使用四個 **內置的 Foundry 評估器**:

| 評估器 | `evaluator_name` | 評估內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應是否有回應使用者的要求？ |
| 基礎性 | `builtin.groundedness` | 回應是否有檢索到的資料作為依據？/工具資料 (而非憑空捏造？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 是否以正確引數呼叫了正確工具？ |
| 工具輸出利用率 | `builtin.tool_output_utilization` | 代理是否確實在答案中使用了工具結果？ |

每個評估器都會以 `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **所命名的部署進行初始化。?** 為何選用這四項 <em>答案品質</em>; 兩個工具
> 評估器則會度量 <em>代理行為</em> ——這是傳統 NLP 指標完全無法涵蓋的部分。對於
> 使用工具的多代理系統，工具指標往往最容易揭示真正的退步。

### 步驟 5 — 執行評估

擷取到的回應 `response_id`會傳入 `evals.runs.create(...)` 作為資料來源。
服務會將每個已儲存的回應重新交由每個評估器評估。

### 步驟 6 — 監察並閱讀結果

完成後，範例會顯示結果數量及一個
**`report_url`** ——可直接前往 Foundry 入口網站的連結，讓你檢視各項指標的分數、
通過/及失敗次數，以及個別經評判的回應。執行失敗或遭取消時會引發錯誤。範例會在 15 分鐘後停止輪詢；這 <strong>不會</strong> 取消雲端執行。你可以使用列印出的 ID 在入口網站查看。

---

## 執行

```bash
python lesson-3-agent-evals/agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另有兩個用於學習及編碼的範例查詢
收錄在 `run_evaluation_workflow()` 中——更改 `query` 變數即可嘗試會呼叫更多代理的路由情境
，讓單次執行能測試更多代理。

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

評估會告訴你回應的 <em>品質如何</em> ；而 <strong>可觀測性</strong> 則會告訴你 <em>發生了甚麼事</em>
才產生這些回應。評估指令碼會使用已儲存的回應 ID，不會啟用追蹤，也不需要 Application Insights 資源。如要啟用，請將 Application Insights 連接至專案，在虛擬環境中安裝可選的匯出程式，並在 `create_agents`中啟用一次，就在構建 `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

之後。若要調查低分，可使用追蹤：例如，員工代理有沒有呼叫檔案搜尋？處理真實員工資料時，請勿記錄敏感內容。遙測資料的擷取與保留可能會產生費用。

---

## 從「能執行」到「表現好」：實際使用方法

- **發布前的關卡.** 在
  將新提示或模型升級前，先針對一組固定且具代表性的查詢執行評估。將分數與上一版本比較——分數下降應視為
  退步。
- **每晚品質訊號.** 安排評估，以偵測資料或相依項目
  變更所造成的偏移。
- **配合冒煙測試.** 針對已部署的端點執行 [第 4 課的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  。如要進行更深入的品質檢查，可按排程或在發布前執行評估；在本課程中，兩種即時檢查都不會在每次合併時自動執行。

---

## SDK 相容性說明

範例使用專案範圍的 OpenAI 用戶端，以及 [已儲存回應評估合約](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。跟隨本指南操作時，請保留課程中鎖定的相依項目。如工具專屬指標沒有分數，請檢查該回應是否實際包含工具呼叫或工具輸出；只有交接的回覆並非完整答案。

OpenAI 用戶端程式庫可能會就 OpenAI 的 Evals API 發出棄用警告。本範例呼叫的是 **你的 Foundry 專案端點**, ，而非 `api.openai.com`；Azure 服務合約請參閱上方的 Microsoft Foundry 指南。

---

## 下一步

評估不會在發布後停止。 [第 12 課](../lesson-12-production-monitoring/README.md) 會透過持續評估為即時流量評分， [第 9 課](../lesson-9-agent-optimizer/README.md) 會使用評估資料集自動改進代理 (預覽版)；而 [第 13 課](../lesson-13-agent-cicd/README.md) 則會將評估和冒煙測試設定為提取要求關卡。

---

## 資源

- [評估生成式 AI 模型和應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 的內置評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可觀測性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理交接協調流程](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理的韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理與自訂引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [代理追蹤概覽及成本考量](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->