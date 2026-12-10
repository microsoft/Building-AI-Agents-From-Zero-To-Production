# 課程 7：多代理程式協調與代理程式對代理程式 (A2A)

在 [課程 6](../lesson-6-toolbox/README.md) 中，你已學會建置受治理的工具與代管代理程式。
但實際系統很少只使用 <strong>一個</strong> 代理程式。隨著規模擴大，你會組合 <strong>多個</strong> 代理程式——有些由你
擁有，有些由其他團隊擁有，有些則完全在其他組織中執行。本課程將介紹
代理程式如何 <strong>協同運作</strong>.

你已在
[課程 2 的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中看過一種多代理程式設計方式： <strong>交接</strong>
模式，讓分流代理程式將工作路由給 <strong>同一個程序內的</strong>. 專家代理程式。本課程將
更進一步，介紹 **代理程式對代理程式 (A2A)**, ——這是一種開放式通訊協定，適用於以獨立
<strong>網路服務</strong> 形式執行，並跨越程序、團隊與組織界線互相呼叫的代理程式。

## 學習目標

完成本課程後，你將能夠：

- 說明 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理程式對代理程式 (A2A)** 通訊的差異，並選擇適合的方式。
- 描述 A2A 的基本組成： <strong>代理程式卡片</strong>, <strong>技能</strong>, <strong>工作</strong>, 與 <strong>探索</strong>.
- **使用 Microsoft Agent Framework 將代理程式** 公開為 A2A 服務 `A2AExecutor`.
- <strong>將遠端代理程式</strong> 作為網路上的對等端使用 `A2AAgent`.
- 將企業需求納入 A2A 考量： **安全性、身分識別、治理、可觀測性與成本**.

---

## 先備條件

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理程式開發與協調).
2. 一個 **Microsoft Foundry** 專案，且已部署目前可用的模型 (例如 `gpt-5.1`，以及
   `gpt-5-codex` 供程式碼範例使用的模型)。請避免使用已淘汰的 GPT-4o / GPT-4.1。
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已安裝課程所需的相依套件 (`pip install -r ../requirements.txt`).
   課程 7 會新增預覽版 `agent-framework-a2a`, `a2a-sdk`，以及 `uvicorn` 套件。
5. `FOUNDRY_PROJECT_ENDPOINT` 並 `FOUNDRY_MODEL` 在你的 `.env` (環境中設定（請參閱課程 README）).

---

## 1. 代理程式協同運作的兩種方式

多代理程式並沒有單一通用模式。請選擇符合你 <strong>界線</strong>:

| 模式 | 代理程式的執行位置 | 代理程式的連接方式 | 適用情境 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (課程 2) | 單一程序、單一程式碼庫 | 記憶體內的圖形 (`HandoffBuilder`, `WorkflowBuilder`) | 你擁有所有代理程式，並一併部署它們。 |
| **代理程式對代理程式 (A2A)** (本課程) | 不同服務、不同生命週期 | 開放式 **A2A 通訊協定** 透過 HTTP，並透過 <strong>代理程式卡片</strong> | 代理程式由不同團隊擁有/或組織，能獨立擴展，或使用不同的架構撰寫。 |

交接著重於 <strong>應用程式內的路由</strong>. A2A 則著重於將代理程式組合成 **彼此獨立的
服務** ——相當於代理程式領域從函式呼叫邁向微服務。

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **兩者可以組合使用.** 你使用 `HandoffBuilder` 建置的協調器可以包含 **遠端 A2A 代理程式**
> 作為參與者——從程序內路由至可在任何地方執行的服務。

---

## 2. A2A 的基本組成

A2A 是一種 <strong>開放式通訊協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都能使用 A2A 代理程式。以下四個概念很重要：

- <strong>代理程式卡片</strong> ——一份簡短的 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來公告代理程式的 **名稱、描述、URL、版本、
  技能與功能<strong>. 用戶端透過它 </strong>探索** 遠端代理程式能執行哪些工作。
- <strong>技能</strong> ——代理程式宣告可執行的工作 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (與模型) 會根據這些資訊判斷是否呼叫該代理程式。
- <strong>工作</strong> ——呼叫 A2A 代理程式會建立一個 <strong>工作</strong> ，並具有生命週期 (已提交 → 處理中 →
  已完成/已失敗)。伺服器會在 <strong>工作儲存區</strong>; 追蹤工作；也支援串流更新。
