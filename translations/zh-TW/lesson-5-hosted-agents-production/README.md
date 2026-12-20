# 課程 5：正式環境託管代理程式 — 儲存體、記憶體與治理

在 [課程 4](../lesson-4-agentdeployment/README.md) 中，您部署了 Developer Onboarding
代理程式，並將其設為 **Microsoft Foundry 託管代理程式** ，並在前端建置 ChatKit。該
課程回答了 *"如何推出代理程式?"*. 本課程將回答接下來的問題
在企業環境中： **代理程式的資料儲存在哪裡？由誰控管？如何符合合規性、
網路與治理要求?**

本課程最重要的概念，是了解 <strong>託管代理程式</strong> 與
<strong>能力主機</strong> 的差異——這兩個概念很容易混淆，但解決的是截然不同的
問題。

## 學習目標

完成本課程後，您將能夠：

- 說明 <strong>託管代理程式</strong> 提供的功能 (Microsoft 管理的執行環境) 以及它 <strong>不</strong>.
- 選擇由誰負責協調流程：提示代理程式、Microsoft Copilot harness **(預覽版)** （位於）
  Foundry，或您自己的託管代理程式程式碼。
- 說明 <strong>能力主機</strong> 的定義，以及您確切需要使用它的時機。
- 在下列項目之間做出選擇： <strong>基本代理程式設定</strong> (Microsoft 管理的儲存體) 與 <strong>標準代理程式設定</strong>
  (自備 Azure 資源).
- 了解如何保存 **對話記錄、檔案上傳內容與向量存放區** ，以及如何
  將它們重新導向至您自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 套用治理控制：資料主權、私人網路，以及 **託管 MCP 工具核准**.

---

## 先決條件

1. 已完成 [課程 4](../lesson-4-agentdeployment/README.md) ——您已部署託管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具有建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並在訂用帳戶中指派角色/資源群組。
3. **Azure CLI** 已完成驗證： `az login` (而且 `az account set --subscription <id>` 如果您有
   多個訂用帳戶).
4. 如果您要遵循選用的佈建程序， **Azure CLI 與 Bicep** 以及所需配額，包括
   所選模型、SKU 和區域。本課程不需要安裝 Python 套件。

> 本課程主要著重概念與控制平面。您可以從頭到尾閱讀，而不必
> 佈建任何資源，之後準備好設定
> 標準設定時，再進行實作練習。

---

## 1. 託管代理程式：Foundry 為您管理的項目

一個 <strong>託管代理程式</strong> 是指其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
。這就是 Foundry Agent Service。在課程 4 中，當您部署託管代理程式 (時（如您在課程 4 所做）)，Foundry 會提供：

- <strong>運算</strong> ——執行代理程式程式碼與工具的執行階段。
- <strong>運算資源規格</strong> ——Foundry 管理沙箱配置；課程 4 中的 `azure.yaml` requests
  會設定每個沙箱的 CPU 和記憶體。
- <strong>身分識別</strong> ——為代理程式提供受控識別，讓它不必使用密碼即可向 Azure 驗證。
- <strong>可觀測性</strong> ——追蹤與遙測 (請參閱課程 3 的可觀測性章節).
- <strong>工作階段管理</strong> ——平台會管理託管工作階段。呼叫端仍必須識別
  對話、串接回應，或傳送下一輪所需的歷史記錄。

> **重點:** 您 <strong>不</strong> 需要設定能力主機，只是為了 <em>執行</em> 託管
> 代理程式。託管代理程式可立即在 Microsoft 管理的基礎結構上運作。

> **託管選項 (預覽版).** 根據預設，Foundry 也會管理運算資源。如果您的
> 組織必須在自己的 Kubernetes 邊界內執行代理程式工作負載，Foundry 可以在您擁有的
> AKS 叢集上託管相同的容器代理程式。 **您擁有的 AKS 叢集**. 這會將叢集作業交由您負責
> ，且功能有所差異。請參閱 [課程 8](../lesson-8-hosted-agents-on-aks/README.md).

### 操作已部署的託管代理程式

從 <strong>已初始化的部署目錄</strong> （位於課程 4）中，檢查版本及其可呼叫的
端點。 `show` 會回報版本是否處於作用中狀態； `endpoint show` 會回報用戶端如何
連線至該端點。這兩個命令都不會傳送模型要求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

