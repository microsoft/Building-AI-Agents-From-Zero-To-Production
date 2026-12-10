# 第 7 課：多代理程式協調與代理程式對代理程式 (A2A)

承接 [第 6 課](../lesson-6-toolbox/README.md) 你可以建立受管治的工具和託管代理程式。
但現實中的系統很少只用 <strong>一個</strong> 代理程式。隨着規模擴大，你會組合 <strong>多個</strong> 代理程式——有些由你
擁有，有些由其他團隊擁有，還有些完全在其他機構中執行。本課會講解代理程式如何
協同 <strong>合作</strong>.

你已在
[第 2 課的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理程式設計形式： <strong>交接</strong>
模式，當中分流代理程式會將工作轉交專家代理程式 <strong>在單一程序內</strong>. 本課會再
提升一個層次，探討 **代理程式對代理程式 (A2A)**, ——讓代理程式以獨立
<strong>網絡服務</strong> 形式執行，並跨越程序、團隊和機構界限互相呼叫的開放協定。

## 學習目標

完成本課後，你將能夠：

- 解釋 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理程式對代理程式 (A2A)** 通訊之間的分別，並選擇合適的方式。
- 描述 A2A 的基本組成部分： <strong>代理程式卡片</strong>, <strong>技能</strong>, <strong>工作</strong>, 和 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理程式公開為 A2A 服務，並使用 `A2AExecutor`.
- <strong>將</strong> 遠端代理程式作為網絡對等端使用，並使用 `A2AAgent`.
- 將企業考量套用至 A2A： **安全性、身分識別、管治、可觀測性和成本**.

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理程式開發與協調).
2. 一個 **Microsoft Foundry** 專案，並部署了目前的模型 (例如 `gpt-5.1`，以及
   `gpt-5-codex` 供程式碼範例使用)。請避免使用已淘汰的 GPT-4o / GPT-4.1。
3. **Azure CLI** 已完成驗證： `az login`.
4. **Python 3.12+** 並已安裝課程所需的依賴項 (`pip install -r ../requirements.txt`).
   第 7 課會加入預覽版 `agent-framework-a2a`, `a2a-sdk`，以及 `uvicorn` 套件。
