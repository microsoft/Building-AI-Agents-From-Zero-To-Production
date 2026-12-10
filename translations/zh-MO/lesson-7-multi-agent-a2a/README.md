# 第 7 課：多代理協調與代理對代理 (A2A)

透過 [第 6 課](../lesson-6-toolbox/README.md) 你可以建立受管治的工具和託管代理。
但實際系統很少只使用 <strong>一個</strong> 代理。隨着規模擴大，你會組合 <strong>多個</strong> 代理——其中一些由你
擁有，一些由其他團隊擁有，另一些則完全在其他機構中運行。本課將介紹
代理如何 <strong>協同工作</strong>.

你已在
[第 2 課的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理設計方式： <strong>交接</strong>
模式，由分流代理將工作交給專家代理處理 <strong>同一個程序內</strong>. 本課將更進一步，探討
高一個層次的 **代理對代理 (A2A)**, ——讓獨立運行的代理使用的開放協定
<strong>網絡化服務</strong> 並跨越程序、團隊和機構界限互相呼叫。

## 學習目標

完成本課後，你將能夠：

- 說明 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理對代理 (A2A)** 通訊之間的差異，並選擇合適的方式。
- 說明 A2A 的構成要素： <strong>代理卡</strong>, <strong>技能</strong>, <strong>任務</strong>, 及 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理公開為 A2A 服務 `A2AExecutor`.
- <strong>將</strong> 遠端代理作為網絡化對等代理使用 `A2AAgent`.
- 將企業方面的考量應用於 A2A： **安全性、身分識別、管治、可觀測性及成本**.

---

## 先備條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理開發與協調).
2. 一個 **Microsoft Foundry** 專案，並有目前可用的模型部署 (例如 `gpt-5.1`，以及
   `gpt-5-codex` 用於程式碼範例)。請避免使用已退役的 GPT-4o / GPT-4.1。
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已安裝本課程所需的相依套件 (`pip install -r ../requirements.txt`).
   第 7 課會加入預覽版 `agent-framework-a2a`, `a2a-sdk`，以及 `uvicorn` 套件。
5. `FOUNDRY_PROJECT_ENDPOINT` 並 `FOUNDRY_MODEL` 在你的環境中設定 `.env` (請參閱課程 README).

---

## 1. 代理協同工作的兩種方式

多代理模式並非只有一種。請選擇符合你所需 <strong>界限</strong>:

| 模式 | 代理的運行位置 | 代理的連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (第 2 課) | 一個程序、一個程式碼庫 | 記憶體內圖表 (`HandoffBuilder`, `WorkflowBuilder`) | 你擁有所有代理，並將它們一併部署。 |
| **代理對代理 (A2A)** (本課) | 獨立服務，各自有不同的生命週期 | 開放的 **A2A 協定** 透過 HTTP，並透過 <strong>代理卡</strong> | 代理由不同團隊擁有/不同機構、獨立擴展，或使用不同的框架編寫。 |

交接著重於 <strong>應用程式內的路由</strong>. A2A 則著重於將代理 **組合成
獨立服務** ——相當於從函式呼叫轉向微服務的代理版本。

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

> **它們可以組合使用.** 你使用 `HandoffBuilder` 建構的協調器可以讓 **遠端 A2A 代理**
> 參與其中——由程序內路由轉為連接可在任何地方運行的服務。

---

## 2. A2A 的構成要素

A2A 是一種 <strong>開放協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都可以使用 A2A 代理。以下四個概念很重要：

- <strong>代理卡</strong> ——一份小型 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來公布代理的 **名稱、描述、URL、版本、
  技能及功能<strong>. 用戶端透過它 </strong>探索** 遠端代理能做甚麼。
- <strong>技能</strong> ——代理宣告自己能做的事情 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會利用這些資訊判斷是否呼叫該代理。
- <strong>任務</strong> ——呼叫 A2A 代理會建立一項 <strong>任務</strong> ，並具有一個生命週期 (已提交 → 處理中 →
  已完成/失敗)。伺服器會在 <strong>任務儲存區</strong>; 中追蹤任務，並支援串流更新。
- <strong>探索</strong> ——用戶端只需取得 URL，即可擷取代理卡並了解如何呼叫該代理。

---

## 3. 將代理公開為 A2A 服務—— `a2a_server.py`

「 **建置/服務** 」端會使用 `A2AExecutor` 包裝任何 Microsoft Agent Framework 代理，並將其掛載
至 A2A HTTP 應用程式。請參閱 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)。關鍵的連接方式如下：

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

