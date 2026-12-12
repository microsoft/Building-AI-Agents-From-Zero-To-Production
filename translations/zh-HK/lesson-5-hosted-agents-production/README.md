# 課程 5：正式環境代管代理程式 — 儲存、記憶與治理

在 [Lesson 4](../lesson-4-agentdeployment/README.md) 中，你已部署 Developer Onboarding
Agent 作為 **Microsoft Foundry Hosted Agent** ，並在前端加入 ChatKit。該
課程回答了 *"如何推出代理程式?"*. 本課程將回答接下來的問題
在企業環境中： **代理程式的資料儲存在哪裏？由誰控制？如何符合合規、
網絡和治理要求?**

本課程中最重要的概念，是了解以下兩者之間的分別： **Hosted Agent** 與
**Capability Host** ——這兩個概念很容易混淆，但它們解決的是截然不同的
問題。

## 學習目標

完成本課程後，你將能夠：

- 解釋 **Hosted Agent** 為你提供甚麼 (由 Microsoft 管理的執行環境) ，以及它 <strong>不</strong>.
- 選擇由誰負責協調：提示代理程式、Microsoft Copilot harness **(預覽版)** （位於
  Foundry），或你的代管代理程式程式碼。
- 解釋 **Capability Host** 是甚麼，以及你究竟在甚麼時候需要它。
- 在以下兩者之間作出選擇： <strong>基本代理程式設定</strong> (由 Microsoft 管理的儲存空間) 與 <strong>標準代理程式設定</strong>
  (自備 Azure 資源).
- 了解 **對話記錄、檔案上載和向量儲存庫** 如何保存，以及如何
  將它們重新導向至你自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 套用治理控制：資料主權、私人網絡，以及 **Hosted MCP 工具核准**.

---

## 先決條件

1. 已完成 [Lesson 4](../lesson-4-agentdeployment/README.md) ——你已部署代管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具備建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並在訂用帳戶和/資源群組中指派角色。
3. **Azure CLI** 已登入： `az login` (以及 `az account set --subscription <id>` 如果你有
   多個訂用帳戶).
4. 如果你要按照選用的佈建程序操作， **Azure CLI 和 Bicep** 以及所選
   模型、SKU 和區域的配額。本課程不需要安裝任何 Python 套件。

> 本課程主要講解概念和控制平面。你可以由頭到尾閱讀，而無需
> 佈建任何資源，然後在準備好設定
> 標準設定時再進行實作練習。

---

## 1. Hosted Agent：Foundry 為你管理的項目

一個 **Hosted Agent** 是指其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
Foundry Agent Service。當你像在 Lesson 4 中一樣部署代管代理程式時 (（如同你在 Lesson 4 所做）)，Foundry 會提供：

- <strong>運算</strong> ——執行代理程式程式碼和工具的執行階段。
- <strong>運算資源配置</strong> ——Foundry 管理沙箱配置；Lesson 4 的 `azure.yaml` requests
  會為每個沙箱要求 CPU 和記憶體。
- <strong>身分識別</strong> ——為代理程式提供受控身分識別，讓它無需密碼即可向 Azure 驗證。
- <strong>可觀測性</strong> ——追蹤和遙測 (請參閱 Lesson 3 的可觀測性一節).
- <strong>工作階段管理</strong> ——平台會管理代管工作階段。呼叫端仍必須識別
  對話、串接回應，或傳送下一輪所需的記錄。

> **重點:** 你 <strong>不</strong> 需要設定 Capability Host 才能 <em>執行</em> Hosted
> Agent。Hosted Agent 可在由 Microsoft 管理的基礎架構上即時運作。

> **代管選項 (預覽版).** Foundry 預設也會運作運算資源。如果你的
> 機構必須在自己的 Kubernetes 邊界內執行代理程式工作負載，Foundry 可以在由你擁有的
> AKS 叢集上代管相同的容器代理程式 **你擁有的 AKS 叢集**. 這會令叢集操作改由你負責
> 而且功能亦有所不同。請參閱 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md).

### 操作已部署的代管代理程式

在 Lesson 4 中的 <strong>已初始化部署目錄</strong> 內，檢查版本及其可呼叫的
端點。 `show` 會回報版本是否處於作用中狀態； `endpoint show` 會回報用戶端可以如何
連線至該版本。這兩個命令都不會傳送模型要求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

