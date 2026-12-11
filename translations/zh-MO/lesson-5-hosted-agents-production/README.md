# 課程 5：正式環境託管代理程式 — 儲存、記憶體及治理

在 [課程 4](../lesson-4-agentdeployment/README.md) 中，你部署了 Developer Onboarding
代理程式作為 **Microsoft Foundry 託管代理程式** ，並在前端加上 ChatKit。該
課程回答了 *"如何推出代理程式?"*. 本課程將回答接下來的問題
在企業環境中： **代理程式的資料儲存在哪裏？由誰控制？如何符合合規、
網絡及治理要求?**

本課程最重要的概念，是理解以下兩者的分別： <strong>託管代理程式</strong> 與
<strong>能力主機</strong> ——這兩個概念很容易混淆，但它們解決的是截然不同的
問題。

## 學習目標

完成本課程後，你將能夠：

- 說明 <strong>託管代理程式</strong> 提供甚麼 (由 Microsoft 管理的執行環境) 以及它 <strong>不會</strong>.
- 選擇由誰負責協調流程：提示代理程式、Microsoft Copilot 預覽版執行框架 **(預覽版)** （位於）
  Foundry，或你的託管代理程式程式碼。
- 說明 <strong>能力主機</strong> 是甚麼，以及你確切在哪些情況下需要使用它。
- 在以下兩種設定之間作出選擇： <strong>基本代理程式設定</strong> (由 Microsoft 管理的儲存空間) 及 <strong>標準代理程式設定</strong>
  (自備 Azure 資源).
- 了解如何保存 **對話記錄、檔案上載及向量儲存區** ，以及如何
  將它們重新導向至你自己的 Azure Cosmos DB、Azure Storage 及 Azure AI Search。
- 套用治理控制：資料主權、私人網絡及 **託管 MCP 工具核准**.

---

## 先決條件

1. 已完成 [課程 4](../lesson-4-agentdeployment/README.md) ——你已部署託管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具備建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並可在訂用帳戶資源群組中指派角色/。
3. **Azure CLI** 已驗證： `az login` (而且 `az account set --subscription <id>` 如果你有
   多個訂用帳戶).
4. 如果你選擇執行選用的佈建程序， **Azure CLI 和 Bicep** 以及所需配額，適用於
   所選的模型、SKU 及區域。本課程毋須安裝 Python 套件。

> 本課程主要講解概念及控制平面。你可以由頭到尾閱讀，而毋須
> 佈建任何資源，並在準備好設定
> 標準設定時再進行實作練習。

---

## 1. 託管代理程式：Foundry 為你管理的內容

一個 <strong>託管代理程式</strong> 是指其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
。在 Foundry Agent Service 中，當你像在課程 4 一樣部署託管代理程式 (時)，Foundry 會提供：

- <strong>運算</strong> ——執行代理程式程式碼及工具的執行階段。
- <strong>運算資源規模</strong> ——Foundry 會管理沙盒配置；課程 4 的 `azure.yaml` 要求
  是每個沙盒的 CPU 和記憶體。
- <strong>身分識別</strong> ——代理程式會使用受控識別向 Azure 驗證，毋須使用密碼。
- <strong>可觀測性</strong> ——追蹤及遙測 (請參閱課程 3 的可觀測性一節).
- <strong>工作階段管理</strong> ——平台會管理託管工作階段。呼叫端仍須識別
  對話、串接回應，或傳送下一輪所需的記錄。

> **重點:** 你 <strong>不</strong> 需要設定能力主機，才能 <em>執行</em> 託管
> 代理程式。託管代理程式在 Microsoft 管理的基礎結構上即可開箱即用。

> **託管選項 (預覽版).** Foundry 預設也會管理運算資源。如果你的
> 機構必須在自己的 Kubernetes 邊界內執行代理程式工作負載，Foundry 可以在
> 由你擁有的 AKS 叢集上託管 <strong>相同的容器代理程式</strong>. 這會令你負責叢集營運
> 而且功能有所不同。請參閱 [課程 8](../lesson-8-hosted-agents-on-aks/README.md).

### 操作已部署的託管代理程式

在課程 4 中 <strong>已初始化的部署目錄</strong> 內，檢查版本及其可呼叫的
端點。 `show` 會回報版本是否處於啟用狀態； `endpoint show` 則會回報用戶端如何
連線至該版本。這兩個命令都不會傳送模型要求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

