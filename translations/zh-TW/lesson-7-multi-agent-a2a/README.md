# 課程 7：多代理協調與代理對代理 (A2A)

透過 [課程 6](../lesson-6-toolbox/README.md) ，你可以建立受治理的工具和託管代理。
但實際系統很少只使用 <strong>一個</strong> 代理。隨著規模擴大，你會組合 <strong>多個</strong> 代理——其中有些由你
擁有，有些由其他團隊擁有，有些則完全在其他組織中執行。本課程將探討
代理如何 <strong>協同運作</strong>.

你已在
[課程 2 的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中見過一種多代理設計： <strong>交接</strong>
模式，其中分流代理會將工作交給專業代理 <strong>在單一程序</strong>. 本課程將更進一步，
來到上一個層級—— **代理對代理 (A2A)**, 這是供獨立執行的代理使用的開放式通訊協定，讓它們
<strong>以網路服務的形式</strong> 跨越程序、團隊和組織界線互相呼叫。

## 學習目標

完成本課程後，你將能夠：

- 說明以下兩者的差異： <strong>程序內協調</strong> (交接/工作流程) 與
  **代理對代理 (A2A)** 通訊，並選擇適合的方式。
- 描述 A2A 的構成要素： <strong>代理卡</strong>, <strong>技能</strong>, <strong>工作</strong>, 和 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理公開為 A2A 服務，並 `A2AExecutor`.
- <strong>將</strong> 遠端代理當成網路對等節點使用，並 `A2AAgent`.
- 將企業考量套用至 A2A： **安全性、身分識別、治理、可觀測性和成本**.

---

## 先備知識

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理開發與協調).
2. 伺服器需要 <strong>伺服器</strong>, 具備一個 **Microsoft Foundry** 專案，且有一個 `gpt-5-codex` 部署；並且
   **Azure CLI** 已完成驗證 `az login`。本機用戶端不需要 Azure 認證。
3. **Python 3.12+** 並已安裝課程相依項目 (`python -m pip install -r requirements.txt`
   （從存放庫根目錄執行）)。 `agent-framework-a2a` <strong>介接器</strong> 目前為預覽版；範例使用
   1.x A2A Python SDK 及其 `http-server` 額外套件，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄設定 `FOUNDRY_PROJECT_ENDPOINT` 。若你的程式碼部署使用自訂 `.env`名稱，請將
   設為該名稱；預設值為 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 代理協同運作的兩種方式

多代理模式不只一種。請依照你的 <strong>界線</strong>:

| 模式 | 代理的執行位置 | 代理的連線方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (課程 2) | 同一個程序、同一個程式碼庫 | 記憶體內圖形 (`HandoffBuilder`, `WorkflowBuilder`) | 所有代理都由你擁有並一同部署。 |
| **代理對代理 (A2A)** (本課程) | 不同服務、不同生命週期 | 開放式 **A2A 通訊協定** 透過 HTTP，並透過 <strong>代理卡</strong> | 代理由不同團隊擁有/或組織，能獨立擴展，或使用不同的架構撰寫。 |

交接是指 <strong>在應用程式內部進行路由</strong>. A2A 則是指 **將代理組合成
獨立服務** ——相當於代理領域中，從函式呼叫轉向微服務。

