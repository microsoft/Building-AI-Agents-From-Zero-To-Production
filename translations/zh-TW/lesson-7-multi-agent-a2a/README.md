# 第 7 課：多代理程式協調與代理程式對代理程式 (A2A)

作者： [第 6 課](../lesson-6-toolbox/README.md) 您可以建立受治理的工具和代管代理程式。
但實際系統很少只使用 <strong>一個</strong> 代理程式。隨著規模擴大，您會組合 <strong>多個</strong> 代理程式——有些由您
擁有，有些由其他團隊擁有，還有一些完全在其他組織中執行。本課將探討
代理程式如何 <strong>協同運作</strong>.

您已在
[第 2 課 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理程式設計： <strong>交接</strong>
模式，其中分流代理程式會將工作轉交給 <strong>單一程序內的</strong>. 本課將進一步探討
更高一層——也就是 **代理程式對代理程式 (A2A)**, 這是一種開放式通訊協定，適用於以獨立
<strong>網路服務</strong> 形式執行，並跨越程序、團隊和組織界線彼此呼叫的代理程式。

## 學習目標

完成本課後，您將能夠：

- 說明以下兩者的差異： <strong>程序內協調</strong> (交接/工作流程) 以及
  **代理程式對代理程式 (A2A)** 通訊，並選擇合適的方式。
- 說明 A2A 的構成要素： <strong>代理程式卡片</strong>, <strong>技能</strong>, <strong>工作</strong>, 以及 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理程式公開為 A2A 服務，並使用 `A2AExecutor`.
- <strong>使用</strong> 遠端代理程式作為網路對等端，並使用 `A2AAgent`.
- 將企業考量納入 A2A： **安全性、身分識別、治理、可觀測性和成本**.

---

## 先備條件

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (代理程式開發與協調).
2. 伺服器端需要 <strong>伺服器</strong>, 一個 **Microsoft Foundry** 專案，並具有 `gpt-5-codex` 部署；此外
   **Azure CLI** 必須已完成驗證 `az login`。本機用戶端不需要 Azure 認證。
3. **Python 3.12+** 並已安裝課程相依套件 (`python -m pip install -r requirements.txt`
   （從存放庫根目錄執行）)。此 `agent-framework-a2a` <strong>介接器</strong> 目前為預覽版；範例使用
   1.x A2A Python SDK 及其 `http-server` 額外套件，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄中設定 `FOUNDRY_PROJECT_ENDPOINT` 。如果您的程式碼部署使用自訂 `.env`名稱，請將
   設定為該名稱；預設值為 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 代理程式協同運作的兩種方式

沒有單一的「多代理程式」模式。請選擇符合您 <strong>界線</strong>:

| 模式 | 代理程式的執行位置 | 連線方式 | 適用情境 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (第 2 課) | 單一程序、單一程式碼庫 | 記憶體內圖形 (`HandoffBuilder`, `WorkflowBuilder`) | 所有代理程式都由您擁有，並且一同部署。 |
| **代理程式對代理程式 (A2A)** (本課) | 個別服務、個別生命週期 | 開放式 **A2A 通訊協定** 透過 HTTP，並透過 <strong>代理程式卡片</strong> | 代理程式由不同團隊/或組織擁有、獨立擴展，或使用不同的架構撰寫。 |

交接著重於 <strong>應用程式內的路由</strong>. A2A 則著重於 **將代理程式組合為
獨立服務** ——這相當於代理程式領域中，從函式呼叫轉向微服務。

您在此建立的自訂多代理程式協調和網路 A2A 對等端，適用於 Foundry 中的
<strong>代管代理程式</strong> 路徑；Microsoft 365 Copilot <strong>自訂引擎代理程式</strong> 也支援
代理程式對代理程式的情境。
Microsoft Copilot harness **(預覽版)** 可在 Foundry 中委派工作給內建的子代理程式，但
這與獨立部署、透過網路連線的 A2A 對等端並非相同的界線。
Foundry 的 [受控 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是另一種 <strong>呼叫</strong> 遠端代理程式的方式： `a2a` 通訊協定 1.0 已正式推出；
`a2a_preview` 通訊協定 0.3 仍為預覽版。在此您會自行執行 <strong>伺服器和用戶端</strong>;
範例不會部署其中任何一者。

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

> **它們可以組合運作.** 您使用 `HandoffBuilder` 建立的協調器可以讓 **遠端 A2A 代理程式**
> 成為參與者——在程序內進行路由，連線至可在任何地方執行的服務。

---

## 2. A2A 的構成要素

A2A 是一種 <strong>開放式通訊協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都能使用 A2A 代理程式。以下四個概念很重要：

- <strong>代理程式卡片</strong> — 一份小型 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來公告代理程式的 **名稱、描述、URL、版本、
  技能和功能<strong>. 用戶端會透過此文件 </strong>探索** 遠端代理程式能執行哪些工作。
- <strong>技能</strong> — 宣告代理程式能執行的工作 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會用這些資訊判斷是否要呼叫該代理程式。
- <strong>工作</strong> — 服務可以直接傳回訊息，也可以將要求追蹤為一項 <strong>工作</strong> (已提交 →
  處理中 → 已完成/失敗)。此伺服器會在記憶體中追蹤工作，並將代理程式的
  串流文字發布為 <strong>成品</strong>: 用戶端會從已完成的工作中讀取輸出。
- <strong>探索</strong> — 用戶端只要取得 URL，就能擷取代理程式卡片並得知如何呼叫代理程式。

---

## 3. 將代理程式公開為 A2A 服務 — `a2a_server.py`

此 **建置/提供服務** 端會使用 `A2AExecutor`包裝程式碼助理。於
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中，代理程式卡片會
宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：用戶端
會同時得知訊息的傳送位置和編碼方式。其次，伺服器會掛載兩個路由：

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

請注意，代理程式程式碼 <strong>未經修改</strong> — `A2AExecutor` 會將您現有的代理程式調整為符合此通訊協定。
範例中的 `FoundryTextExecutor` 保留了 Responses 串流的一項細節：最後的
文字快照 <strong>會取代</strong> 串流片段，而不是再次附加答案。
代理程式卡片讓代理程式得以 <strong>供探索</strong> ，讓任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理程式 — `a2a_client.py`

此 <strong>使用</strong> 端會依 URL 連線至遠端代理程式， **並透過 URL**, 擷取其代理程式卡片，再呼叫該代理程式，
方式與呼叫本機代理程式完全相同。請參閱 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

此處 `url` 是受信任伺服器的基底 URL。只傳入 `url` 給 `A2AAgent` 會建立
最精簡的卡片，而不是擷取已發布的卡片。

這正是 A2A 的核心概念：從呼叫端來看，遠端代理程式和其他任何
`agent_framework` 代理程式一樣，因此您可以將它放入工作流程或將工作交給它——即使它是在
不同程序、不同機器上，由不同團隊擁有。

### 從頭到尾執行

請從 <strong>存放庫根目錄</strong>, 執行這些命令，並在兩個終端機中使用課程環境。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

您會看到程式碼助理的回應透過 A2A 通訊協定傳回。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發布的代理程式卡片。
如果連接埠 9000 忙碌，請同時變更 `A2A_PORT` 和 `A2A_SERVER_URL` 中的 `.env`。請讓 `A2A_HOST`
保持在迴圈位址：此示範 <strong>沒有驗證機制</strong>. 使用 Ctrl+C 停止伺服器。

**不使用 Azure:** 時，請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的迴圈位址連接埠上啟動伺服器、探索代理程式卡片，並傳送實際的
JSON-RPC 要求，透過 `A2AAgent`執行。只有由模型支援的代理程式會以確定性代理程式取代。

---

## 5. 企業考量

將代理程式轉變為網路服務後，會產生與任何分散式系統相同的考量——
此外還有一些 AI 專屬考量：

- **身分識別與驗證.** 代理程式卡片中的 `security_schemes` 和 `security_requirements`
  <strong>會描述</strong>, 驗證方式，但不會強制執行。部署前，請強制執行驗證，並
  授權每個呼叫端使用其工作和內容 ID。用戶端可以使用
  `auth_interceptor`附加認證；網路對等端應使用 HTTPS 和受信任的代理程式 URL。
- **治理.** 將 A2A 與 [第 6 課的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理程式可以發布為 **A2A 工具** 並納入受治理的工具箱，讓 RBAC、認證注入
  和護欄原則能集中套用。
- **可觀測性.** 要求現在會跨越程序界線，因此請在呼叫過程中傳遞追蹤資訊。
  在 [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) 上啟用 <strong>兩端</strong> 的
  協調器和每個遠端代理程式，以取得一筆端對端追蹤記錄。
- **版本管理.** 代理程式卡片具有 `version`。請將其視為 API：新增相容性變更是安全的；
  若要變更技能的契約而造成不相容，則需要新版本，並為使用者提供遷移期間。
- **可靠性.** 遠端代理程式可能各自獨立故障。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分故障。 `InMemoryTaskStore` 重新啟動時會遺失工作；正式環境中的複本需要
  具有擁有權檢查功能的共用持久化儲存區。
- **成本.** 遠端代理程式可能呼叫模型零次、一次或多次。扇出呼叫可能會增加權杖
  支出；請優先路由至 <strong>一個</strong> 合適的代理程式，而不是廣播給多個代理程式。

如果代理程式應依排程或事件稍後執行，而非立即呼叫對等端，請參閱
[第 10 課：例行作業](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以公開 **employee-search** 代理程式，並在連接埠
   9001 上提供自己的代理程式卡片和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等端.** 建置一個簡單的 `HandoffBuilder` (或純路由器) ，讓其參與者
   包含兩個 `A2AAgent`指向您兩個服務的項目。將查詢路由至正確的服務。
3. **保護服務.** 在用戶端新增 `auth_interceptor` ，並要求伺服器提供 bearer 權杖。
   如果缺少權杖，會發生什麼問題？在正式環境中，您會將權杖存放在哪裡？
4. **交接與 A2A.** 撰寫兩段短文：何時應保留第 2 課中的程序內
   交接？何時值得承擔 A2A 帶來的額外複雜性？請各舉一個具體範例。

---

## 資源

- [自行代管 A2A 代理程式 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能和多代理程式協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 通訊協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連線至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與代管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的代理程式（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連線至遠端 A2A 代理程式](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一頁:** [第 6 課 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->