請注意，代理程式碼 <strong>保持不變</strong> — `A2AExecutor` ；適配器會將你現有的代理轉換為符合該協定的形式。
代理卡讓代理 <strong>可供探索</strong> ，任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理—— `a2a_client.py`

「 <strong>使用</strong> 」端會透過 URL 連接至遠端代理 **，**, 擷取其代理卡並呼叫該代理
，方式與呼叫本機代理完全相同。請參閱 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

這正是 A2A 的核心：從呼叫端來看，遠端代理的行為與任何其他
`agent_framework` 代理一樣，因此你可以將它加入工作流程，或將工作交給它——即使它是在
不同的程序、不同的電腦上運行，並由不同的團隊擁有。

### 由頭到尾執行

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理的回應透過 A2A 協定傳回。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` ，即可查看已發布的代理卡。

---

## 5. 企業方面的考量

將代理轉變為網絡化服務，會帶來與任何分散式系統相同的考量——
此外還有一些 AI 特有的考量：

- **身分識別與驗證.** 切勿讓未經驗證的 A2A 代理對外提供服務。代理卡會附帶
  `security` / `security_schemes`，而 `A2AAgent` 會接受 `auth_interceptor` ，讓呼叫端附上
  憑證 (OAuth Bearer 權杖、API 金鑰)。在正式環境中使用 Entra ID / 受控識別
  進行服務對服務驗證；並將服務置於閘道之後。
- **管治.** 將 A2A 與 [第 6 課的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理可以發布為 **A2A 工具** 並放在受管治的工具箱內，以便集中套用 RBAC、憑證注入
  及防護政策。
- **可觀測性.** 現在請求會跨越程序界限，因此要在整個呼叫過程中傳遞追蹤資訊。
  在 [Foundry 可觀測性 / OpenTelemetry](../lesson-3-agent-evals/README.md) 上啟用 <strong>兩者的</strong> 追蹤：
  協調器和每個遠端代理，從而取得一條端到端追蹤記錄。
- **版本管理.** 代理卡包含 `version`。請將它視為 API：新增內容通常安全；
  若技能的合約有破壞性變更，則需要新版本，並為使用者安排遷移期限。
- **可靠性.** 遠端代理可能各自獨立故障。請設定逾時 (`A2AAgent(timeout=...)`)，並處理
  部分故障，避免某個回應緩慢的對等代理阻塞整個協調流程。
- **成本.** 每次呼叫遠端代理都會單獨觸發一次模型呼叫。扇出會增加 Token 開支——
  請為此編列預算，並優先路由至 <strong>最合適的</strong> 代理，而非將請求廣播給多個代理。

---

## 實作練習

1. **新增第二項服務.** 複製 `a2a_server.py` 以便在連接埠 **employee-search** 上公開代理，並為它設定自己的代理卡和技能。執行兩項服務，並讓用戶端分別呼叫它們。
   9001，並為它設定自己的代理卡和技能。執行兩項服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等代理.** 建置一個小型 `HandoffBuilder` (或一般路由器) ，其參與者
   包括兩個 `A2AAgent`，分別指向你的兩項服務。將查詢路由至合適的服務。
3. **加入安全保護.** 在用戶端加入 `auth_interceptor` ，並要求伺服器提供 Bearer 權杖。
   如果缺少權杖，會有甚麼問題？在正式環境中應將權杖存放在哪裏？
4. **交接與 A2A.** 撰寫兩段短文：甚麼情況下應保留第 2 課的程序內
   交接方式？甚麼情況下 A2A 帶來的額外複雜性才值得？請各舉一個具體例子。

---

## 資源

- [代理對代理 (A2A) ——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [多代理協調——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service——多代理模式](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**上一課:** [第 6 課——Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->