在下方 `agent_session_id` 使用 `create` 所傳回的值 `SESSION_ID` 下方 (Bash)。此工作階段是
由 VM 隔離的沙箱， <strong>不是</strong> 逐字稿。通常第一次呼叫時會自動建立；
若您需要在第一次要求前暫存檔案，請明確建立工作階段。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 會釋放執行中的運算資源，並保留一般工作階段的檔案； `delete` 永久
移除工作階段及其檔案。兩者都不能取代刪除 Responses 對話。
Foundry 會依 <strong>工作階段</strong>, 而非複本進行擴縮：課程 4 的 CPU 和 RAM 配置會按
每個作用中的沙箱計費，包括暫停前的閒置時間。請先確認 [託管代理程式的區域
可用性與定價](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
再選擇部署區域。本練習不需要任何預覽版開關。
若要依計時器或事件自動呼叫代理程式，請參閱 [課程 10：例行工作](../lesson-10-routines/README.md) (預覽版).
若要設定提取要求評估閘道、冒煙測試、分階段部署與升級，請參閱
[課程 13：代理程式的 CI/／CD](../lesson-13-agent-cicd/README.md).

---

## 2. 託管代理程式、提示代理程式，還是 Copilot harness？

在 [課程 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，您先選擇代理程式類型
，再選擇部署詳細資料。一個 <strong>託管代理程式</strong> 涉及的是 <em>代理程式執行的位置</em>, ，但
類型與執行階段的選擇也決定了 <strong>由誰負責協調流程</strong>. 由 Foundry 託管
不代表 Foundry 會決定您的控制流程。

| Foundry 中的選項 | 由誰負責協調流程？ | 您需要維護的項目 | 適用情境 |
|---|---|---|---|
| <strong>提示代理程式</strong> | Foundry 協調已設定的模型與支援的工具 | 版本化定義：模型、指示與工具 | 設定即可涵蓋工作需求 |
| **搭配 Microsoft Copilot harness 的提示代理程式 (預覽版)** | Microsoft 負責管理循環、工具、技能、沙箱工作區與內建子代理程式委派 | 提示代理程式定義，以及經過審查的工具與技能 | 您需要多步驟的工具、技能、檔案或命令作業，但不想操作執行階段 |
| <strong>託管代理程式</strong> | 您負責框架與應用程式控制流程；Foundry 負責託管 | 程式碼、容器、相依性、中介軟體與復原行為 | 您需要自訂狀態、分支、人工作業核准、交接或多代理程式協調 |

harness 是提示代理程式的 <strong>執行階段選擇</strong>, ，不是另一種代理程式類型。提示代理程式
不論是否使用 harness，都是透過 Responses API 呼叫。如果您
需要變更框架、相依性或處理程序模型，而不是設定
受管理的循環，請選擇託管代理程式。託管代理程式的長時間執行復原能力已於
**2026 年 10 月 28 日**; 正式推出，但您的應用程式仍需要檢查點與重複動作防護。
僅保留對話並不會啟用此功能。

> **重點:** Foundry 中的 Microsoft Copilot harness 目前為 **(預覽版)**. 只能在
> 建立代理程式時選取；不支援切換現有代理程式。不支援自備模型，且 Microsoft 不建議將此預覽版執行階段用於正式環境工作負載。
> ，且 Microsoft 不建議將此預覽版執行階段用於正式環境工作負載。

請將資料決策分開考量。 <strong>能力主機</strong> 仍會決定 Agent Service 支援的資料要儲存在哪裡，
無論您選擇哪種代理程式類型；它們不會選擇協調引擎。
harness 的對話工作區不能取代持久性輸出儲存體，而
能力主機也不是用來重新導向每個沙箱檔案或外部工具資料的開關。
請檢查每個已連線服務的儲存體與核准邊界。

Copilot Studio 除了標準 harness，也提供 Microsoft Copilot harness。
其自然語言編寫功能 **(預覽版)**, 技能、掛鉤、原生 Code Interpreter 與記憶體
**(預覽版)** 各自有其支援方式，並依使用量收取 Copilot Credits 費用。
Studio 的升級功能 **(預覽版)** 會從標準代理程式建立新的 harness 代理程式，而不是
直接切換現有代理程式。
請勿將 Foundry 預覽版的限制或計費假設套用到其他平台。

---

## 3. 託管代理程式與能力主機

**託管代理程式與能力主機解決的是不同問題.**

<strong>託管代理程式</strong> 提供由 Microsoft 管理的執行環境，包括運算、擴縮、
身分識別、可觀測性與工作階段管理。您 <strong>不</strong> 需要能力主機，只是為了執行
託管代理程式。

<strong>能力主機</strong> 只有在您希望 Agent Service 使用 **客戶自有
資源，而非 Microsoft 管理的儲存體時才需要** 。如果您滿意預設的
Microsoft 管理儲存體、向量搜尋與對話保存功能， **則不需要設定
能力主機.**

如果您的組織要求 **資料主權、合規控制，或將資料儲存在您自己的
Azure Cosmos DB、Azure Storage 帳戶與 Azure AI Search 資源中**, ，
則您需要設定能力主機，將 Agent Service 連線至這些資源。
請另外選擇網路設定：基本或標準設定都支援私人網路，
但須符合 [網路需求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

簡而言之：

> 「 <strong>託管代理程式</strong> 」關乎 <em>代理程式執行的位置</em>. ；「 <strong>能力主機</strong> 」關乎 *代理程式的
> 資料儲存的位置*.

| 考量事項 | 託管代理程式 | 能力主機 |
|---------|--------------|-----------------|
| 運算 / 擴縮 / 身分識別 | ✅ 已提供 | — |
| 可觀測性 / 追蹤 | ✅ 已提供 | — |
| 對話與執行緒工作階段管理 | ✅ 已提供 | 重新導向 <em>其儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Cosmos DB |
| 上傳檔案的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Storage 帳戶 |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure AI Search |
| 執行代理程式所需？ | 只有選擇託管代理程式類型時才需要 | ❌ 不需要——選用 |
| 資料主權所需？ / 自備儲存體？ | ❌ 僅靠此項並不足夠 | ✅ 是 |

---

## 4. 基本與標準代理程式設定

Foundry 將兩種資料設定稱為 <strong>基本</strong> 與 <strong>標準</strong> 代理程式設定。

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

### 適合維持基本設定的情況 (不使用能力主機)

- 開發、原型製作與測試。
- Microsoft 管理的儲存體符合資料處理政策的內部工具。
- 您希望以最少的基礎結構，最快建立可運作的代理程式。

### 需要標準設定的情況 (能力主機)

- <strong>資料主權</strong> ——Agent Service 支援的資料必須保留在您的 Azure 訂用帳戶/區域中。
- <strong>安全性控制</strong> ——您必須使用自己的儲存體帳戶、資料庫與搜尋服務。
- <strong>合規性</strong> ——您有關於資料儲存位置的法規或組織要求。

僅使用私人網路並不代表必須採用標準設定。基本與標準設定都支援
自備虛擬網路；標準設定還會將 Agent Service 支援的資料放在您的資源中。

> **Microsoft 的建議:** 使用 <em>個別的</em> Foundry 帳戶/與專案，分別用於標準設定和
> 基本設定。切換儲存體時，不會 **移轉
> 現有代理程式定義、檔案、對話與向量存放區。** 請勿在課程 4 使用中的專案上進行實驗。

---

## 5. 能力主機的運作方式

「 <strong>能力主機</strong> 」是您在 <strong>兩個範圍</strong>: 設定的子資源：Foundry <strong>帳戶</strong>
與 Foundry <strong>專案</strong>. 。它會告知 Agent Service 在何處儲存及處理代理程式資料：
對話記錄、檔案上傳內容與向量存放區。

有兩項規則最重要：

1. **先設定帳戶，再設定專案.** 除非已存在
   帳戶層級的能力主機，否則您無法建立專案能力主機。
2. **設定不會繼承.** Agent Service 實際讀取的是 <strong>專案</strong> 能力主機，用以
   判斷要使用哪些儲存體、/對話與/向量資源。帳戶層級的
   連線 <em>不會</em> 由專案自動使用——專案能力主機必須
   明確參照這些連線。

### 標準設定所需的連線

能力主機會參照在 Foundry 帳戶／ <strong>專案中建立的</strong> (連線/，這些連線會指向) 您的 Azure 資源：
：

| 能力主機屬性 | 儲存內容 | 您的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義與對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上傳內容 / Blob 儲存體 | Azure Storage 帳戶 |
| `vectorStoreConnections` | 用於擷取的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(選用)* | 您自己的模型部署 | Azure OpenAI |

每個連線都必須填入服務的 `authType`, `category`, `target` (服務 **端點 URL**, ，而不是
資源識別碼)；並且必須填入 `metadata.ResourceId` (完整的 Azure 資源識別碼) ，否則 Agent Service
在執行階段將無法解析該資源。

### 設定能力主機 (控制平面)

若要建立新的測試環境，請使用 Microsoft 的 [標準設定 Bicep 範本](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
。它會佈建或連線至儲存體服務、設定連線與角色指派，
並依必要順序建立能力主機。部署前請先閱讀範本參數 **，以**
選取適用於您區域的支援 `gpt-5.1` 模型版本與容量，而不要
直接採用預設模型，並檢查選用的遙測資源。即使沒有人呼叫代理程式，也可能產生費用。請使用
私人網路設定 [，而非公用網路範本](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
（若有此需求）。

以下 **Azure Resource Manager** 要求僅示範兩種 capability host
資源；它們 <strong>不會</strong> 建立後端服務、權限或連線。首先
建立 <strong>帳戶</strong> capability host，並等待佈建成功：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

接著建立 <strong>專案</strong> capability host，並參照你的連線：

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
> - **每個範圍只能有一個 capability host.** 在相同範圍建立第二個會傳回錯誤 `409 Conflict`.
> - **不支援更新.** 若要變更設定，你必須 <strong>刪除並重新建立</strong> capability host。
> - **刪除具有破壞性.** 刪除 capability host 會移除代理程式對其所指向檔案、
>   對話和向量存放區的存取權。

### 確認運作正常

設定完成後，執行測試對話並確認：

- 對話會出現在 **你的 Azure Cosmos DB**.
- 上傳的檔案會出現在 **你的 Azure Storage 帳戶**.
- 向量資料會出現在 **你的 Azure AI Search 索引**.

---

## 6. 記憶與內容管理

「工作階段管理」 (是 Hosted Agent 的功能) 以及「執行緒的儲存位置」 (這兩項
考量) 結合起來，讓代理程式具備 <strong>記憶</strong>:

- Foundry 的 <strong>對話</strong> 會儲存依序排列的聊天項目。或者，Responses API 可以
  透過 `previous_response_id`串接呼叫，就像 Lesson 4 的冒煙測試一樣。這與儲存任意的
  處理程序狀態或記住所有過往聊天內容並不相同。
- 在 <strong>基本設定</strong>, 中，執行緒/對話狀態會儲存在 Microsoft 管理的儲存空間中。
- 在 <strong>標準設定</strong>, 中，相同的狀態會透過 **你的 Azure Cosmos DB** 持續儲存至
  `threadStorageConnections` ，提供持久、可查詢且符合資料主權要求的對話記錄。

Lesson 4 的 **ChatKit 執行緒** 是後端 SQLite 資料庫中的獨立記錄。其
最近的項目會在下一次要求時重新載入。Capability Host 不會 <strong>將</strong> 資料庫、追蹤記錄、MCP 流量或外部工具資料
移至 Cosmos DB。設計保留、存取和刪除政策時，請另外考量這些副本。
此外，在設計保留、存取和刪除政策時，請另外考量這些副本。

**長期記憶 (預覽).** 對話會記住單次聊天。若要在不同對話之間記住使用者的資訊，
請使用 Foundry 記憶體存放區，詳見
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. 治理與安全性檢查清單

將託管代理程式從原型推進至正式環境時，請使用此檢查清單：

- [ ] **記錄代理程式類型和執行階段選擇;** 請勿將預覽執行階段（例如
      Microsoft Copilot harness **(預覽版)** 在 Foundry 中提供的版本）用於正式環境。
- [ ] <strong>決定採用基本或標準設定</strong> 參考 §4 的問題，並記錄此決策。
- [ ] **資料主權:** 若有此需求，請設定 Capability Hosts，讓對話記錄
      (Cosmos DB)、檔案 (Storage)以及向量 (AI Search) 保留在你的訂用帳戶/區域中。
- [ ] **私人網路:** 為基本或標準設定選擇支援的自備虛擬網路設定，
      並檢視輸出相依性，不要假設所有工具流量都會留在
      你的網路內。
- [ ] **RBAC:** 授予最低權限。建立 capability host 需要在 **Foundry 帳戶上具備 Contributor** 角色；將存取權指派給你的 Azure 資源則需要
      User Access Administrator <strong>或</strong>
      Owner **角色。**.
- [ ] **Hosted MCP 工具治理:** 檢視代理程式可呼叫的每部 MCP 伺服器，並設定
      <strong>核准模式</strong> (請參閱 §8)。絕不可讓未經檢視的外部工具供正式環境中的代理程式使用。
- [ ] **可觀測性:** 確認追蹤/遙測已啟用 (Lesson 3) 以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 的費用會計入 <em>你的</em> 訂用帳戶，請調整資源規模並監控。
      基本設定會將儲存空間納入受控服務。

---

## 8. 託管 MCP 工具與核准工作流程

Lesson 4 的 Developer Onboarding Agent 已使用 **託管 MCP 工具** ——也就是
[Microsoft Learn MCP 伺服器](https://learn.microsoft.com/en-us/training/support/mcp) ——新增方式如下：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **Model Context Protocol (（MCP）)** 是一種開放標準，可讓代理程式探索並呼叫
使用統一介面的外部工具。 **託管 MCP 工具** 可讓 Foundry 代表
代理程式呼叫 MCP 伺服器。正式環境中有兩項重要的治理機制：

- **`approval_mode`** ——控制人類/呼叫者是否必須核准每次工具呼叫。
  - `never_require` 適用於 Microsoft Learn 這類受信任的唯讀伺服器，使用上很方便。
  - 對於可以 <strong>寫入</strong> 資料或存取敏感系統的伺服器，請要求核准，讓呼叫在執行前
    先經過檢視。這就是你的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> ——只連線至你已檢視並信任的 MCP 伺服器。請將 MCP
  URL 視為其他任何正式環境相依項目。

> **設計練習:** 在紙上變更政策，設為 `always_require`。你會在哪裡顯示
> 工具名稱和引數、驗證審核者身分，以及將核准或拒絕結果傳
> 回代理程式？Lesson 4 的純文字 ChatKit 配接器 <strong>並未</strong> 實作這個往返流程；
> 單獨變更旗標不會建立確認介面。

---

## 已驗證的內容

於 2026 年 12 月 10 日使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1，在暫用的
Microsoft Foundry 專案上搭配 Lesson 4 的代理程式進行檢查。

- **已實際執行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 並且 `delete --force`.
- **透過 SDK（而非 CLI）實際執行:** 建立、列出及顯示工作階段。測試機器上的登入延遲使對應的
  呼叫 `azd ai agent sessions create`, `list` 和 `show` 間歇性失敗，因此
  「 [操作已部署的託管代理程式](#operate-a-deployed-hosted-agent) 」中的精確命令並未
  針對這三個子命令進行實際驗證 (（這些子命令確實列在 CLI 說明中）。).
- **未執行:** 使用 Capability Hosts 的標準設定 (第 3 至 5 節)、自備儲存空間，以及
  治理檢查清單。請將這些章節視為設計指引，並在執行環境中的任何命令前，先對照連結的
  Learn 頁面逐一確認。

---

## 實作練習

1. **判斷情境類別.** 針對下列每個情境，決定採用 <em>基本</em> 或 <em>標準</em> 設定，並說明理由：
   (a) 駭客松示範， (b) 處理個人識別資訊（PII）的醫療照護入職助理， (c) 內部
   常見問題機器人， (d) 必須將所有資料留在區域內的銀行代理程式。
2. **對應儲存位置.** 針對 Lesson 4 的代理程式，列出哪個 capability host 屬性會儲存
   其 (a) 聊天記錄， (b) 上傳的員工檔案， (c) 向量嵌入。
3. **設計核准工作流程.** 為代理程式新增假設性的「建立 Jira 工單」MCP 工具。
   你會使用 `approval_mode` 什麼？為什麼？
4. **成本取捨.** 用兩到三個句子說明高流量代理程式從基本
   設定移至標準設定的成本影響。
5. **判斷情境類別：提示詞代理程式、提示詞代理程式 + Copilot harness，或託管代理程式.**
   請為下列情境選擇適合的方案： (a) 使用支援的搜尋工具的常見問題機器人， (b) 使用技能和殼層命令研究檔案的僅限預覽功能實驗，
   以及 (c) 具有自訂中介軟體、核准流程和專家交接機制的正式環境入職工作流程。說明由誰負責協調，以及為什麼
   Microsoft Copilot harness
   在 Foundry 中的預覽版 **(不是正式環境的選擇。)** 不是正式環境的選擇。

---

## 資源

- [標準設定 Bicep 範本和必要條件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理程式設定 (內建企業級就緒功能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理程式環境 (基本或標準設定)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網路](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [將連線新增至專案](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 伺服器](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示詞代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示詞代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行之託管代理程式的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的網路選項](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在自有 AKS 叢集上託管代理程式 (預覽版)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ——請參閱 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [在 Copilot Studio 中升級至 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清除:** 如果你佈建了專用實驗室，請檢視其資源，並在完成後移除實驗室
資源群組。只刪除代理程式不會停止自備
搜尋、資料庫、儲存或監控資源的計費。請勿刪除共用資源。

**上一課:** [Lesson 4 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課:** [Lesson 6 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->