5. `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 並在你的 `.env` (參閱課程 README).

---

## 1. 代理程式協同合作的兩種方式

多代理程式模式並非只有一種。請按你的 <strong>界限</strong>:

| 模式 | 代理程式的執行位置 | 代理程式的連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (第 2 課) | 同一程序、同一程式碼庫 | 記憶體內圖形 (`HandoffBuilder`, `WorkflowBuilder`) | 你擁有所有代理程式，並將它們一併部署。 |
| **代理程式對代理程式 (A2A)** (本課) | 獨立服務，生命週期各自獨立 | 開放的 **A2A 協定** 透過 HTTP，並透過 <strong>代理程式卡片</strong> | 代理程式由不同團隊擁有/不同機構，能獨立擴展，或以不同框架編寫。 |

交接講求 <strong>在應用程式內進行路由</strong>. A2A 則講求 **將代理程式組合成
獨立服務** ——相當於代理程式從函式呼叫邁向微服務。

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

> **它們可以組合運作.** 你使用 `HandoffBuilder` 建立的協調器，可以讓 **遠端 A2A 代理程式**
> 參與其中——在程序內路由至可於任何地方執行的服務。

---

## 2. A2A 的基本組成部分

A2A 是一種 <strong>開放協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都可以使用 A2A 代理程式。以下四個概念最重要：

- <strong>代理程式卡片</strong> ——一份小型 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來公布代理程式的 **名稱、描述、URL、版本、
  技能和功能<strong>. 這是用戶端 </strong>探索** 遠端代理程式能做甚麼的方式。
- <strong>技能</strong> ——代理程式聲明自己能做的事情 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會據此判斷是否呼叫該代理程式。
- <strong>工作</strong> ——呼叫 A2A 代理程式會建立一個 <strong>工作</strong> ，並具有其生命週期 (已提交 → 處理中 →
  已完成/失敗)。伺服器會在 <strong>工作儲存區</strong>; 中追蹤工作，並支援串流更新。
- <strong>探索</strong> ——用戶端只需取得 URL，便可擷取代理程式卡片，並得知如何呼叫該代理程式。

---

## 3. 將代理程式公開為 A2A 服務—— `a2a_server.py`

「 **建置/服務** 」端會使用 `A2AExecutor` 包裝任何 Microsoft Agent Framework 代理程式，並掛載至
A2A HTTP 應用程式。請參閱 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)。關鍵連接方式如下：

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

請注意，代理程式程式碼 <strong>無需更改</strong> — `A2AExecutor` ，它會將你現有的代理程式轉換成符合該協定的形式。
代理程式卡片讓它 <strong>可供探索</strong> ，任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理程式—— `a2a_client.py`

「 <strong>使用</strong> 」端會連接至遠端代理程式， **方式是透過 URL**, 擷取其代理程式卡片，並呼叫該代理程式
，就像呼叫本機代理程式一樣。請參閱 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

這正是 A2A 的核心：從呼叫端的角度看，遠端代理程式與其他任何
`agent_framework` 代理程式無異，因此你可以將它加入工作流程，或將工作交接給它——儘管它實際上在
不同的程序和機器上執行，並由不同團隊擁有。

### 端對端執行

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理透過 A2A 協定傳回回應。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發布的代理程式卡片。

---

## 5. 企業考量

將代理程式轉變為網絡服務，會帶來與任何分散式系統相同的考量——
另外還有一些 AI 特有的考量：

- **身分識別與驗證.** 切勿讓 A2A 代理程式在未經驗證的情況下公開。代理程式卡片會包含
  `security` / `security_schemes`，而 `A2AAgent` 會接受 `auth_interceptor` ，讓呼叫端附上
  認證資料 (OAuth Bearer 權杖、API 金鑰)。請在正式環境中使用 Entra ID / 受控身分識別，以進行
  服務對服務驗證；並將服務置於閘道後方。
- **管治.** 將 A2A 與 [第 6 課的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理程式可以發布為 **A2A 工具** ，並放入受管治的工具箱內，讓 RBAC、認證資料注入
  和防護措施政策得以集中套用。
- **可觀測性.** 現在請求會跨越程序界限，因此要在呼叫過程中傳遞追蹤資料。
  啟用 [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) ，以涵蓋 <strong>兩者</strong> ：
  協調器和每個遠端代理程式，從而取得一份端對端追蹤記錄。
- **版本管理.** 代理程式卡片包含一個 `version`。請將它視為 API：新增內容是安全的；
  若要更改技能的合約，則需要推出新版本，並為用戶端安排遷移期。
- **可靠性.** 遠端代理程式可能各自獨立失效。請設定逾時 (`A2AAgent(timeout=...)`)，並處理
  部分失效的情況，避免某個回應緩慢的對等端拖慢整個協調流程。
- **成本.** 每次遠端代理程式呼叫都是一次獨立的模型呼叫。扇出會令權杖支出倍增——
  請做好預算，並優先路由至 <strong>一個</strong> 最合適的代理程式，而非向多個代理程式廣播。

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以便在連接埠 **employee-search** 上公開代理程式，
   並為它建立專屬的代理程式卡片和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等端.** 建立一個小型 `HandoffBuilder` (或純路由器) ，其參與者
   包括兩個 `A2AAgent`，分別指向你的兩個服務。將查詢路由至合適的服務。
3. **確保安全.** 在用戶端加入 `auth_interceptor` ，並要求伺服器提供 Bearer 權杖。
   缺少權杖會有甚麼問題？在正式環境中，你會在哪裏儲存權杖？
4. **交接與 A2A.** 寫兩段短文：甚麼情況下你會保留第 2 課的程序內
   交接方式？甚麼情況下 A2A 帶來的額外複雜性才值得？請各舉一個具體例子。

---

## 資源

- [代理程式對代理程式 (A2A) ——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [多代理程式協調——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service——多代理程式模式](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**上一頁:** [第 6 課——Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->