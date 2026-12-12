# 第 7 課：多代理協調與代理對代理 (A2A)

由 [第 6 課](../lesson-6-toolbox/README.md) 你可以建立受管控的工具和代管代理。
但真實系統很少只使用 <strong>一個</strong> 代理。隨着規模擴大，你會組合 <strong>多個</strong> 代理——有些由你
擁有，有些由其他團隊擁有，有些則完全在其他機構運行。本課將探討
代理如何 <strong>協作</strong>.

你已在
[第 2 課的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理設計： <strong>交接</strong>
模式，即分流代理會將工作路由至 <strong>同一個程序內的專家代理</strong>. 本課會再進一步
提升一個層次——探討 **代理對代理 (A2A)**, 這個供獨立運行的代理使用的開放協定，讓它們以
<strong>網絡服務</strong> 形式跨越程序、團隊和機構界線互相呼叫。

## 學習目標

完成本課後，你將能夠：

- 解釋 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理對代理 (A2A)** 通訊之間的分別，並選擇合適的方式。
- 描述 A2A 的組成部分： **Agent Card**, <strong>技能</strong>, <strong>任務</strong>, 和 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理公開為 A2A 服務，並使用 `A2AExecutor`.
- <strong>將</strong> 遠端代理作為網絡對等端使用，並採用 `A2AAgent`.
- 將企業級考量應用於 A2A： **安全性、身分識別、管治、可觀測性和成本**.

---

## 先決條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理開發與協調).
2. 伺服器端需要 <strong>伺服器</strong>, 一個 **Microsoft Foundry** 專案，以及一個 `gpt-5-codex` 部署；並且
   **Azure CLI** 已完成驗證 `az login`。本機用戶端不需要 Azure 認證。
3. **Python 3.12+** 並已安裝課程依賴項 (`python -m pip install -r requirements.txt`
   （在儲存庫根目錄執行）)。此 `agent-framework-a2a` <strong>介接器</strong> 仍屬預覽版；範例使用
   1.x A2A Python SDK 及其 `http-server` 額外套件，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄設定 `FOUNDRY_PROJECT_ENDPOINT` 。如果你的程式碼部署使用自訂 `.env`名稱，請將
   設定為該名稱；預設值為 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 代理協作的兩種方式

多代理並沒有單一的模式。請按你的 <strong>界線</strong>:

| 模式 | 代理的運行位置 | 代理的連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (第 2 課) | 單一程序、單一程式碼庫 | 記憶體內圖表 (`HandoffBuilder`, `WorkflowBuilder`) | 所有代理均由你擁有並一併部署。 |
| **代理對代理 (A2A)** (本課) | 個別服務、個別生命週期 | 開放式 **A2A 協定** 透過 HTTP，並透過 **Agent Card** | 代理由不同團隊擁有/或機構，能獨立擴展，或使用不同的框架編寫。 |

交接著重於 <strong>應用程式內部的路由</strong>. A2A 則著重於 **將代理組合成
獨立服務** ——相當於代理版本的由函式呼叫轉向微服務。

你在此建立的自訂多代理協調和網絡 A2A 對等端，屬於 Foundry 的
<strong>代管代理</strong> 路徑；Microsoft 365 Copilot <strong>自訂引擎代理</strong> 亦支援
代理對代理情境。
Microsoft Copilot harness **(預覽版)** 可在 Foundry 中委派工作給內置子代理，但
這與獨立部署、以網絡連接的 A2A 對等端並非同一種界線。
Foundry 的 [受管 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是另一種 <strong>呼叫</strong> 遠端代理的方式： `a2a` 協定 1.0 已正式推出；
`a2a_preview` 協定 0.3 仍屬預覽版。在此，你會自行執行 <strong>伺服器和用戶端</strong>;
範例不會部署兩者。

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

> **兩者可以組合使用.** 你使用 `HandoffBuilder` 建構的協調器，可以將 **遠端 A2A 代理**
> 作為參與者——在程序內進行路由，連接到可在任何地方運行的服務。

---

## 2. A2A 的組成部分

A2A 是一個 <strong>開放協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都可以使用 A2A 代理。以下四個概念十分重要：

- **Agent Card** ——一份小型 JSON 文件，發佈於
  `/.well-known/agent-card.json`，用來公布代理的 **名稱、描述、URL、版本、
  技能和功能<strong>. 用戶端透過它 </strong>探索** 遠端代理可執行的操作。
- <strong>技能</strong> ——代理可執行操作的宣告 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會利用這些資訊，判斷是否要呼叫代理。
- <strong>任務</strong> ——服務可以直接傳回訊息，也可以將請求記錄為一項 <strong>任務</strong> (已提交 →
  處理中 → 已完成/失敗)。此伺服器會在記憶體中追蹤任務，並將代理的
  串流文字發佈為一項 <strong>成品</strong>: 用戶端會從已完成的任務中讀取輸出。
- <strong>探索</strong> ——用戶端只要取得 URL，就可以擷取 Agent Card，並得知如何呼叫代理。

---

## 3. 將代理公開為 A2A 服務 — `a2a_server.py`

建置及 **提供服務/的** 部分會使用 `A2AExecutor`包裝程式碼助理。在
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中會執行兩項工作。首先，其 Agent Card
會宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：用戶端
會同時得知要將訊息傳送至何處，以及如何編碼訊息。其次，伺服器會掛載兩個路由：

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

請注意，代理程式碼 <strong>保持不變</strong> — `A2AExecutor` 只會將你現有的代理轉換為符合協定的形式。
範例中的 `FoundryTextExecutor` 會保留 Responses 串流的一個細節：最終的
文字快照 <strong>會取代</strong> 串流片段，而不是將答案再附加一次。
Agent Card 讓代理 <strong>可供探索</strong> ，任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理 — `a2a_client.py`

使用 <strong>遠端代理</strong> 的一方會透過 URL 連接至遠端代理， **以 URL 為依據**, 擷取其 Agent Card，並像呼叫本機代理一樣呼叫它。請參閱
。 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

這裏 `url` 是受信任伺服器的基礎 URL。只傳入 `url` 給 `A2AAgent` 會建立
最基本的卡片，而不會擷取已發佈的卡片。

這正是 A2A 的核心：對呼叫端而言，遠端代理的行為與任何其他
`agent_framework` 代理無異，因此你可以將它加入工作流程或將工作交給它——即使它運行
於不同程序、不同機器，並由不同團隊擁有。

### 端對端執行

在 <strong>儲存庫根目錄</strong>, 使用兩個終端機中的課程環境，執行以下指令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理透過 A2A 協定傳回回應。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發佈的 Agent Card。
如果連接埠 9000 正在使用，請同時更改 `A2A_PORT` 和 `A2A_SERVER_URL` 中的設定 `.env`。請將 `A2A_HOST`
保留在 loopback 介面上：此示範 <strong>沒有驗證</strong>. 按 Ctrl+C 停止伺服器。

**無需 Azure:** 執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的 loopback 連接埠上啟動伺服器、探索 Agent Card，並透過
傳送實際的 JSON-RPC 請求 `A2AAgent`。只有由模型驅動的代理會被確定性代理取代。

---

## 5. 企業級考量

將代理轉變為網絡服務，會帶來與任何分散式系統相同的考量——
以及一些 AI 專屬的考量：

- **身分識別及驗證.** Agent Card 中的 `security_schemes` 和 `security_requirements`
  <strong>會描述</strong>, 但不會強制執行驗證。部署前，請強制執行驗證，並
  按每個呼叫端的任務和情境 ID 授權。用戶端可以透過
  `auth_interceptor`附加認證；網絡對等端應使用 HTTPS 和受信任的代理 URL。
- **管治.** 將 A2A 與 [第 6 課的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理可以發佈為 **A2A 工具** ，並置於受管控的工具箱內，讓 RBAC、認證注入
  和護欄政策都能集中套用。
- **可觀測性.** 請求現在會跨越程序界線，因此應在整個呼叫過程中傳遞追蹤資料。
  啟用 [Foundry 可觀測性 / OpenTelemetry](../lesson-3-agent-evals/README.md) ，並套用於 <strong>兩者</strong> ——
  協調器和每個遠端代理——以便取得完整的端對端追蹤。
- **版本管理.** Agent Card 包含 `version`。應將它視為 API：新增內容一般安全；
  若技能合約有破壞性變更，則需要新版本，並為使用者安排遷移期。
- **可靠性.** 遠端代理會各自獨立失效。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分失效。 `InMemoryTaskStore` 重啟時會遺失任務；生產環境的複本需要使用
  具備擁有權檢查的共用持久性儲存區。
- **成本.** 遠端代理可能會呼叫模型零次、一次或多次。扇出呼叫可能令 token
  開支倍增；應優先路由至 <strong>一個</strong> 合適的代理，而非向多個代理廣播。

如果代理應在稍後按排程或事件運行，而非立即呼叫對等端，請參閱
[第 10 課：例行程序](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以公開 **employee-search** 代理，並在連接埠
   9001 上使用自己的 Agent Card 和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等端.** 建構一個小型 `HandoffBuilder` (或純路由器) ，其參與者
   包括兩個 `A2AAgent`指向你兩個服務的代理。將查詢路由至合適的代理。
3. **保護服務.** 在用戶端加入 `auth_interceptor` ，並要求伺服器提供 bearer token。
   如果缺少 token，會出現甚麼問題？在生產環境中，你會把 token 儲存在哪裏？
4. **交接與 A2A.** 寫兩段短文：甚麼情況下會保留第 2 課的程序內
   交接方式？甚麼情況下 A2A 帶來的額外複雜性才值得？請各舉一個具體例子。

---

## 資源

- [自行代管 A2A 代理 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能及多代理協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連接至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及代管代理韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的代理（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理與自訂引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連接至遠端 A2A 代理](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一頁:** [第 6 課 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->