你在此建立的自訂多代理協調與網路 A2A 對等節點，符合 Foundry 中的
<strong>託管代理</strong> 路徑；Microsoft 365 Copilot <strong>自訂引擎代理</strong> 也支援
代理對代理情境。
Microsoft Copilot harness **(預覽版)** 可在 Foundry 中委派工作給內建子代理，但
這與獨立部署、透過網路連線的 A2A 對等節點並非相同的界線。
Foundry 的 [受管理 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是另一種 <strong>呼叫</strong> 遠端代理的方式： `a2a` 協定 1.0 已正式推出；
`a2a_preview` 協定 0.3 仍為預覽版。在此你會自行執行 <strong>伺服器和用戶端</strong>;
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

> **它們可以組合使用.** 你使用 `HandoffBuilder` 建立的協調器可以 **遠端 A2A 代理**
> 作為參與者——在程序內將工作路由至可在任何地方執行的服務。

---

## 2. A2A 的構成要素

A2A 是一種 <strong>開放式通訊協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都能使用 A2A 代理。以下四個概念很重要：

- <strong>代理卡</strong> ——一份小型 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來宣告代理的 **名稱、描述、URL、版本、
  技能和功能<strong>. 用戶端會透過此文件 </strong>探索** 遠端代理能做什麼。
- <strong>技能</strong> ——代理宣告自己能做的事 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會依據這些資訊判斷是否呼叫代理。
- <strong>工作</strong> ——服務可以直接傳回訊息，也可以將請求追蹤為一個 <strong>工作</strong> (已提交 →
  執行中 → 已完成/失敗)。此伺服器會在記憶體中追蹤工作，並將代理的
  串流文字發布為 <strong>成品</strong>: 也就是用戶端從已完成的工作中讀取的輸出。
- <strong>探索</strong> ——只取得 URL 的用戶端會擷取代理卡，並得知如何呼叫代理。

---

## 3. 將代理公開為 A2A 服務—— `a2a_server.py`

「 **建置/提供服務** 」部分會使用 `A2AExecutor`包裝程式碼助理。於
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中，其代理卡會
宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：用戶端
會同時知道要將訊息傳送至何處，以及如何編碼。其次，伺服器會掛載兩個路由：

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

請注意，代理程式碼 <strong>完全未變</strong> — `A2AExecutor` ，只需將你現有的代理轉接至此通訊協定。
範例中的 `FoundryTextExecutor` 保留了 Responses 串流的一項細節：最終的
文字快照 <strong>會取代</strong> 串流片段，而不是再次附加答案。
代理卡讓代理能夠 <strong>被探索</strong> ，任何 A2A 用戶端都能找到它。

---

## 4. 使用遠端代理—— `a2a_client.py`

「 <strong>使用</strong> 」部分會透過 URL 連接至遠端代理 **，**, 擷取其代理卡，並以
與本機代理完全相同的方式呼叫它。請參閱 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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
最基本的代理卡，而不會擷取已發布的代理卡。

這正是 A2A 的核心：從呼叫端的角度來看，遠端代理就和其他任何
`agent_framework` 代理一樣，因此你可以將它加入工作流程或將工作交給它——即使它執行於
不同的程序、不同的電腦，且由不同的團隊擁有。

### 端對端執行

請從 <strong>存放庫根目錄</strong>, 執行以下命令，並在兩個終端機中使用課程環境。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理透過 A2A 通訊協定傳回回應。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發布的代理卡。
如果連接埠 9000 已被使用，請同時變更 `A2A_PORT` 和 `A2A_SERVER_URL` 中的設定 `.env`。請讓 `A2A_HOST`
保持使用迴路介面位址：此示範 <strong>沒有驗證機制</strong>. 按 Ctrl+C 停止伺服器。

**不使用 Azure:** 時，請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的迴路介面位址連接埠啟動伺服器、探索代理卡，並透過
傳送實際的 JSON-RPC 要求 `A2AAgent`。只有由模型提供的代理會替換為確定性代理。

---

## 5. 企業考量

將代理轉變為網路服務後，就會面臨與任何分散式系統相同的考量——
以及一些 AI 專屬考量：

- **身分識別與驗證.** 代理卡中的 `security_schemes` 和 `security_requirements`
  <strong>僅描述</strong>, 驗證方式，並不會強制執行。部署前，請強制執行驗證，並
  授權每個呼叫端使用其工作和內容 ID。用戶端可透過
  `auth_interceptor`附加認證；網路對等節點應使用 HTTPS 和受信任的代理 URL。
- **治理.** 將 A2A 與 [課程 6 的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理可以發布為 **A2A 工具** 並納入受治理的工具箱，以便在中央套用 RBAC、認證注入
  和防護欄政策。
- **可觀測性.** 現在要求會跨越程序界線，因此請在呼叫過程中傳遞追蹤資訊。
  在 [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) 上啟用 <strong>兩者</strong> 的
  協調器和每個遠端代理，才能取得單一端對端追蹤。
- **版本管理.** 代理卡具有 `version`。請將它視為 API：新增功能的變更是安全的；
  若要變更技能的契約而造成不相容，則需要新版本，並留出供使用者遷移的時間。
- **可靠性.** 遠端代理可能各自獨立失效。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分失敗。 `InMemoryTaskStore` 會在重新啟動時遺失工作；正式環境中的複本需要
  共用且持久的儲存區，並搭配擁有權檢查。
- **成本.** 遠端代理可能會呼叫模型零次、一次或多次。扇出呼叫可能會增加 token
  支出；請優先路由至 <strong>一個</strong> 合適的代理，而不是廣播給多個代理。

若代理應在稍後依排程或事件執行，而非立即呼叫對等節點，請參閱
[課程 10：常式](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以便在連接埠 **9001 上公開** employee-search 代理
   ，並為其設定專屬代理卡和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等節點.** 建立一個小型 `HandoffBuilder` (或一般路由器) ，其參與者
   包含兩個 `A2AAgent`個指向兩個服務的 s。將查詢路由至適當的服務。
3. **保護服務.** 在用戶端加入 `auth_interceptor` ，並要求伺服器提供 bearer token。
   如果缺少 token，會發生什麼事？在正式環境中應將 token 存放在哪裡？
4. **交接與 A2A.** 撰寫兩段簡短文字：何時應保留課程 2 的程序內
   交接？何時值得承擔 A2A 帶來的額外複雜性？請各舉一個具體例子。

---

## 參考資源

- [自行託管 A2A 代理 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能與多代理協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 通訊協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連線至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的代理（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理與自訂引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連線至遠端 A2A 代理](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一課:** [課程 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->