# 第 7 課：多智能體協調與智能體對智能體 (A2A)

作者： [第 6 課](../lesson-6-toolbox/README.md) 你可以建立受管治的工具和託管智能體。
但實際系統很少只使用 <strong>一個</strong> 智能體。隨着規模擴大，你會組合 <strong>多個</strong> 智能體——其中有些由你
擁有，有些由其他團隊擁有，還有些完全在其他組織中運行。本課將介紹
智能體如何 <strong>協作</strong>.

你已在
[第 2 課的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中見過一種多智能體設計： <strong>交接</strong>
模式，當中分流智能體會將工作路由至專家 <strong>在單一程序內</strong>. 本課將
再上一層——介紹 **智能體對智能體 (A2A)**, 這是一種開放協定，適用於以獨立
<strong>網絡服務</strong> 形式運行，並跨越程序、團隊和組織邊界互相呼叫的智能體。

## 學習目標

完成本課後，你將能夠：

- 解釋 <strong>程序內協調</strong> (交接/工作流程) 與
  **智能體對智能體 (A2A)** 通訊之間的差異，並選擇合適的方式。
- 描述 A2A 的組成部分： <strong>智能體卡片</strong>, <strong>技能</strong>, <strong>任務</strong>, 和 <strong>探索</strong>.
- <strong>將</strong> Microsoft Agent Framework 智能體公開為 A2A 服務，並使用 `A2AExecutor`.
- <strong>將</strong> 遠端智能體作為網絡對等方使用，並使用 `A2AAgent`.
- 將企業考量套用至 A2A： **安全性、身份識別、管治、可觀測性和成本**.

---

## 先修要求

1. 已完成 [第 2 課](../lesson-2-agent-development/README.md) (智能體開發與協調).
2. 伺服器需要 <strong>伺服器</strong>, 一個 **Microsoft Foundry** 專案，並具備 `gpt-5-codex` 部署；以及
   **Azure CLI** 已完成驗證 `az login`。本機用戶端不需要 Azure 憑證。
3. **Python 3.12+** 並已安裝課程所需的相依項目 (`python -m pip install -r requirements.txt`
   從儲存庫根目錄執行)。此 `agent-framework-a2a` <strong>介接器</strong> 仍為預發行版本；此範例使用
   1.x A2A Python SDK 及其 `http-server` 額外項目，並使用 Uvicorn 提供 HTTP 服務。
4. 在根目錄中設定 `FOUNDRY_PROJECT_ENDPOINT` 。如果你的程式碼部署使用自訂 `.env`名稱，請將
   設為該名稱；預設值為 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 智能體協作的兩種方式

多智能體模式並非只有一種。請根據你的 <strong>邊界</strong>:

| 模式 | 智能體的運行位置 | 連接方式 | 適用情況 |
|---------|------------------|------------------|----------|
| **交接 / 工作流程** (第 2 課) | 同一個程序、同一個程式碼庫 | 記憶體內圖形 (`HandoffBuilder`, `WorkflowBuilder`) | 所有智能體均由你擁有並一同部署。 |
| **智能體對智能體 (A2A)** (本課) | 不同服務，各自獨立的生命週期 | 開放的 **A2A 協定** 透過 HTTP，並透過 <strong>智能體卡片</strong> | 智能體由不同團隊擁有/或組織；它們可獨立擴展，或以不同框架編寫。 |

交接關乎 <strong>應用程式內的路由</strong>. A2A 則關乎將智能體組合成 **獨立服務
——這相當於智能體領域由函式呼叫轉向微服務。** 你在此處建置的自訂多智能體協調和網絡 A2A 對等方，屬於 Foundry 的

託管智能體
**路徑；Microsoft 365 Copilot** 自訂引擎智能體 <strong>亦支援</strong> 智能體對智能體的情境。
Microsoft Copilot 執行框架
在 Foundry 中的 **(預覽版)** 可委派工作予內置子智能體，但
這與獨立部署、透過網絡連接的 A2A 對等方並非同一種邊界。
Foundry 的 [受管 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是呼叫遠端智能體的另一種方式： <strong>呼叫</strong> 遠端智能體： `a2a` 協定 1.0 已正式推出；
`a2a_preview` 協定 0.3 仍為預覽版。在本課中，你會自行運行 <strong>伺服器和用戶端</strong>;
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

> **它們可以組合.** 你使用 `HandoffBuilder` 建置的協調器，可以讓 **遠端 A2A 智能體**
> 作為參與者——在程序內將工作路由至可在任何地方運行的服務。

---

## 2. A2A 的組成部分

A2A 是一種 <strong>開放協定</strong> (並非 Microsoft 專用)，因此 Microsoft
Agent Framework、LangGraph、自訂程式碼或其他公司的技術堆疊都可以使用 A2A 智能體。以下四個概念至關重要：

- <strong>智能體卡片</strong> ——一份小型 JSON 文件，發布於
  `/.well-known/agent-card.json`，用來宣告智能體的 **名稱、描述、URL、版本、
  技能和功能<strong>. 用戶端便可透過此方式 </strong>探索** 遠端智能體能做甚麼。
- <strong>技能</strong> ——智能體宣告可以執行的事項 (`id`, `name`, `description`, `tags`,
  `examples`)。用戶端 (和模型) 會據此判斷是否要呼叫該智能體。
- <strong>任務</strong> ——服務可以直接返回訊息，也可以將請求追蹤為一項 <strong>任務</strong> (已提交 →
  處理中 → 已完成/失敗)。此伺服器會在記憶體中追蹤任務，並將智能體的
  串流文字發布為一個 <strong>項目</strong>: 即用戶端從已完成的任務中讀取的輸出。
- <strong>探索</strong> ——用戶端只需取得 URL，即可擷取智能體卡片並了解如何呼叫智能體。

---

## 3. 將智能體公開為 A2A 服務—— `a2a_server.py`

「建置」 **建置/提供服務** 部分會使用 `A2AExecutor`包裝程式碼助理。在
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中，智能體卡片會
宣告 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：用戶端
既能得知訊息應傳送至何處，也能知道如何編碼。其次，伺服器會掛載兩個路由：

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

請注意，智能體程式碼 <strong>保持不變</strong> — `A2AExecutor` 會將你現有的智能體轉換為符合協定的智能體。
範例中的 `FoundryTextExecutor` 保留了 Responses 串流的一項細節：最終的
文字快照 <strong>會取代</strong> 串流片段，而不是再次附加答案。
智能體卡片讓智能體 <strong>可供探索</strong> 任何 A2A 用戶端使用。

---

## 4. 使用遠端智能體—— `a2a_client.py`

「使用」 <strong>使用</strong> 部分會連接至遠端智能體 **（按 URL）**, 擷取其智能體卡片，並像呼叫本機智能體一樣呼叫它。請參閱
此處 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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
最簡化的卡片，而不會擷取已發布的卡片。

這正是 A2A 的核心：從呼叫方的角度來看，遠端智能體與其他任何
`agent_framework` 智能體無異，因此你可以將它加入工作流程或將工作交接給它——即使它在
不同的程序、不同的電腦上運行，並由不同團隊擁有。

### 端對端執行

請在 <strong>儲存庫根目錄</strong>, 的兩個終端機中使用課程環境，並執行以下命令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你會看到程式碼助理的回應透過 A2A 協定傳回。在瀏覽器中開啟
`http://localhost:9000/.well-known/agent-card.json` 即可查看已發布的智能體卡片。
如果連接埠 9000 正在使用，請同時更改 `A2A_PORT` 和 `A2A_SERVER_URL` 中的設定 `.env`。請將 `A2A_HOST`
設為迴路介面：此示範 <strong>沒有驗證</strong>. 按 Ctrl+C 停止伺服器。

**無需 Azure:** 請執行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
測試會在可用的迴路介面連接埠啟動伺服器、探索智能體卡片，並透過
傳送實際的 JSON-RPC 請求 `A2AAgent`。確定性智能體只會取代依賴模型的智能體。

---

## 5. 企業考量

將智能體轉換為網絡服務會帶來與任何分散式系統相同的考量——
此外還有一些 AI 特有的考量：

- **身份識別與驗證.** 智能體卡片中的 `security_schemes` 和 `security_requirements`
  **只描述驗證方式，**, 但不會強制執行。部署前，請強制執行驗證，並
  授權每個呼叫方使用其任務和情境 ID。用戶端可以透過
  `auth_interceptor`附加憑證；網絡對等方應使用 HTTPS 和受信任的智能體 URL。
- **管治.** 將 A2A 與 [第 6 課的 Toolbox](../lesson-6-toolbox/README.md)結合使用：遠端
  智能體可以作為一個 **A2A 工具** 發布於受管治的工具箱中，讓 RBAC、憑證注入
  和防護欄政策能夠集中套用。
- **可觀測性.** 請求現在會跨越程序邊界，因此要在整個呼叫過程中傳遞追蹤資訊。
  在 [Foundry Observability / 中啟用 OpenTelemetry](../lesson-3-agent-evals/README.md) ，並套用至 <strong>兩者</strong> ——包括
  協調器和每個遠端智能體——以取得一條端對端追蹤記錄。
- **版本管理.** 智能體卡片包含 `version`。請將它視為 API：新增內容屬於安全變更；
  若要變更技能合約而造成不相容，則需要推出新版本，並為使用者安排遷移期。
- **可靠性.** 遠端智能體可能各自獨立故障。請設定逾時 (`A2AAgent(timeout=...)`) 並
  處理部分故障。 `InMemoryTaskStore` 重新啟動時會遺失任務；正式環境中的複本需要使用
  具備擁有權檢查的共用持久儲存。
- **成本.** 遠端智能體可能執行零次、一次或多次模型呼叫。扇出呼叫可能令 Token
  開支倍增；應優先路由至 <strong>一個</strong> 合適的智能體，而不是向多個智能體廣播。

如果智能體需要稍後按排程或事件運行，而非立即呼叫對等方，請參閱
[第 10 課：例行程序](../lesson-10-routines/README.md) (預覽版).

---

## 實作練習

1. **新增第二個服務.** 複製 `a2a_server.py` 以公開 **employee-search** 智能體，並在連接埠
   9001 上提供自己的智能體卡片和技能。啟動兩個服務，並讓用戶端分別呼叫它們。
2. **協調遠端對等方.** 建置一個小型 `HandoffBuilder` (或一般路由器) ，並讓其參與者
   包括兩個 `A2AAgent`指向你兩個服務的代理。將查詢路由至正確的服務。
3. **保護服務.** 在用戶端新增 `auth_interceptor` ，並要求伺服器提供持有人 Token。
   如果缺少 Token，會出現甚麼問題？在正式環境中，你會在哪裏儲存 Token？
4. **交接與 A2A.** 撰寫兩段短文：甚麼情況下你會保留第 2 課中的程序內
   交接？甚麼情況下 A2A 帶來的額外複雜性才值得？請各舉一個具體例子。

---

## 資源

- [自行託管 A2A 智能體 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流程功能與多智能體協調 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 協定規格](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [從 Foundry Agent Service 連接至 A2A 端點](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能體](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [將 Microsoft Copilot 執行框架與提示智能體搭配使用 (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 執行框架公告及託管智能體復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot 執行框架提供支援的智能體（Copilot Studio）](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式智能體與自訂引擎智能體](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 連接至遠端 A2A 智能體](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一頁:** [第 6 課 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->