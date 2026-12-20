# 課程 3：使用 Microsoft Foundry 進行代理程式評估

歡迎來到 **"從零到正式環境打造 AI 代理程式"** 課程的第三課!

在 [第 2 課](../lesson-2-agent-development/README.md) 你建立了代理程式。在本課中，你
將學習如何回答一個難得多的問題： **它們表現好嗎?** 部署一個能
執行的代理程式很容易；但要知道它是否正確路由、以你的資料為依據，以及是否妥善使用其
工具，才是示範與正式環境系統的分野。

本課將涵蓋：

- 為何代理程式評估很重要，以及它與傳統測試有何不同
- 以下各項的分別： <strong>可觀察性</strong>, <strong>冒煙測試</strong>, 以及 <strong>評估</strong>
- 我們將要衡量的多代理程式工作流程
- 內置的 **Microsoft Foundry 評估器** (相關性、基礎性、工具呼叫準確度、工具輸出運用率)
- 評估流程的逐步操作指南，內容涵蓋 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何執行及閱讀結果

---

## 為何要評估代理程式？

傳統的單元測試會斷言 `add(2, 2) == 4`。代理程式並非如此運作——每次執行時，相同的
提示可能會產生不同措辭，工具的呼叫次序亦可能不同，而且
「正確」往往是程度問題，而非布林值。你無法對完全相同的字串作出斷言。

相反，你會從多個 <strong>質素維度</strong> 使用以模型為本的 <em>評估器</em> (（亦
稱為「LLM 作評審」）) 評估代理程式，並對工具使用情況作出確定性檢查。這樣便能得知：

- 答案有否真正回應問題？ (<strong>相關性</strong>)
- 答案有檢索到的資料支持，還是代理程式產生了幻覺？ (<strong>基礎性</strong>)
- 代理程式有否使用正確的引數呼叫正確的工具？ (<strong>工具呼叫準確度</strong>)
- 代理程式有否真正使用工具傳回的內容？ (<strong>工具輸出運用率</strong>)

### 三個互補的質素層面

這些並非互相競爭的技術——正式環境中的代理程式會三者兼用：