使用 `agent_session_id` 由以下命令傳回的 `create` 值作為 `SESSION_ID` 以下 (Bash)命令的參數。此工作階段是
以 VM 隔離的沙箱， <strong>而</strong> 非對話記錄。通常第一次呼叫時會自動建立工作階段；
如果你需要在首次要求前暫存檔案，請明確建立工作階段。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 會釋放正在執行的運算資源，並保留一般工作階段中的檔案； `delete` 會永久
刪除工作階段及其檔案。兩者都不能代替刪除 Responses 對話。
Foundry 會按 <strong>每個工作階段</strong>, 而非每個複本進行擴展：Lesson 4 的 CPU 和 RAM 配置會按
每個作用中的沙箱收費，包括暫停前的閒置時間。請先查看 [代管代理程式在各區域的
供應情況和定價](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
再選擇部署區域。本練習無需使用任何預覽版開關。
如要按時間表或事件自動呼叫代理程式，請參閱 [Lesson 10：routines](../lesson-10-routines/README.md) (預覽版).
如要設定提取要求評估閘、冒煙測試、分階段部署和升級，請參閱
[Lesson 13：代理程式 CI/／CD](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent、提示代理程式，還是 Copilot harness？

在 [Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，你先選擇了代理程式類型，
再選擇部署詳細資料。 **Hosted Agent** 關乎 <em>代理程式在哪裏執行</em>, ，但
類型和執行階段的選擇亦決定了 <strong>由誰負責協調</strong>. 由 Foundry 代管
並不代表 Foundry 會定義你的控制流程。

| Foundry 中的選項 | 由誰負責協調？ | 你需要維護甚麼 | 適用情況 |
|---|---|---|---|
| <strong>提示代理程式</strong> | Foundry 協調已設定的模型和支援的工具 | 經版本控制的定義：模型、指示和工具 | 設定已涵蓋該工作 |
| **使用 Microsoft Copilot harness 的提示代理程式 (預覽版)** | Microsoft 負責操作受管理的循環、工具、技能、沙箱工作區和內置的子代理程式委派功能 | 提示代理程式定義，以及經審核的工具和技能 | 你需要多步驟的工具、技能、檔案或命令工作，而無需操作執行階段 |
| **Hosted Agent** | 你負責框架和應用程式控制流程；Foundry 負責代管 | 程式碼、容器、相依性、中介軟件和復原行為 | 你需要自訂狀態、分支、人手核准、交接或多代理程式協調 |

harness 是一種 <strong>提示代理程式的執行階段選項</strong>, 而非另一種代理程式類型。提示代理程式
無論是否使用 harness，都是透過 Responses API 呼叫。如果
你需要更改框架、相依性或處理程序模型，而非設定
受管理的循環，便應選擇 Hosted Agent。代管代理程式的長時間執行韌性功能已於
**2026 年 10 月 28 日**; 正式推出；你的應用程式仍需要檢查點和防止重複操作的機制。
單靠保留對話並不會啟用此功能。

> **重點:** Foundry 中的 Microsoft Copilot harness 屬於 **(預覽版)**. 只可在
> 建立代理程式時選用；不支援切換現有代理程式。此預覽版不支援自備模型，
> 而且 Microsoft 不建議在正式環境工作負載中使用此預覽版執行階段。

資料方面的決定應分開處理。 **Capability Host** 仍會決定 Agent Service 所支援的
資料儲存位置，無論你選擇哪種代理程式類型；它們不會選擇協調引擎。
harness 的對話工作區不能取代持久的輸出儲存空間，而
Capability Host 也不是用來重新導向每個沙箱檔案或外部工具資料的開關。
請檢視每項已連線服務的儲存和核准界線。

Copilot Studio 也提供 Microsoft Copilot harness，並同時提供其標準 harness。
其自然語言編寫功能 **(預覽版)**, 技能、掛鉤、原生 Code Interpreter 和記憶功能
**(預覽版)** 各自有其支援方式，並按使用量以 Copilot Credits 收費。
Studio 的升級功能 **(預覽版)** 會根據標準代理程式建立新的 harness 代理程式，而非
就地切換現有代理程式。
不要將 Foundry 預覽版的限制或收費假設套用到其他平台。

---

## 3. Hosted Agent 與 Capability Host

**Hosted Agent 和 Capability Host 解決的是不同問題.**

**Hosted Agent** 提供由 Microsoft 管理的執行環境，包括運算、擴展、
身分識別、可觀測性和工作階段管理。你 <strong>不</strong> 需要 Capability Host 才能執行
Hosted Agent。

**只有在你希望 Agent Service 使用** 由客戶擁有的 **資源
而非由 Microsoft 管理的儲存空間時，才需要** Capability Host。如果你滿意預設的
由 Microsoft 管理的儲存空間、向量搜尋和對話持久性， **便無需設定
Capability Host.**

如果你的機構要求 **資料主權、合規控制，或將資料儲存在你自己的
Azure Cosmos DB、Azure Storage 帳戶和 Azure AI Search 資源中，**, 那麼
你需要設定 Capability Host，將 Agent Service 連線至這些資源。
網絡設定應另外選擇：基本或標準設定均支援私人網絡，
但須符合 [網絡要求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

簡單來說：

> 「 **Hosted Agent** 」關乎 <em>代理程式在哪裏執行</em>. 。「 **Capability Host** 」關乎 *代理程式的
> 資料儲存在哪裏*.

| 考慮事項 | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| 運算 / 擴展 / 身分識別 | ✅ 提供 | — |
| 可觀測性 / 追蹤 | ✅ 提供 | — |
| 對話及執行緒工作階段管理 | ✅ 提供 | 重新導向 <em>其儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 上載檔案的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Storage 帳戶 |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure AI Search |
| 執行代理程式是否必需？ | 只有在選擇代管代理程式類型時才需要 | ❌ 否 — 可選 |
| 資料主權是否必需？ / 自備儲存空間？ | ❌ 單靠此項並不足夠 | ✅ 是 |

---

## 4. 基本與標準代理程式設定

Foundry 將兩種資料設定稱為 <strong>基本</strong> 和 <strong>標準</strong> 代理程式設定。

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

### 何時使用基本設定 (無需 Capability Host)

- 開發、原型製作和測試。
- 對於符合資料處理政策的內部工具，可使用由 Microsoft 管理的儲存空間。
- 你希望以最少的基礎架構，最快建立可運作的代理程式。

### 何時需要標準設定 (Capability Host)

- <strong>資料主權</strong> ——Agent Service 支援的資料必須保留在你的 Azure 訂用帳戶/區域內。
- <strong>安全控制</strong> ——你必須使用自己的儲存體帳戶、資料庫和搜尋服務。
- <strong>合規</strong> ——你有關於資料儲存位置的法規或機構要求。

單靠私人網絡並不代表必須使用標準設定。基本和標準設定都支援
自備虛擬網絡；標準設定則會額外將 Agent Service 支援的資料存放在你的資源中。

> **Microsoft 的建議:** 使用 <em>不同的</em> Foundry 帳戶/和專案，分別用於標準設定和
> 基本設定。切換儲存空間時，現有的代理程式定義、檔案、對話和向量儲存庫 **不會
> 遷移** 。請勿在 Lesson 4 的正式使用專案中進行試驗。

---

## 5. Capability Host 的運作方式

「 **Capability Host** 」是一種子資源，你可以在以下 <strong>兩個範圍</strong>: 設定：Foundry <strong>帳戶</strong>
和 Foundry <strong>專案</strong>. 它會告訴 Agent Service 在哪裏儲存和處理代理程式資料：
對話記錄、檔案上載和向量儲存庫。

有兩項規則尤其重要：

1. **先設定帳戶，再設定專案.** 除非已存在
   帳戶層級的 capability host，否則你不能建立專案 capability host。
2. **設定不會繼承.** Agent Service 實際讀取的是 <strong>專案</strong> capability host，用以
   決定使用哪些儲存空間、/對話和/向量資源。帳戶層級的
   連線 <em>不會</em> 由專案自動使用——專案 capability host 必須
   明確參照這些連線。

### 標準設定所需的連線

Capability host 會參照在你的 Foundry 帳戶或 <strong>專案中</strong> (建立的連線/，這些連線) 指向
你的 Azure 資源：

| Capability host 屬性 | 儲存內容 | 你的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上載 / Blob 儲存體 | Azure Storage 帳戶 |
| `vectorStoreConnections` | 用於擷取的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(可選)* | 你自己的模型部署 | Azure OpenAI |

每項連線都必須填妥 `authType`, `category`, `target` (服務的 **端點 URL**, （而非
資源 ID)），以及 `metadata.ResourceId` (完整的 Azure 資源 ID) ，否則 Agent Service
在執行階段便無法解析該資源。

### 設定 Capability Host (控制平面)

如要建立新的測試環境，請使用 Microsoft 的 [標準設定 Bicep 範本](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
它會佈建或連線儲存服務、設定連線和角色指派，
並按所需次序建立 Capability Host。部署前請先閱讀範本參數， <strong>然後</strong>
選擇支援的 `gpt-5.1` 模型版本及你所在區域的容量，而不要
直接接受預設模型，並檢視選用的遙測資源。即使沒有人呼叫代理程式，這些資源仍可能產生費用。請使用
私人網絡設定 [，而非公用網絡範本，](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
以符合相關要求。

以下 **Azure Resource Manager** 要求只展示兩個能力主機
資源；它們不會 <strong>自行</strong> 建立後端服務、權限或連線。首先
建立 <strong>帳戶</strong> 能力主機，並等候成功佈建：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然後建立會參照你連線的 <strong>專案</strong> 能力主機：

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

> **請記住的限制:**
> - **每個範圍只可有一個能力主機.** 同一範圍內建立第二個會傳回 `409 Conflict`.
> - **不支援更新.** 如要更改設定，你必須 <strong>刪除並重新建立</strong> 能力主機。
> - **刪除會造成破壞.** 刪除能力主機會令代理無法再存取它所指向的檔案、
>   對話和向量儲存區。

### 驗證是否正常運作

完成設定後，執行測試對話並確認：

- 對話會顯示在 **你的 Azure Cosmos DB**.
- 已上載的檔案會顯示在 **你的 Azure Storage 帳戶**.
- 向量資料會顯示在 **你的 Azure AI Search 索引**.

---

## 6. 記憶與內容管理

「工作階段管理」 (是 Hosted Agent 的功能) 而「執行緒的儲存位置」 (是 Capability Host
所涉及的範疇) 兩者結合，為代理提供 <strong>記憶</strong>:

- Foundry <strong>對話</strong> 會保存排序好的聊天項目。你亦可以透過 Responses API
  串連呼叫，方法是使用 `previous_response_id`，如第 4 課的冒煙測試所示。這與儲存任意程序狀態或記住所有過往聊天
  並不相同。
- 在 <strong>基本設定</strong>, 中，執行緒/對話狀態會儲存在 Microsoft 管理的儲存空間。
- 在 <strong>標準設定</strong>, 中，同一狀態會透過 **你的 Azure Cosmos DB** ，持續儲存至
  `threadStorageConnections` ——讓對話記錄持久保存、可供查詢，並由你掌控。

第 4 課的 **ChatKit 執行緒** 是後端 SQLite 資料庫中的獨立記錄。其
最近的項目會在下一個要求中重播。Capability Host 不會 <strong>將</strong> 該
資料庫、追蹤記錄、MCP 流量或外部工具資料移至 Cosmos DB。設計保留、存取和刪除政策時，請
另外考慮這些副本。

**長期記憶 (預覽版).** 對話只會記住一次聊天。如要在不同對話之間記住使用者的資料，
請使用 Foundry 記憶體儲存區；第 14 課會介紹這項功能。
[第 14 課](../lesson-14-memory-and-skills/README.md).

---

## 7. 治理與安全檢查清單

將託管代理由原型推進至正式環境時，請使用此檢查清單：

- [ ] **記錄代理類型和執行階段選擇;** 不要將預覽版執行階段（例如
      Microsoft Copilot harness **(預覽版)** ）用於 Foundry 正式環境。
- [ ] <strong>決定採用基本還是標準設定</strong> 根據第 4 節的問題作出決定，並記錄下來。
- [ ] **資料主權:** 如有需要，請設定 Capability Hosts，讓對話記錄
      (Cosmos DB)、檔案 (Storage)和向量 (AI Search) 留在你的訂用帳戶/區域內。
- [ ] **私人網絡:** 為基本或標準設定選擇支援的自備虛擬網絡組態，並檢視輸出依賴項，切勿假設所有工具流量都會
      留在你的網絡
      之內。
- [ ] **RBAC:** 授予最低權限。建立能力主機需要在 **Contributor** 範圍內具有
      Foundry 帳戶的權限；將存取權指派給 Azure 資源則需要 **User Access Administrator**
      或 **Owner**.
- [ ] **託管 MCP 工具治理:** 檢視代理可呼叫的每部 MCP 伺服器，並設定
      <strong>核准模式</strong> (請參閱第 8 節)。切勿向正式環境代理公開未經檢視的外部工具。
- [ ] **可觀測性:** 確認追蹤/遙測已啟用 (第 3 課) ，以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 會計入 <em>你的</em> 訂用帳戶——
      請為它們設定合適規模並監察。基本設定會將儲存功能納入受管理服務。

---

## 8. 託管 MCP 工具與核准工作流程

第 4 課的 Developer Onboarding Agent 已使用 **託管 MCP 工具** ——即
[Microsoft Learn MCP 伺服器](https://learn.microsoft.com/en-us/training/support/mcp) ——並以下列方式新增：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol（ **模型內容通訊協定 (MCP)** ）是一項開放標準，讓代理以統一介面探索並呼叫
外部工具。 **託管 MCP 工具** 讓 Foundry 代替代理呼叫 MCP 伺服器。正式環境中有兩項重要的治理控制：
。

- **`approval_mode`** ——控制是否必須由人手/呼叫者核准每次工具呼叫。
  - `never_require` 適用於 Microsoft Learn 等值得信任、唯讀的伺服器，使用上十分方便。
  - 對於可以 <strong>寫入資料</strong> 或連接敏感系統的伺服器，請要求核准，確保呼叫在執行前
    經過檢視。這就是你的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> ——只連接你已檢視並信任的 MCP 伺服器。請將 MCP
  URL 視作任何其他正式環境依賴項。

> **設計練習:** 在紙上將政策改為 `always_require`。你會在哪裏顯示
> 工具名稱和引數、驗證審核者身分，以及將其核准或拒絕的結果傳回
> 代理？第 4 課的純文字 ChatKit 配接器並 <strong>沒有</strong> 實作這個往返流程；
> 單靠更改旗標並不會建立確認介面。

---

## 已驗證項目

於 2026 年 12 月 10 日使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1，在一個臨時
Microsoft Foundry 專案上，以第 4 課的代理進行檢查。

- **已實際執行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 及 `delete --force`.
- **透過 SDK（而非 CLI）實際執行:** 建立、列出和顯示工作階段。在測試機上，登入延遲令相應的
  等效 `azd ai agent sessions create`, `list` 和 `show` 呼叫間歇性失敗，因此
  「 [操作已部署的託管代理](#operate-a-deployed-hosted-agent) 」中的確切指令並未
  針對這三個子命令進行實際驗證 (（但它們確實列於 CLI 說明中）).
- **未執行:** 採用標準設定和 Capability Hosts 的 (第 3 至 5 節)、自備儲存空間，以及
  治理檢查清單。請將這些章節視為設計指引，並在環境中執行任何指令之前，先對照連結的
  Learn 頁面逐一核實。

---

## 實作練習

1. **為情境分類.** 請判斷以下每種情境應採用 <em>基本</em> 還是 <em>標準</em> 設定，並說明理由：
   (a) 黑客松示範、 (b) 處理個人身份資料的醫療保健入職助理、 (c) 內部
   常見問題機械人、 (d) 必須將所有資料保留在區域內的銀行代理。
2. **對應儲存位置.** 針對第 4 課的代理，列出哪項能力主機屬性會儲存
   其 (a) 聊天記錄、 (b) 已上載的員工檔案、 (c) 向量嵌入。
3. **設計核准工作流程.** 為代理加入一個假設的「建立 Jira 工作項目」MCP 工具。
   你會使用甚麼， `approval_mode` 原因是甚麼？
4. **成本取捨.** 用兩至三句說明高流量代理由基本設定
   改為標準設定的成本影響。
5. **為情境分類：提示代理、提示代理 + Copilot harness，或託管代理.**
   請為以下情境選擇方案： (a) 使用支援的搜尋工具的常見問題解答、 (b) 只供預覽的實驗，用技能和 Shell 命令研究
   檔案，以及 (c) 具備自訂
   中介軟件、核准和專家交接流程的正式環境入職工作流程。請說明由誰負責協調，以及為何
   Microsoft Copilot harness **(預覽版)** 不適合用作 Foundry 的正式環境方案。

---

## 資源

- [標準設定 Bicep 範本和先決條件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理設定 (內置企業級就緒功能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理環境 (基本與標準設定)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [為專案新增連線](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 伺服器](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio 代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理和自訂引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行的託管代理的韌性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的網絡選項](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在自己的 AKS 叢集上託管代理 (預覽版)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ——請參閱 [第 8 課](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [在 Copilot Studio 中升級至 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清理:** 如果你佈建了專用實驗室，請檢視其資源，並在完成後移除實驗室
資源群組。只刪除代理並不會停止自備
搜尋、資料庫、儲存或監察資源的計費。請勿刪除共用資源。

**上一課:** [第 4 課 — 代理部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課:** [第 6 課 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->