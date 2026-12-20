# 課程 7：多代理協調與代理對代理 (A2A)

由 [課程 6](../lesson-6-toolbox/README.md) 可建立受管治的工具及託管代理。
但實際系統很少只使用 <strong>一個</strong> 代理。隨着規模擴大，您會組合 <strong>多個</strong> 代理——有些由您
擁有，有些由其他團隊擁有，有些則完全在其他機構內運行。本課程講解
代理如何 <strong>協同工作</strong>.

您已在
[課程 2 的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理設計： <strong>交接</strong>
模式，當中分流代理會將工作轉交給專家代理 <strong>於單一程序內</strong>. 本課程會進一步
探討——提升一個層次至 **代理對代理 (A2A)**, 一種開放協定，適用於作為獨立
<strong>網絡服務</strong> 運行，並可跨越程序、團隊及機構界限互相呼叫的代理。

## 學習目標

完成本課程後，您將能夠：

- 說明 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理對代理 (A2A)** 通訊之間的差異，並選擇合適的方式。
- 描述 A2A 的構成元素： <strong>代理卡</strong>, <strong>技能</strong>, <strong>任務</strong>, 及 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 代理公開為 A2A 服務，並使用 `A2AExecutor`.
- <strong>使用</strong> 遠端代理作為網絡對等節點，並使用 `A2AAgent`.
- 將企業方面的考量應用於 A2A： **安全性、身分識別、管治、可觀測性及成本**.

---

## 先決條件

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理開發與協調).
2. 伺服器方面需要 <strong>伺服器</strong>, 一個 **Microsoft Foundry** 專案，並有一個 `gpt-5-codex` 部署，以及
   **Azure CLI** 已使用以下方式驗證 `az login`。本機客戶端不需要 Azure 認證。
3. **Python 3.12+** 並已安裝課程相依項目 (`python -m pip install -r requirements.txt`
   在儲存庫根目錄中)。此 `agent-framework-a2a` <strong>介接器</strong> 仍屬預發佈版本；範例使用
   1.x A2A Python SDK 及其 `http-server` 額外套件，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄中設定 `FOUNDRY_PROJECT_ENDPOINT` 於根目錄中 `.env`。如果您的編碼部署使用自訂
   名稱，請將 `FOUNDRY_CODING_MODEL` 設為該名稱；預設值為 `gpt-5-codex`.

---

## 1. 代理協同工作的兩種方式

多代理模式並非只有一種。請選擇符合您 <strong>界限</strong>:

| 模式 | 代理的運行位置 | 代理的連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (課程 2) | 一個程序、一個程式碼庫 | 記憶體內圖表 (`HandoffBuilder`, `WorkflowBuilder`) | 所有代理均由您擁有並一同部署。 |
| **代理對代理 (A2A)** (本課程) | 獨立服務、獨立生命週期 | 開放 **A2A 協定** 透過 HTTP，並透過以下方式探索 <strong>代理卡</strong> | 代理由不同團隊擁有/機構，可獨立擴展，或以不同框架編寫。 |

交接關乎 <strong>應用程式內的路由</strong>. A2A 則關乎 **將代理組合為
獨立服務** ——相當於代理領域由函式呼叫轉向微服務。