請使用 `agent_session_id` 由 `create` 傳回的 `SESSION_ID` 以下 (Bash)。此工作階段是
以 VM 隔離的沙盒， <strong>而</strong> 非逐字稿。一般而言，第一次呼叫時會自動建立工作階段；
若要在首次要求前暫存檔案，請明確建立工作階段。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 會釋放正在執行的運算資源，並保留一般工作階段的檔案； `delete` 則會永久
刪除工作階段及其檔案。兩者都不能取代刪除 Responses 對話。
Foundry 按 <strong>工作階段</strong>, 而非複本來擴展規模：課程 4 中配置的 CPU 和 RAM 會按每個作用中的沙盒計費，
包括暫停前的閒置時間。請先查看 [託管代理程式在各區域的
供應情況及價格](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
，再選擇部署區域。本練習毋須啟用任何預覽版切換項。
如要按計時器或事件自動呼叫代理程式，請參閱 [課程 10：例行工作](../lesson-10-routines/README.md) (預覽版).
如要設定提取要求評估閘道、冒煙測試、分階段部署及推廣，請參閱
[課程 13：代理程式的/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. 託管代理程式、提示代理程式，還是 Copilot 執行框架？

在 [課程 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，你先選擇了代理程式類型，
再選擇部署細節。 <strong>託管代理程式</strong> 關乎 <em>代理程式的執行位置</em>, ，但
類型及執行階段的選擇亦決定了 <strong>由誰負責協調流程</strong>. 在 Foundry 上託管
你的程式碼，不代表 Foundry 會定義其控制流程。

| Foundry 中的選項 | 由誰負責協調流程？ | 你需要維護的內容 | 適用情況 |
|---|---|---|---|
| <strong>提示代理程式</strong> | Foundry 會協調已設定的模型及支援的工具 | 版本化定義：模型、指示及工具 | 設定足以應付該任務 |
| **採用 Microsoft Copilot 執行框架的提示代理程式 (預覽版)** | Microsoft 會操作受管理的循環、工具、技能、沙盒工作區及內置子代理程式委派功能 | 提示代理程式定義，以及經審核的工具和技能 | 你需要多步驟工具、技能、檔案或命令操作，但不想管理執行階段 |
| <strong>託管代理程式</strong> | 你負責框架及應用程式控制流程；Foundry 負責託管 | 程式碼、容器、相依項、中介軟件及復原行為 | 你需要自訂狀態、分支、人手核准、交接或多代理程式協調 |

執行框架是 <strong>提示代理程式的一種執行階段選擇</strong>, ，而非另一種代理程式類型。提示代理程式
無論是否採用執行框架，均透過 Responses API 呼叫。如果
你需要更改框架、相依項或處理程序模型，而不是設定
受管理的循環，便應選擇託管代理程式。託管代理程式的長時間執行韌性已於
**2026 年 10 月 28 日**; 正式推出；你的應用程式仍須設定檢查點及防止重複操作。
僅保留對話並不會啟用這項功能。

> **重點:** Foundry 中的 Microsoft Copilot 執行框架仍屬 **(預覽版)**. 只可在建立代理程式時選用；不支援切換現有代理程式。該預覽版執行階段
> 不支援自備模型，而且 Microsoft 不建議在正式環境工作負載中使用。
> 。

請將資料決策分開處理。 <strong>能力主機</strong> 仍會決定 Agent Service 支援的資料儲存位置，
無論你選擇哪種代理程式類型；它們不會選擇協調流程引擎。
執行框架的對話工作區不能取代持久性輸出儲存空間，而
能力主機亦不是用來重新導向所有沙盒檔案或外部工具資料的開關。
請檢視每個已連線服務的儲存及核准界限。

Copilot Studio 亦在其標準執行框架之外提供 Microsoft Copilot 執行框架。
其自然語言撰寫功能 **(預覽版)**, 技能、掛鉤、原生 Code Interpreter 及記憶體
**(預覽版)** 各自有其支援方式，並按使用量以 Copilot 點數計費。
Studio 的升級 **(預覽版)** 會從標準代理程式建立新的執行框架代理程式，而非
就地切換現有代理程式。
不要將 Foundry 預覽版的限制或計費假設套用到其他平台。

---

## 3. 託管代理程式與能力主機

**託管代理程式和能力主機解決的是不同問題.**

<strong>託管代理程式</strong> 提供由 Microsoft 管理的執行環境，包括運算、擴展、
身分識別、可觀測性及工作階段管理。你 <strong>不</strong> 需要能力主機才能執行
託管代理程式。

**只有在你希望 Agent Service 使用** 客戶擁有的 **資源
而非由 Microsoft 管理的儲存空間時，才需要** 能力主機。如果你接受預設的由 Microsoft 管理的
儲存空間、向量搜尋及對話持久性， **便不需要設定能力主機
。.**

如果你的機構要求 **資料主權、合規控制，或將資料儲存在你自己的
Azure Cosmos DB、Azure Storage 帳戶及 Azure AI Search 資源中，**, 則
請設定能力主機，將 Agent Service 連接至這些資源。
請另行選擇網絡設定：基本或標準設定均支援私人網絡，
但須符合 [網絡要求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

簡單來說：

> 「 <strong>託管代理程式</strong> 」關乎 <em>代理程式的執行位置</em>. ；「 <strong>能力主機</strong> 」關乎 *代理程式的
> 資料儲存位置*.

| 考量事項 | 託管代理程式 | 能力主機 |
|---------|--------------|-----------------|
| 運算 / 擴展 / 身分識別 | ✅ 已提供 | — |
| 可觀測性 / 追蹤 | ✅ 已提供 | — |
| 對話及對話串工作階段管理 | ✅ 已提供 | 重新導向 <em>資料儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 已上載檔案的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Storage 帳戶 |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure AI Search |
| 執行代理程式是否必要？ | 只有選擇託管代理程式類型時才需要 | ❌ 不需要 — 可選用 |
| 資料主權是否必要 / 自備儲存空間？ | ❌ 單靠此項並不足夠 | ✅ 是 |

---

## 4. 基本與標準代理程式設定

Foundry 將兩種資料設定稱為 <strong>基本</strong> 及 <strong>標準</strong> 代理程式設定。

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### 適用基本設定的情況 (無須能力主機)

- 開發、原型製作及測試。
- Microsoft 管理的儲存空間符合資料處理政策的內部工具。
- 你希望以最少的基礎結構，最快建立可運作的代理程式。

### 需要標準設定的情況 (需要能力主機)

- <strong>資料主權</strong> ——Agent Service 支援的資料必須保留在你的 Azure 訂用帳戶/區域內。
- <strong>安全性控制</strong> ——你必須使用自己的儲存體帳戶、資料庫及搜尋服務。
- <strong>合規</strong> ——你有關於資料儲存位置的監管或機構要求。

單是私人網絡並不要求使用標準設定。基本及標準設定均支援
自備虛擬網絡；標準設定亦會將代理程式支援的資料存放於你的資源中。

> **Microsoft 的建議:** 為標準設定使用 <em>獨立的</em> Foundry 帳戶/及專案，並與基本設定
> 分開。切換儲存空間時，不會 **移轉
> 現有的代理程式定義、檔案、對話及向量儲存區** 。不要在正在使用的課程 4 專案上進行試驗。

---

## 5. 能力主機的運作方式

一個 <strong>能力主機</strong> 是你在兩個範圍中設定的子資源： <strong>兩個範圍</strong>: Foundry <strong>帳戶</strong>
及 Foundry <strong>專案</strong>. 它會告知 Agent Service 在哪裏儲存及處理代理程式資料：
對話記錄、檔案上載及向量儲存區。

有兩項重要規則：

1. **先設定帳戶，再設定專案.** 除非已存在帳戶層級的能力主機，否則你無法建立
   專案能力主機。
2. **設定不會自動繼承.** Agent Service <strong>實際讀取的是</strong> 專案
   能力主機，以決定要使用哪些儲存資源、/對話資源和/向量資源。帳戶層級的
   連線 <em>不會</em> 由專案自動使用；專案能力主機必須
   明確參照這些連線。

### 標準設定所需的連線

能力主機會參照在 Foundry 帳戶 <strong>專案中建立的</strong> (連線/，並連接至) 你的 Azure 資源：
。

| 能力主機屬性 | 儲存內容 | 你的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上載 / Blob 儲存體 | Azure Storage 帳戶 |
| `vectorStoreConnections` | 用於擷取的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(選用)* | 你自己的模型部署 | Azure OpenAI |

每個連線都必須填寫服務的 `authType`, `category`, `target` (端點 URL **，而非**, 資源 ID
，並填妥)；否則 Agent Service `metadata.ResourceId` (完整的 Azure 資源 ID) 便無法在執行階段解析該資源。
。

### 設定能力主機 (控制平面)

如要建立新的測試環境，請使用 Microsoft 的 [標準設定 Bicep 範本](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
。它會佈建或連接儲存服務、設定連線及角色指派，
並按所需次序建立能力主機。部署前請閱讀範本參數， <strong>並</strong>
選取支援的 `gpt-5.1` 模型版本及適用於你所在區域的容量，而不要
直接接受預設模型，並檢視選用的遙測資源。即使沒有人呼叫代理程式，這些資源仍可能產生費用。請在需要時改用
私人網絡設定， [而非公用網絡範本](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
。

以下 **Azure Resource Manager** 個請求只示範兩個能力主機
資源；它們並不會 <strong>不</strong> 建立後端服務、權限或連線。首先
建立 <strong>帳戶</strong> 能力主機，並等候佈建成功：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然後建立 <strong>專案</strong> 能力主機，並參照你的連線：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **請記住以下限制:**
> - **每個範圍只能有一個能力主機.** 在相同範圍建立第二個會傳回 `409 Conflict`.
> - **不可更新.** 如要更改設定，你必須 <strong>刪除並重新建立</strong> 能力主機。
> - **刪除會造成破壞.** 刪除能力主機會撤銷代理程式對其所指向檔案、
>   對話及向量儲存庫的存取權。

### 確認運作正常

完成設定後，執行測試對話並確認：

- 對話會出現在 **你的 Azure Cosmos DB**.
- 已上載的檔案會出現在 **你的 Azure Storage 帳戶**.
- 向量資料會出現在 **你的 Azure AI Search 索引**.

---

## 6. 記憶與內容管理

「工作階段管理」 (是 Hosted Agent 的功能) 以及「執行緒的儲存位置」 (能力主機
兩方面) 結合起來，便能為你的代理程式提供 <strong>記憶</strong>:

- Foundry <strong>對話</strong> 會儲存排序後的聊天項目。你也可以透過 Responses API
  使用 `previous_response_id`串連呼叫，例如 Lesson 4 冒煙測試中的做法。這與儲存任意處理程序狀態或記住所有過往聊天並不
  相同。
- 在 <strong>基本設定</strong>, 中，執行緒/對話狀態會儲存在 Microsoft 管理的儲存空間中。
- 在 <strong>標準設定</strong>, 中，相同狀態會透過 **你的 Azure Cosmos DB** 保存至
  `threadStorageConnections` ，讓對話記錄持久保存、可供查詢並符合資料主權要求。

Lesson 4 的 **ChatKit 執行緒** 是後端 SQLite 資料庫中的獨立記錄。其
最近的項目會在下一次請求時重播。能力主機 <strong>不會</strong> 將該
資料庫、追蹤記錄、MCP 流量或外部工具資料移至 Cosmos DB。設計保留、存取及刪除政策時，請
另外考慮這些副本。

**長期記憶 (預覽).** 對話只會記住一次聊天。如要跨不同對話記住使用者的資料，
請使用 Foundry 記憶體，詳見
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. 治理與安全性檢查清單

將託管代理程式從原型推進至正式環境時，請使用此檢查清單：

- [ ] **記錄代理程式類型及執行階段選擇;** 不要將
      Microsoft Copilot harness **(預覽版)** 等預覽執行階段用於 Foundry 正式環境。
- [ ] <strong>決定採用基本或標準設定</strong> 根據 §4 的問題作出決定並記錄。
- [ ] **資料主權:** 如有此要求，請設定能力主機，確保對話記錄
      (Cosmos DB)、檔案 (Storage)及向量 (AI Search) 均保留在你的訂用帳戶/所在區域。
- [ ] **私人網絡:** 為基本或標準設定選擇受支援的自備虛擬網絡組態，
      並檢視對外依賴項，不要假設所有工具流量都會留在
      你的網絡內。
- [ ] **RBAC:** 授予最低權限。建立能力主機需要在 **Contributor** 角色中擁有
      Foundry 帳戶的權限；指派 Azure 資源的存取權則需要 **User Access Administrator**
      或 **Owner**.
- [ ] **Hosted MCP 工具治理:** 檢視代理程式可呼叫的每部 MCP 伺服器，並設定
      <strong>核准模式</strong> (請參閱 §8)。切勿讓正式環境代理程式使用未經審核的外部工具。
- [ ] **可觀測性:** 確認追蹤/遙測已啟用 (Lesson 3) 以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 會計入 <em>你的</em> 訂用帳戶費用，
      請妥善配置規模並監察。基本設定會將儲存空間納入受管理服務。

---

## 8. Hosted MCP 工具與核准工作流程

Lesson 4 的 Developer Onboarding Agent 已使用 **Hosted MCP 工具** ，即
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) ，加入方式如下：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **Model Context Protocol (MCP)** 」是一項開放標準，可讓代理程式以統一介面探索並呼叫
外部工具。 **Hosted MCP 工具** 可讓 Foundry 代表
代理程式呼叫 MCP 伺服器。正式環境中有兩項重要的治理措施：

- **`approval_mode`** — 控制是否必須由使用者/核准每次工具呼叫。
  - `never_require` 適合用於 Microsoft Learn 這類可信任的唯讀伺服器。
  - 對於可 <strong>寫入資料</strong> 或存取敏感系統的伺服器，請要求核准，確保呼叫在執行前
    先經審核。這就是你的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> — 只連線至你已審核並信任的 MCP 伺服器。請將 MCP
  URL 視為任何其他正式環境依賴項。

> **設計練習:** 在紙上將政策改為 `always_require`。你會在哪裏顯示
> 工具名稱及引數、驗證審核者身分，以及將其核准或拒絕結果傳回
> 代理程式？Lesson 4 的純文字 ChatKit 配接器 <strong>並未</strong> 實作這個往返流程；
> 單是更改旗標並不會建立確認介面。

---

## 驗證項目

於 2026 年 12 月 10 日使用 `azd` 1.40.2 及 `azure.ai.agents` 1.3.1，在臨時
Microsoft Foundry 專案中，透過 Lesson 4 代理程式進行驗證。

- **已實際執行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 及 `delete --force`.
- **透過 SDK 而非 CLI 實際執行:** 建立、列出及顯示工作階段。測試機器的登入延遲令等效的
  呼叫 `azd ai agent sessions create`, `list` 及 `show` 間歇性失敗，因此
  「 [操作已部署的託管代理程式](#operate-a-deployed-hosted-agent) 」中的確切命令並未
  就這三個子命令進行實際驗證 (（它們確實存在於 CLI 說明中）).
- **未執行:** 採用能力主機的標準設定 (第 3 至 5 節)、自備儲存空間及
  治理檢查清單。請將這些部分視為設計指引，並在執行任何命令前，先對照連結的
  Learn 頁面，確認命令適用於你的環境。

---

## 實作練習

1. **判斷情境類別.** 針對以下各項，判斷應採用 <em>基本</em> 還是 <em>標準</em> 設定，並說明理由：
   (a) 黑客松示範， (b) 處理個人身份資料的醫療保健入職助理， (c) 內部
   常見問題解答機械人， (d) 必須將所有資料保留在區域內的銀行代理程式。
2. **對應儲存位置.** 針對 Lesson 4 的代理程式，列出各項能力主機屬性會儲存哪些資料：
   其 (a) 聊天記錄， (b) 已上載的員工檔案， (c) 向量嵌入。
3. **設計核准工作流程.** 為代理程式加入假設的「建立 Jira 票證」MCP 工具。
   你會 `approval_mode` 使用甚麼方案，為甚麼？
4. **成本取捨.** 用兩至三句話說明高流量代理程式從基本
   設定轉為標準設定的成本影響。
5. **判斷情境類別：提示代理程式、提示代理程式 + Copilot harness，或託管代理程式.**
   請為以下情境作出選擇： (a) 使用受支援搜尋工具的常見問題解答， (b) 使用技能及 Shell 命令研究檔案的僅限預覽實驗，
   ，以及 (c) 具備自訂中介軟件、核准機制及專業代理程式交接功能的正式環境入職工作流程。請說明由誰負責協調工作，以及為甚麼
   會由其負責。
   Microsoft Copilot harness **(預覽版)** 並非 Foundry 的正式環境選項。

---

## 資源

- [標準設定 Bicep 範本及先決條件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [能力主機 — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理程式設定 (內建企業級就緒功能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理程式環境 (基本與標準設定)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [將連線新增至專案](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行的託管代理程式的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的網絡選項](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在自己的 AKS 叢集上託管代理程式 (預覽版)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — 請參閱 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [在 Copilot Studio 中升級至 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清理:** 如果你佈建了專用實驗室，請檢視其資源，並在完成後移除實驗室
資源群組。只刪除代理程式並不會停止自備
搜尋、資料庫、儲存或監察資源的收費。請勿刪除共用資源。

**上一課:** [Lesson 4 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課:** [Lesson 6 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->