- <strong>探索</strong> ——用戶端只要取得 URL，就能擷取代理程式卡片並得知如何呼叫代理程式。

---

## 3. 將代理程式公開為 A2A 服務—— `a2a_server.py`

「 **建置/服務** 」這一端會使用 `A2AExecutor` 包裝任何 Microsoft Agent Framework 代理程式，並將其掛載
到 A2A HTTP 應用程式上。請參閱 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)。關鍵的連接方式如下：

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

請注意，代理程式程式碼 <strong>並未變更</strong> — `A2AExecutor` ；適配器會讓你現有的代理程式符合此通訊協定。
代理程式卡片讓代理程式 <strong>可供探索</strong> ，任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理程式—— `a2a_client.py`

「 <strong>使用</strong> 」這一端會連線至遠端代理程式 **（透過 URL）**, 擷取其代理程式卡片並呼叫它
，方式與呼叫本機代理程式完全相同。請參閱 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

這正是 A2A 的核心價值：對呼叫端而言，遠端代理程式的行為與其他任何
`agent_framework` 代理程式相同，因此你可以將它加入工作流程，或將工作交接給它——即使它
是在不同程序、不同機器上執行，並由不同團隊擁有。

### 從頭到尾執行

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理的回應透過 A2A 通訊協定傳回。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` ，即可查看已發布的代理程式卡片。

---

## 5. 企業需求

將代理程式轉為網路服務後，就會面臨與任何分散式系統相同的問題——
還有一些 AI 特有的問題：

- **身分識別與驗證.** 絕不可讓未經驗證的 A2A 代理程式對外公開。代理程式卡片包含
  `security` / `security_schemes`，而 `A2AAgent` 會接受 `auth_interceptor` ，讓呼叫端附上
  認證資訊 (OAuth 持有人權杖、API 金鑰)。在正式環境中使用 Entra ID / 受控識別進行
  服務對服務驗證，並將服務部署在閘道後方。
- **治理.** 將 A2A 與 [課程 6 的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理程式可以發布為 **A2A 工具** ，納入受治理的工具箱中，讓 RBAC、認證資訊注入
  與防護措施政策都能集中套用。
- **可觀測性.** 現在請求會跨越程序界線，因此要在呼叫過程中傳遞追蹤資訊。
  啟用 [Foundry 可觀測性 / OpenTelemetry](../lesson-3-agent-evals/README.md) ，涵蓋 <strong>協調器</strong> 以及
  每個遠端代理程式，才能取得一份端對端追蹤記錄。
- **版本管理.** 代理程式卡片具有 `version`。請將它視為 API：新增內容是安全的；
  若技能的合約有重大變更，就需要推出新版本，並提供一段時間讓使用者遷移。
- **可靠性.** 遠端代理程式可能各自獨立失敗。請設定逾時 (`A2AAgent(timeout=...)`)、處理
  部分故障，也別讓某個速度緩慢的對等端阻塞整個協調流程。
- **成本.** 每次呼叫遠端代理程式都會各自執行一次模型。扇出會增加權杖用量——
  請預留相關預算，並優先路由至 <strong>最</strong> 適合的代理程式，而不是廣播給許多代理程式。

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以便公開 **employee-search** 代理程式，並在連接埠
   9001 上執行，為它建立專屬的代理程式卡片與技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等端.** 建立一個小型的 `HandoffBuilder` (或純路由器) ，其參與者
   包含兩個 `A2AAgent`，分別指向你的兩個服務。將查詢路由至正確的服務。
3. **加入安全性.** 為用戶端加入 `auth_interceptor` ，並要求伺服器提供持有人權杖。
   如果缺少權杖，哪些部分會出問題？正式環境中應將權杖存放在哪裡？
4. **交接與 A2A.** 寫兩段簡短文字：何時應保留課程 2 中的程序內
   交接模式？何時值得承擔 A2A 帶來的額外複雜度？請各舉一個具體例子。

---

## 資源

- [代理程式對代理程式 (A2A) ——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [多代理程式協調——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A 通訊協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service——多代理程式模式](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**上一課:** [課程 6——Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->