# 課程 7：多代理程式協調與代理程式對代理程式 (A2A)

由 [課程 6](../lesson-6-toolbox/README.md) 開始，你可以建構受管治的工具和託管代理程式。
但實際系統很少只使用 <strong>一個</strong> 代理程式。隨着規模擴大，你會組合 <strong>多個</strong> 代理程式——有些由你
擁有，有些由其他團隊擁有，還有些完全在其他機構運行。本課程會講解
代理程式如何 <strong>協作</strong>.

你已在
[課程 2 的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中接觸過一種多代理程式設計： <strong>交接</strong>
模式，當中分流代理程式會將工作轉交給專門代理程式 <strong>同一個程序內</strong>. 本課程會
再深入一層，探討 **代理程式對代理程式 (A2A)**, 這個開放協定，適用於以獨立
<strong>網絡服務</strong> 形式運行，並跨越程序、團隊和機構界線互相呼叫的代理程式。

## 學習目標

完成本課程後，你將能夠：

- 解釋 <strong>程序內協調</strong> (交接/工作流程) 與
  **代理程式對代理程式 (A2A)** 通訊之間的分別，並選擇合適的方式。
- 描述 A2A 的組成部分： **Agent Card**, <strong>技能</strong>, <strong>工作</strong>, 和 <strong>探索</strong>.
- <strong>使用</strong> Microsoft Agent Framework 代理程式建立 A2A 服務 `A2AExecutor`.
- <strong>將</strong> 遙距代理程式作為網絡對等端使用 `A2AAgent`.
- 將企業方面的考量應用於 A2A： **安全性、身份、管治、可觀測性和成本**.

---

## 先修要求

1. 已完成 [課程 2](../lesson-2-agent-development/README.md) (代理程式開發與協調).
2. 伺服器方面需要 <strong>伺服器</strong>, 一個 **Microsoft Foundry** 專案，並具備 `gpt-5-codex` 部署，以及
   **Azure CLI** 已完成驗證 `az login`本機用戶端不需要 Azure 認證。
3. **Python 3.12+** 並已安裝課程所需的相依套件 (`python -m pip install -r requirements.txt`
   在存放庫根目錄執行)。 `agent-framework-a2a` <strong>配接器</strong> 屬於預覽版；此範例使用
   1.x A2A Python SDK 及其 `http-server` 額外套件，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄設定 `FOUNDRY_PROJECT_ENDPOINT` 。如果你的程式碼部署使用自訂 `.env`名稱，請將
   設定為該名稱；預設值是 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 代理程式協作的兩種方式

多代理程式並沒有單一的設計模式。請選擇符合你 <strong>界線</strong>:

| 模式 | 代理程式的執行位置 | 代理程式的連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (課程 2) | 一個程序、一個程式碼庫 | 記憶體內圖表 (`HandoffBuilder`, `WorkflowBuilder`) | 所有代理程式都由你擁有，並一併部署。 |
| **代理程式對代理程式 (A2A)** (本課程) | 不同服務、不同生命週期 | 開放的 **A2A 協定** 透過 HTTP，並透過 **Agent Card** | 代理程式由不同團隊擁有/或機構擁有、各自獨立擴展，或以不同框架編寫。 |

交接關乎 <strong>應用程式內的路由</strong>. A2A 則關乎 **將代理程式組合成
獨立服務** ——相當於代理程式版的函式呼叫轉向微服務。

你在此建構的自訂多代理程式協調機制和網絡 A2A 對等端，適用於 Foundry 的
<strong>託管代理程式</strong> 路徑；Microsoft 365 Copilot 的 <strong>自訂引擎代理程式</strong> 亦支援
代理程式對代理程式情境。
Microsoft Copilot 控制框架 **(預覽版)** 可在 Foundry 中委派工作給內置子代理程式，但
這與獨立部署、透過網絡連接的 A2A 對等端並非同一種界線。
Foundry 的 [受管 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是呼叫遙距代理程式的另一種方式： <strong>呼叫</strong> 遙距代理程式： `a2a` 協定 1.0 已正式推出；
`a2a_preview` 協定 0.3 仍屬預覽版。在此你會自行執行 <strong>伺服器和用戶端</strong>;
範例不會部署任何一方。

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

> **組合.** 你使用 `HandoffBuilder` 建構的協調器可以 **遙距 A2A 代理程式**
> 作為參與者——由程序內路由至可在任何地方運行的服務。

---

## 2. A2A 的組成部分

A2A 是一種 <strong>開放協定</strong> (並非 Microsoft 專屬)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都可以使用 A2A 代理程式。當中有四個重要概念：

- **Agent Card** ——一份小型 JSON 文件，發佈於
  `/.well-known/agent-card.json`，用來宣傳代理程式的 **名稱、描述、URL、版本、
  技能和功能<strong>. 用戶端會透過它 </strong>探索** 遙距代理程式能夠做甚麼。
- <strong>技能</strong> ——代理程式宣告自己能夠執行的事項 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會用這些資訊判斷是否呼叫該代理程式。
- <strong>工作</strong> ——服務可以直接傳回訊息，或將請求追蹤為一項 <strong>工作</strong> (已提交 →
  處理中 → 已完成/失敗)。此伺服器會在記憶體中追蹤工作，並將代理程式的
  串流文字發佈為 <strong>成品</strong>: 即用戶端從已完成工作讀取的輸出。
- <strong>探索</strong> ——只取得 URL 的用戶端會擷取 Agent Card，並得知如何呼叫代理程式。

---

## 3. 將代理程式公開為 A2A 服務—— `a2a_server.py`

「 **建置/提供服務** 」部分會使用 `A2AExecutor`包裝編碼助理。
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 會執行兩項工作。首先，其 Agent Card 會
宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：用戶端
會同時得知訊息應傳送至何處，以及如何編碼。其次，伺服器會掛載兩個路由：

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

請留意，代理程式程式碼 <strong>沒有變更</strong> — `A2AExecutor` ，配接器會將你現有的代理程式轉換為符合協定的代理程式。
此範例的 `FoundryTextExecutor` 保留了 Responses 串流的一項細節：最後的
文字快照 <strong>會取代</strong> 串流片段，而非再次附加答案。
Agent Card 令代理程式 <strong>可供探索</strong> 讓任何 A2A 用戶端都能找到它。

---

## 4. 使用遙距代理程式—— `a2a_client.py`

「 <strong>使用</strong> 」部分會透過 URL 連接至遙距代理程式 **，**, 擷取其 Agent Card，並像呼叫本機代理程式一樣呼叫它。請參閱
以下 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

這裏 `url` 是受信任伺服器的基底 URL。只傳入 `url` 給 `A2AAgent` 則會建構
最簡化的卡片，而不會擷取已發佈的卡片。

這正是 A2A 的核心：從呼叫方的角度來看，遙距代理程式就像任何其他
`agent_framework` 代理程式一樣，因此你可以將它加入工作流程，或將工作交接給它——即使它運行
於不同程序和不同電腦，並由不同團隊擁有。

### 端對端執行

在 <strong>存放庫根目錄</strong>, 使用課程環境，並在兩個終端機中執行以下命令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你會看到編碼助理的回應透過 A2A 協定傳送過來。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發佈的 Agent Card。
如果連接埠 9000 正在使用，請同時更改 `A2A_PORT` 和 `A2A_SERVER_URL` 中的值 `.env`。請將 `A2A_HOST`
保留在迴圈位址：此示範 <strong>沒有驗證機制</strong>. 按 Ctrl+C 停止伺服器。

**不使用 Azure:** 時執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的迴圈位址連接埠啟動伺服器、探索 Agent Card，並傳送真正的
JSON-RPC 請求至 `A2AAgent`。只有由模型支援的代理程式會被確定性代理程式取代。

---

## 5. 企業方面的考量

將代理程式轉變為網絡服務，會帶來與任何分散式系統相同的考量——
以及一些 AI 專屬的考量：

- **身份與驗證.** Agent Card 中的 `security_schemes` 和 `security_requirements`
  <strong>會描述</strong>, 驗證方式，但不會強制執行。部署前，請強制執行驗證，並
  根據每位呼叫者的工作和內容 ID 授權。用戶端可使用
  `auth_interceptor`附加認證；網絡對等端應使用 HTTPS 和可信任的代理程式 URL。
- **管治.** 將 A2A 與 [課程 6 的 Toolbox](../lesson-6-toolbox/README.md)結合：遙距
  代理程式可以發佈為 **A2A 工具** 並置於受管治的工具箱中，讓 RBAC、認證注入
  和防護欄政策可以集中套用。
- **可觀測性.** 請求現在會跨越程序界線，因此應在呼叫過程中傳遞追蹤資訊。
  在 [Foundry 可觀測性 / OpenTelemetry](../lesson-3-agent-evals/README.md) 中啟用 <strong>兩者</strong> 的
  協調器和每個遙距代理程式，以取得一條端對端追蹤記錄。
- **版本管理.** Agent Card 包含 `version`。請將它視為 API：新增內容是安全的；
  若技能合約有重大變更，則需要新版本，並為使用者提供遷移期。
- **可靠性.** 遙距代理程式可能各自獨立失效。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分故障。 `InMemoryTaskStore` 重新啟動時會遺失工作；正式環境中的複本需要
  具備擁有權檢查的共用持久儲存空間。
- **成本.** 遙距代理程式可能進行零次、一次或多次模型呼叫。扇出可能會增加 token
  開支；與其向多個代理程式廣播，不如路由至 <strong>一個</strong> 合適的代理程式。

如果代理程式應在稍後按排程或事件執行，而非立即呼叫對等端，請參閱
[課程 10：例行程序](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以公開 <strong>員工搜尋</strong> 代理程式，並在連接埠
   9001 上提供自己的 Agent Card 和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遙距對等端.** 建構一個小型 `HandoffBuilder` (或純路由器) ，其參與者
   包括兩個 `A2AAgent`，分別指向你的兩個服務。將查詢路由至合適的服務。
3. **加強安全性.** 為用戶端加入 `auth_interceptor` ，並要求伺服器提供 bearer token。
   如果缺少 token，會出現甚麼問題？正式環境中應將 token 儲存在哪裏？
4. **交接與 A2A.** 撰寫兩段短文：甚麼時候應保留課程 2 的程序內
   交接方式？甚麼時候 A2A 所增加的複雜性才值得？請各舉一個具體例子。

---

## 資源

- [自行託管 A2A 代理程式 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能與多代理程式協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連接至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot 控制框架 (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 控制框架公告及託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot 控制框架驅動的代理程式（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連接至遙距 A2A 代理程式](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一課:** [課程 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->