| 層面 | 所回答的問題 | 成本 | 執行時機 | 涵蓋課程 |
|-------|--------------------|------|--------------|------------|
| **可觀察性 / 追蹤** | *代理程式逐步做了甚麼?* | 遙測資料的擷取和保留可能會產生費用 | 設定完成後，在正式環境中持續執行 | 本課 |
| <strong>冒煙測試</strong> | *代理程式能否連線，並遵循基本提示?* | 一次或多次即時模型呼叫 | 本課程中部署後手動執行 | [第 4 課](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>評估</strong> | *回應 <strong>有多</strong> 好?* | 速度較慢，按模型用量計費 | 按需 / 每晚 / 發佈前 | 本課 |

冒煙測試會回答「有否出錯？」；評估則會回答「表現好嗎？」兩者都需要。

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理程式 + 向量儲存庫).
2. 一個 **Microsoft Foundry** 專案，並具備 **Foundry 使用者** 角色，以及供評審使用的聊天部署。請查看 [雲端評估先決條件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已啟用第 2 課的虛擬環境。在存放庫根目錄執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 重用存放庫根目錄中的 `.env`:

   | 變數 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 專案端點 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。代理程式會讀取此值，以供 `FoundryChatClient` <strong>和</strong> 評估輔助程式使用。 |
   | `FOUNDRY_MODEL` | 代理程式所用的 <strong>模型部署</strong> 範例 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用於編碼請求的部署 (預設為 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 在第 2 課建立的員工名錄向量儲存庫 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 評估器所用的模型部署 <strong>供評估器</strong> (使用，預設為 `FOUNDRY_MODEL`，然後 `gpt-5.1`) |

> 評估器本身亦由模型驅動，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 會控制使用哪個部署進行評審——不一定要與你的
> 代理程式所用的模型相同。

---

## 我們要評估的工作流程

要評估某個項目，首先必須執行它。本課會重用 <strong>開發人員入職</strong>
多代理程式工作流程：由一個 <strong>分類</strong> 協調器交接工作予三個專家代理程式。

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

此工作流程是使用 Microsoft Agent Framework 的 <strong>交接</strong> 協調流程建構。評估的關鍵
概念是 <strong>每個代理程式回合都會在伺服器端持續保存</strong> 並以一個
`response_id`作識別。這些 ID 是我們交給評估服務的資料。

---

## 逐步了解評估流程

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 會實作六個步驟的流程。以下說明各步驟的作用
以及原因。

### 步驟 1 — 執行工作流程並追蹤回應 ID

範例會在每個代理程式的預設選項中傳入 `store=True` ，然後執行 `workflow.run(query, stream=True)`。對每個代理程式，它會記錄每個不同的 `AgentResponseUpdate.response_id`。回應 ID 識別一個已儲存的模型回應，而非整段對話。已保存的回應是評估的原始
素材——你評分的是 <em>真實</em> 、符合正式環境情境的回應，而非重新生成的
回應。

### 步驟 2 — 摘要已擷取的內容

快速摘要會列印每個代理程式產生的回應數量，讓你確認工作流程
確實執行了你打算評分的代理程式。

### 步驟 3 — 擷取最終回應

對每個代理程式，系統會透過專案的 OpenAI 相容 `response_id` 用戶端
擷取最後一個 (`project_client.get_openai_client().responses.retrieve(...)`) ，讓你預覽
將會接受評審的文字。

### 步驟 4 — 建立評估

評估會使用四個 **Foundry 內置評估器**:

| 評估器 | `evaluator_name` | 評估內容 |
|-----------|------------------|------------------|
| 相關性 | `builtin.relevance` | 回應有否回應使用者的要求？ |
| 基礎性 | `builtin.groundedness` | 回應有否獲檢索到的/工具資料 (支持，而非幻覺？)? |
| 工具呼叫準確度 | `builtin.tool_call_accuracy` | 是否使用正確的引數呼叫了正確的工具？ |
| 工具輸出運用率 | `builtin.tool_output_utilization` | 代理程式有否在答案中真正使用工具結果？ |

每個評估器均會以 `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **所指定的部署初始化。?** 為何選擇這四項 <em>答案質素</em>; 兩個工具
> 評估器衡量 <em>代理程式行為</em> ——這是傳統 NLP 指標完全忽略的一環。對於
> 使用工具的多代理程式系統，工具指標往往最能揭示真正的退步。

### 步驟 5 — 執行評估

擷取的回應 `response_id`會作為資料來源傳入 `evals.runs.create(...)` 。該
服務會透過每個評估器重新評估每個已儲存的回應。

### 步驟 6 — 監察並閱讀結果

完成後，範例會列印結果數量及一個
**`report_url`** ——可直接連結至 Foundry 入口網站，讓你檢查各項指標分數、
通過/和失敗數量，以及個別經評審的回應。若執行失敗或遭取消，便會引發錯誤。範例會在 15 分鐘後停止輪詢；這並 <strong>不會</strong> 取消雲端執行。請使用列印出的 ID 前往入口網站查閱。

---

## 執行

```bash
python lesson-3-agent-evals/agent-evals.py
```

預設會評估第一個範例查詢
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另有兩個用於學習和編碼的範例查詢
已收錄在 `run_evaluation_workflow()` 中——替換 `query` 變數即可嘗試不同的路由情境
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

## 可觀察性與追蹤

評估會告訴你回應 <em>有多好</em> ； <strong>可觀察性</strong> 則會告訴你 <em>發生了甚麼</em>
才產生這些回應。評估指令碼會使用已儲存的回應 ID，不會啟用追蹤，也不需要 Application Insights 資源。如要選擇啟用，請將 Application Insights 連線至專案，在虛擬環境中安裝選用的匯出工具，並在建構 `create_agents`後立即啟用一次， `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

即可利用追蹤調查低分原因：例如，員工代理程式有否呼叫檔案搜尋？處理真實員工資料時，請勿啟用敏感內容記錄。遙測資料的擷取和保留可能會產生費用。

---

## 從「能執行」到「表現好」：實際應用方法

- **發佈前關卡.** 在
  提升新提示或模型的版本前，先使用一組具代表性的固定查詢執行評估。將分數與上一版本比較——把分數下降視為
  退步。
- **每晚質素訊號.** 安排評估，找出資料或相依項目
  變更所造成的偏移。
- **配合冒煙測試.** 使用 [第 4 課的冒煙測試](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  檢查已部署的端點。可按排程或發佈前執行評估，作更深入的質素檢查；本課程不會在每次合併時自動執行這兩種即時檢查。

---

## SDK 相容性注意事項

範例使用專案範圍的 OpenAI 用戶端及 [已儲存回應評估合約](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。按照操作指南進行時，請保留課程指定的相依項目版本。如果工具專屬指標沒有分數，請檢查該回應是否真的包含工具呼叫或其輸出；只有交接的回覆並非完整答案。

OpenAI 用戶端程式庫可能會就 OpenAI 的 Evals API 發出棄用警告。此範例呼叫的是 **你的 Foundry 專案端點**, ，而非 `api.openai.com`；Azure 服務合約請參閱上方的 Microsoft Foundry 指南。

---

## 下一步

評估不會在推出後停止。 [第 12 課](../lesson-12-production-monitoring/README.md) 會透過持續評估為即時流量評分， [第 9 課](../lesson-9-agent-optimizer/README.md) 會使用評估資料集自動改進代理程式 (預覽版)，而 [第 13 課](../lesson-13-agent-cicd/README.md) 則會將評估和冒煙測試設為提取要求關卡。

---

## 資源

- [評估生成式 AI 模型和應用程式 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 的內置評估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可觀察性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [代理程式交接協調流程](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式的復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [代理程式追蹤概覽及成本考量](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->