您在此建立的自訂多代理協調及網絡 A2A 對等節點，屬於 Foundry 中的
<strong>託管代理</strong> 路徑；Microsoft 365 Copilot <strong>自訂引擎代理</strong> 亦支援
代理對代理情境。
Microsoft Copilot harness **(預覽版)** 可在 Foundry 中委派工作給內置子代理，但
這與獨立部署、以網絡連接的 A2A 對等節點並非相同的界限。
Foundry 的 [受管 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是呼叫遠端代理的另一種 <strong>方式</strong> ： `a2a` 協定 1.0 已正式推出；
`a2a_preview` 協定 0.3 仍處於預覽版。此處由您自行運行 <strong>伺服器和客戶端</strong>;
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

> **它們可組合使用.** 您使用 `HandoffBuilder` 建立的協調器可以讓 **遠端 A2A 代理**
> 作為參與者——在程序內將工作路由至可在任何地方運行的服務。

---

## 2. A2A 的構成元素

A2A 是一種 <strong>開放協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊均可使用 A2A 代理。以下四個概念相當重要：

- <strong>代理卡</strong> ——一份小型 JSON 文件，發佈於
  `/.well-known/agent-card.json`，用以公布代理的 **名稱、描述、URL、版本、
  技能及功能<strong>. 客戶端透過它 </strong>探索** 遠端代理可執行的工作。
- <strong>技能</strong> ——代理宣告可執行的工作 (`id`, `name`, `description`, `tags`,
  `examples`)。客戶端 (及模型) 會據此決定是否呼叫該代理。
- <strong>任務</strong> ——服務可直接傳回訊息，亦可將請求記錄為一項 <strong>任務</strong> (已提交 →
  處理中 → 已完成/失敗)。此伺服器會在記憶體中追蹤任務，並將代理的
  串流文字發佈為一項 <strong>產物</strong>: 即客戶端從已完成任務讀取的輸出。
- <strong>探索</strong> ——客戶端只要取得 URL，就可以擷取代理卡並知道如何呼叫代理。

---

## 3. 將代理公開為 A2A 服務—— `a2a_server.py`

此 **建置/提供服務** 一側會使用 `A2AExecutor`包裝編碼助理。於
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 會執行兩項工作。首先，其代理卡
會宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：客戶端
會同時得知訊息的傳送位置及編碼方式。其次，伺服器會掛載兩個路由：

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

請注意，代理程式碼 <strong>並無更改</strong> — `A2AExecutor` 會將您現有的代理調整為符合此協定。
範例中的 `FoundryTextExecutor` 保留了 Responses 串流的一項細節：最終的
文字快照 <strong>會取代</strong> 串流片段，而非將答案再次附加。
代理卡令代理 <strong>可供探索</strong> ，讓任何 A2A 客戶端都能找到它。

---

## 4. 使用遠端代理—— `a2a_client.py`

此 <strong>使用</strong> 一側會透過 URL 連接至遠端代理 **並以 URL 為依據**, 擷取其代理卡，並以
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

此處 `url` 是受信任伺服器的基礎 URL。只傳入 `url` 給 `A2AAgent` 會建立
精簡代理卡，而不會擷取已發佈的代理卡。

這正是 A2A 的核心：對呼叫端而言，遠端代理的行為與其他任何
`agent_framework` 代理相同，因此您可以將它加入工作流程或將工作交接給它——即使它在
不同程序、不同電腦上運行，並由不同團隊擁有。

### 完整執行一次

請在 <strong>儲存庫根目錄</strong>, 中，於兩個終端機使用課程環境執行以下命令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

您會看到編碼助理的回應透過 A2A 協定傳回。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發佈的代理卡。
如果連接埠 9000 已被使用，請同時更改 `A2A_PORT` 及 `A2A_SERVER_URL` 中的 `.env`。請將 `A2A_HOST`
維持在迴環介面上：此示範 <strong>沒有驗證</strong>. 按 Ctrl+C 停止伺服器。

**不使用 Azure:** 請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的迴環連接埠上啟動伺服器、探索代理卡，並傳送實際的
JSON-RPC 請求，透過 `A2AAgent`執行。只有由模型支援的代理會被確定性代理取代。

---

## 5. 企業方面的考量

將代理轉變為網絡服務，會帶來與任何分散式系統相同的考量——
此外還有一些 AI 專屬的考量：

- **身分識別與驗證.** 代理卡中的 `security_schemes` 和 `security_requirements`
  <strong>雖有說明</strong>, 但不會強制執行驗證。部署前，請強制執行驗證，並
  按每個呼叫端的任務 ID 和內容 ID 授權。客戶端可透過
  `auth_interceptor`附加認證；網絡對等節點應使用 HTTPS 及可信任的代理 URL。
- **管治.** 將 A2A 與 [課程 6 的 Toolbox](../lesson-6-toolbox/README.md)結合：遠端
  代理可作為 **A2A 工具** 發佈於受管治的工具箱中，讓 RBAC、認證注入
  及防護政策可集中套用。
- **可觀測性.** 請求現在會跨越程序界限，因此須在整個呼叫過程中傳遞追蹤資料。
  啟用 [Foundry 可觀測性 / OpenTelemetry](../lesson-3-agent-evals/README.md) 於 <strong>兩者</strong> ——即
  協調器及每個遠端代理，以取得一項端對端追蹤記錄。
- **版本管理.** 代理卡設有 `version`。請將它視為 API：新增內容通常安全；
  若要破壞技能的合約，則需要新版本，並為使用者安排遷移期。
- **可靠性.** 遠端代理可能各自獨立失效。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分失效。 `InMemoryTaskStore` 重新啟動時會遺失任務；正式環境的複本需要
  具有擁有權檢查的共用持久儲存。
- **成本.** 遠端代理可能會進行零次、一次或多次模型呼叫。扇出可能令 Token
  支出倍增；因此應優先路由至 <strong>一個</strong> 合適的代理，而非向多個代理廣播。

如需讓代理稍後按排程或事件執行，而非立即呼叫對等節點，請參閱
[課程 10：例行程序](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二項服務.** 複製 `a2a_server.py` 以公開 **employee-search** 代理，並在連接埠
   9001 上提供服務，同時使用其專屬代理卡和技能。啟動兩項服務，並讓客戶端分別呼叫它們。
2. **協調遠端對等節點.** 建立簡單的 `HandoffBuilder` (或純路由器) ，其參與者
   包括兩個 `A2AAgent`個指向您兩項服務的 s。將查詢路由至正確的服務。
3. **保護服務.** 在客戶端加入 `auth_interceptor` ，並要求伺服器提供 bearer token。
   缺少 Token 時會出現甚麼問題？在正式環境中，您會將 Token 儲存在哪裏？
4. **交接與 A2A.** 撰寫兩段短文：何時應保留課程 2 中程序內的
   交接？何時才值得承受 A2A 帶來的額外複雜性？請各舉一個具體例子。

---

## 資源

- [自行託管 A2A 代理 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能與多代理協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連接至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的代理（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理與自訂引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連接至遠端 A2A 代理](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一課:** [課程 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->