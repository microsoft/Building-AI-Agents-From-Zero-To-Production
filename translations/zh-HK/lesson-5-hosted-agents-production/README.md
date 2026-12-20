# 課程 5：正式環境託管代理程式 — 儲存、記憶與治理

在 [課程 4](../lesson-4-agentdeployment/README.md) 中，你部署了 Developer Onboarding
代理程式，作為 **Microsoft Foundry 託管代理程式** ，並在前端加上 ChatKit。該
課程回答了 *"如何發佈代理程式?"*. 本課程會回答接下來的問題
在企業環境中： **我的代理程式資料儲存在哪裏？由誰控制？如何符合合規、
網絡及治理要求?**

本課程最重要的概念，是分清 <strong>託管代理程式</strong> 與
<strong>能力主機</strong> 這兩個容易混淆、但解決截然不同
問題的概念。

## 學習目標

完成本課程後，你將能夠：

- 解釋 <strong>託管代理程式</strong> 提供甚麼 (Microsoft 管理的執行環境) ，以及它 <strong>不</strong>.
- 選擇由誰負責協調：提示詞代理程式、Microsoft Copilot harness **(預覽版)** （位於）
  Foundry，或你的託管代理程式程式碼。
- 解釋 <strong>能力主機</strong> 是甚麼，以及確切何時需要使用。
- 在以下兩者之間作出選擇： <strong>基本代理程式設定</strong> (Microsoft 管理的儲存空間) 與 <strong>標準代理程式設定</strong>
  (自備 Azure 資源).
- 了解如何保存 **對話記錄、檔案上載及向量儲存庫** ，以及如何
  將它們重新導向至你自己的 Azure Cosmos DB、Azure Storage 及 Azure AI Search。
- 套用治理控制：資料主權、私人網絡及 **託管 MCP 工具核准**.

---

## 先決條件

1. 已完成 [課程 4](../lesson-4-agentdeployment/README.md) — 你已部署託管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具備建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並可在訂用帳戶/資源群組中指派角色。
3. **Azure CLI** 已登入： `az login` (而且 `az account set --subscription <id>` 如果你有
   多個訂用帳戶).
4. 如果你按照選用的佈建程序操作， **Azure CLI 與 Bicep** 以及所選
   模型、SKU 和區域的配額。本課程無需安裝 Python 套件。

> 本課程主要講解概念及控制平面。你可以從頭到尾閱讀，而無需
> 佈建任何項目；準備好設定
> 標準設定時，再進行實作練習。

---

## 1. 託管代理程式：Foundry 為你管理的項目

一個 <strong>託管代理程式</strong> 是指其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
。部署託管代理程式時（如課程 4 所示），Foundry Agent Service 會提供： (如你在課程 4 中所做)，Foundry 會提供：

- <strong>運算</strong> — 執行代理程式程式碼及工具的執行環境。
- <strong>運算資源大小</strong> — Foundry 管理沙箱配置；課程 4 的 `azure.yaml` 要求
  每個沙箱的 CPU 和記憶體。
- <strong>身分識別</strong> — 為代理程式提供受控身分識別，讓它無需密碼即可向 Azure 進行驗證。
- <strong>可觀測性</strong> — 追蹤及遙測 (請參閱課程 3 的可觀測性部分).
- <strong>工作階段管理</strong> — 平台會管理託管工作階段。呼叫端仍須識別
  對話、串連回應，或傳送下一輪所需的歷史記錄。

> **重點:** 你 <strong>不</strong> 需要設定能力主機，才能 <em>執行</em> 託管
> 代理程式。託管代理程式可直接在 Microsoft 管理的基礎結構上運作。

> **託管選項 (預覽版).** 預設情況下，Foundry 亦會管理運算資源。如果你的
> 機構必須在自己的 Kubernetes 邊界內執行代理程式工作負載，Foundry 可以在
> 由你擁有的 AKS 叢集上託管 **同一個容器代理程式。**. 這會將叢集操作工作交由你負責
> ，而且功能有所不同。請參閱 [課程 8](../lesson-8-hosted-agents-on-aks/README.md).

### 操作已部署的託管代理程式

在課程 4 中 <strong>已初始化的部署目錄</strong> ，檢查版本及其可呼叫的
端點。 `show` 會回報版本是否處於作用中狀態； `endpoint show` 會回報用戶端如何
連線至該端點。這兩個命令都不會發出模型請求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

使用 `agent_session_id` 所傳回的值 `create` 作為 `SESSION_ID` 以下內容 (Bash)。此工作階段是
以 VM 隔離的沙箱， <strong>而非</strong> 對話記錄。通常第一次呼叫時會自動建立工作階段；
如果需要在首次請求前暫存檔案，請明確建立工作階段。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 會釋放正在執行的運算資源，並保留一般工作階段的檔案； `delete` 永久
移除工作階段及其檔案。兩者都不能取代刪除 Responses 對話。
Foundry 會按 <strong>每個工作階段</strong>, 而非每個複本進行擴展：課程 4 的 CPU 和 RAM 配置會按
每個作用中的沙箱計費，包括暫停前的閒置時間。請先查看 [託管代理程式的區域
供應情況及定價](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
再選擇部署區域。本練習無需啟用任何預覽版開關。
如要按時間表或事件自動呼叫代理程式，請參閱 [課程 10：例行程序](../lesson-10-routines/README.md) (預覽版).
如要設定提取要求評估閘門、冒煙測試、分階段部署及升級，請參閱
[課程 13：代理程式的/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. 託管代理程式、提示詞代理程式，還是 Copilot harness？

在 [課程 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，你先選擇代理程式類型，
再選擇部署詳細資料。 <strong>託管代理程式</strong> 關乎 *代理程式的執行位置，*, 但
類型及執行環境的選擇亦決定 <strong>由誰負責協調</strong>. 由 Foundry 託管
並不代表 Foundry 會定義其控制流程。

| Foundry 中的選項 | 由誰負責協調？ | 你需要維護甚麼 | 適用情況 |
|---|---|---|---|
| <strong>提示詞代理程式</strong> | Foundry 協調已設定的模型及受支援工具 | 有版本控制的定義：模型、指示及工具 | 設定已涵蓋相關工作 |
| **使用 Microsoft Copilot harness 的提示詞代理程式 (預覽版)** | Microsoft 負責管理迴圈、工具、技能、沙箱工作區及內置的子代理程式委派 | 提示詞代理程式定義，以及經審核的工具和技能 | 你需要多步驟工具、技能、檔案或命令操作，但不想自行操作執行環境 |
| <strong>託管代理程式</strong> | 你負責框架及應用程式控制流程；Foundry 負責託管 | 程式碼、容器、相依項目、中介軟件及復原行為 | 你需要自訂狀態、分支、人手核准、交接或多代理程式協調 |

harness 是 **提示詞代理程式的執行環境選項，**, 而非另一種代理程式類型。提示詞代理程式
無論有沒有使用 harness，都是透過 Responses API 呼叫。如果
你需要更改框架、相依項目或處理程序模型，而非設定
受管理的迴圈，就應選擇託管代理程式。託管代理程式的長時間執行韌性已於
**2026 年 10 月 28 日**; 正式推出；但你的應用程式仍須使用檢查點並防止重複操作。
僅保留對話並不會啟用此功能。

> **重點:** Foundry 中的 Microsoft Copilot harness 屬於 **(預覽版)**. 只可在建立代理程式時選用
> ；不支援切換現有代理程式。此功能不支援自備模型，而且 Microsoft 不建議在正式環境工作負載中使用此預覽執行環境。
> 此預覽執行環境不適用於正式環境工作負載。

請將資料決策分開處理。 <strong>能力主機</strong> 仍會決定 Agent Service 支援的
資料儲存位置，不論你選擇哪種代理程式類型；它們不會選擇協調引擎。
harness 的對話工作區不能取代持久化輸出儲存空間，而
能力主機亦不是重新導向所有沙箱檔案或外部工具資料的開關。
請檢視每項已連線服務的儲存及核准界線。

Copilot Studio 除了提供標準 harness，亦提供 Microsoft Copilot harness。
其自然語言撰寫功能、 **(預覽版)**, 技能、掛鉤、原生 Code Interpreter 及記憶功能
**(預覽版)** 各有自己的支援方式，並按使用量以 Copilot Credits 計費。
Studio 的升級功能 **(預覽版)** 會根據標準代理程式建立新的 harness 代理程式，而不是
原地切換現有代理程式。
不要將 Foundry 預覽版的限制或計費假設套用至其他平台。

---

## 3. 託管代理程式與能力主機

**託管代理程式與能力主機解決的是不同問題.**

<strong>託管代理程式</strong> 提供 Microsoft 管理的執行環境，包括運算、擴展、
身分識別、可觀測性及工作階段管理。你 <strong>不</strong> 需要能力主機，便可執行
託管代理程式。

**只有當你想讓 Agent Service 使用** 客戶擁有的 **資源
而非 Microsoft 管理的儲存空間時，才需要** 能力主機。如果你滿意預設的
Microsoft 管理儲存空間、向量搜尋及對話持久化， **便無需設定能力主機
。.**

如果你的機構要求 **資料主權、合規控制，或將資料儲存在自有的
Azure Cosmos DB、Azure Storage Account 及 Azure AI Search 資源中，**, 那麼
你便需要設定能力主機，將 Agent Service 連接至這些資源。
網絡設定請另行選擇：基本或標準設定都支援私人網絡，
但須符合 [網絡要求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

一句話概括：

> 「 <strong>託管代理程式</strong> 」關乎 *代理程式的執行位置。*. 「 <strong>能力主機</strong> 」關乎 *代理程式的
> 資料儲存位置。*.

| 考量項目 | 託管代理程式 | 能力主機 |
|---------|--------------|-----------------|
| 運算 / 擴展 / 身分識別 | ✅ 已提供 | — |
| 可觀測性 / 追蹤 | ✅ 已提供 | — |
| 對話及執行緒工作階段管理 | ✅ 已提供 | 重新導向 <em>儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 上載檔案的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Storage Account |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure AI Search |
| 執行代理程式是否必需？ | 只有選擇託管代理程式類型時才需要 | ❌ 不需要 — 可選 |
| 資料主權是否必需？ / 自備儲存空間？ | ❌ 單靠此項並不足夠 | ✅ 是 |

---

## 4. 基本與標準代理程式設定

Foundry 將這兩種資料設定稱為 <strong>基本</strong> 和 <strong>標準</strong> 代理程式設定。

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

### 何時繼續使用基本設定 (無需能力主機)

- 開發、原型製作及測試。
- Microsoft 管理的儲存空間符合資料處理政策的內部工具。
- 你想以最少的基礎結構，最快建立可運作的代理程式。

### 何時需要標準設定 (能力主機)

- <strong>資料主權</strong> — Agent Service 支援的資料必須留在你的 Azure 訂用帳戶/區域內。
- <strong>安全控制</strong> — 你必須使用自己的儲存帳戶、資料庫及搜尋服務。
- <strong>合規</strong> — 你有關於資料儲存位置的法規或機構要求。

單是私人網絡並不代表必須使用標準設定。基本及標準設定都支援
自備虛擬網絡；標準設定另外會將支援的代理程式資料放在你的資源中。

> **Microsoft 的建議:** 為標準設定和基本設定使用 <em>獨立的</em> Foundry 帳戶/及專案。切換儲存空間時，現有代理程式定義、檔案、對話及向量儲存庫
> 不會 **移轉
> 。請勿在正在使用的課程 4 專案上進行試驗。** 。

---

## 5. 能力主機的運作方式

「 <strong>能力主機</strong> 」是你在以下 <strong>兩個範圍</strong>: 設定的子資源：Foundry <strong>帳戶</strong>
及 Foundry **專案。**. 它會告訴 Agent Service 在哪裏儲存及處理代理程式資料：
對話記錄、檔案上載及向量儲存庫。

有兩項規則最為重要：

1. **先設定帳戶，再設定專案.** 除非已存在帳戶層級的能力主機，否則你
   不能建立專案能力主機。
2. **設定不會繼承.** Agent Service 實際讀取的是 <strong>專案</strong> 能力主機，用來
   判斷應使用哪些儲存、/對話及/向量資源。帳戶層級的
   連線 <em>不會</em> 自動由專案使用 — 專案能力主機必須
   明確參照這些連線。

### 標準設定所需的連線

能力主機會參照在 Foundry 帳戶 <strong>或</strong> (專案中建立的連線，/並連接至) 你的 Azure 資源：
。

| 能力主機屬性 | 儲存內容 | 你的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上載 / Blob 儲存體 | Azure Storage Account |
| `vectorStoreConnections` | 用於檢索的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(選用)* | 你自己的模型部署 | Azure OpenAI |

每個連線都必須填寫服務的 `authType`, `category`, `target` (服務 **端點 URL，**, 而非
資源 ID，)並且 `metadata.ResourceId` (完整的 Azure 資源 ID) 亦須填妥，否則 Agent Service
便無法在執行階段解析該資源。

### 設定能力主機 (控制平面)

如要建立新的測試環境，請使用 Microsoft 的 [標準設定 Bicep 範本](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
。它會佈建或連接儲存服務、設定連線及角色指派，
並按所需次序建立能力主機。部署前請先閱讀範本的參數， <strong>並</strong>
選取支援的 `gpt-5.1` 區域模型版本及容量，而不要
直接接受預設模型；亦請檢視選用的遙測資源。即使沒有人呼叫代理程式，這些資源也可能產生費用。請使用
。如有需要，請改用 [私人網絡設定](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
，而非公用網絡範本。

以下 **Azure Resource Manager** 要求只示範兩種能力主機
資源；它們不會 <strong>建立</strong> 後端服務、權限或連線。首先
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

> **請記住的限制:**
> - **每個範圍只可有一個能力主機.** 在相同範圍建立第二個會傳回 `409 Conflict`.
> - **不可更新.** 如要更改設定，你必須 <strong>刪除並重新建立</strong> 能力主機。
> - **刪除會造成破壞.** 刪除能力主機會移除代理程式對其所指向檔案的存取權，
>   以及對話和向量儲存區的存取權。

### 確認是否正常運作

完成設定後，執行測試對話並確認：

- 對話會顯示在 **你的 Azure Cosmos DB**.
- 已上載的檔案會顯示在 **你的 Azure Storage 帳戶**.
- 向量資料會顯示在 **你的 Azure AI Search 索引**.

---

## 6. 記憶與內容管理

「工作階段管理」 (是 Hosted Agent 的功能) 而「執行緒的儲存位置」 (是 Capability Host
相關事項) 結合後，便能為代理程式提供 <strong>記憶</strong>:

- Foundry <strong>對話</strong> 會保存按次序排列的聊天項目。或者，Responses API 可以
  透過以下方式串連呼叫 `previous_response_id`，如 Lesson 4 的冒煙測試所示。這與儲存任意程序狀態或記住所有過往聊天
  並不相同。
- 在 <strong>基本設定</strong>, 中，執行緒/對話狀態會存放在 Microsoft 管理的儲存空間。
- 在 <strong>標準設定</strong>, 中，相同狀態會透過 **你的 Azure Cosmos DB** 儲存至
  `threadStorageConnections` ，讓你擁有持久、可查詢且符合資料主權要求的對話記錄。

Lesson 4 的 **ChatKit 執行緒** 是後端 SQLite 資料庫中的獨立記錄。其
最近項目會在下一次要求時重新播放。Capability Host 並 <strong>不會</strong> 將該
資料庫、追蹤記錄、MCP 流量或外部工具資料移至 Cosmos DB。設計資料保留、存取和刪除政策時，
請另外考慮這些副本。

**長期記憶 (預覽).** 對話會記住一次聊天。如要在不同對話之間記住使用者的資料，
請使用 Foundry 記憶體，詳見
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. 治理與安全檢查清單

將託管代理程式由原型推進至生產環境時，請使用此檢查清單：

- [ ] **記錄代理程式類型和執行階段選擇;** 不要將預覽執行階段（例如
      Microsoft Copilot harness **(預覽)** 在 Foundry 中的版本）用於生產環境。
- [ ] <strong>決定採用基本還是標準設定</strong> 使用 §4 中的問題作決定，並記錄決策。
- [ ] **資料主權:** 如有需要，請設定 Capability Hosts，讓對話記錄
      (Cosmos DB)、檔案 (Storage)及向量 (AI Search) 保留在你的訂用帳戶/區域內。
- [ ] **私人網絡:** 為基本或標準設定選擇受支援的自帶虛擬網絡設定，
      並檢視輸出依賴項，不要假設所有工具流量都會留在
      你的網絡內。
- [ ] **RBAC:** 授予最低權限。建立能力主機需要在 **Foundry 帳戶上** 擁有 Contributor 權限；指派 Azure 資源存取權則需要
      具備 **User Access Administrator 權限**
      或 **Owner 權限**.
- [ ] **託管 MCP 工具治理:** 檢視代理程式可呼叫的每部 MCP 伺服器，並設定
      <strong>核准模式</strong> (見 §8)。切勿向生產代理程式公開未經檢視的外部工具。
- [ ] **可觀測性:** 確認追蹤記錄/遙測已啟用 (Lesson 3) 以便稽核工具呼叫。
- [ ] **成本:** 自帶資源 (Cosmos DB、AI Search、Storage) 會向 <em>你的</em> 訂用帳戶收費——
      請調整其規模並監察。基本設定會將儲存空間整合至受管理服務。

---

## 8. 託管 MCP 工具與核准工作流程

Lesson 4 的 Developer Onboarding Agent 已使用 **託管 MCP 工具** ——即
[Microsoft Learn MCP 伺服器](https://learn.microsoft.com/en-us/training/support/mcp) ——透過以下方式新增：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol（ **模型內容通訊協定 (MCP)** ）是一項開放標準，讓代理程式透過統一介面探索並呼叫
外部工具。 **託管 MCP 工具** 讓 Foundry 代替
代理程式呼叫 MCP 伺服器。生產環境中有兩項重要的治理控制：

- **`approval_mode`** — 控制人類/呼叫者是否必須核准每次工具呼叫。
  - `never_require` 適用於 Microsoft Learn 這類受信任的唯讀伺服器，使用上很方便。
  - 對於可 <strong>寫入</strong> 資料或存取敏感系統的伺服器，請要求核准，確保呼叫在執行前
    經過檢視。這就是你的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> — 只連線至你已檢視並信任的 MCP 伺服器。請將 MCP
  URL 視為其他任何生產環境依賴項。

> **設計練習:** 在紙上將政策改為 `always_require`。你會在哪裏顯示
> 工具名稱和引數、驗證審核者身分，以及將其核准或拒絕結果傳回
> 代理程式？Lesson 4 的純文字 ChatKit 配接器 <strong>並</strong> 未實作這個往返流程；
> 單靠更改旗標並不會建立確認介面。

---

## 驗證內容

於 2026 年 12 月 10 日使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1，在一次性
Microsoft Foundry 專案中使用 Lesson 4 代理程式進行測試。

- **已實際執行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 及 `delete --force`.
- **透過 SDK（而非 CLI）實際執行:** 建立、列出和顯示工作階段。測試機器上的登入延遲令同等的
  及 `azd ai agent sessions create`, `list` 呼叫 `show` 間歇性失敗，因此
  「部署託管代理程式」中的確切命令 [未有](#operate-a-deployed-hosted-agent) 對這三個子命令進行實際驗證
  （它們確實出現在 CLI 說明中）。 (未執行).
- **採用 Capability Hosts 的標準設定:** （第 3 至 5 節）、自帶儲存空間，以及 (治理檢查清單。請將這些章節視為設計指引，並在你的環境中執行命令前，先核對每個命令)是否符合連結的
  Learn 頁面。
  請先檢查再執行。

---

## 實作練習

1. **分類情境.** 針對以下每個情境，決定採用 <em>基本</em> 還是 <em>標準</em> 設定，並說明理由：
   (a) 黑客松示範， (b) 處理個人識別資料（PII）的醫療保健入職助理， (c) 內部
   常見問題解答機械人， (d) 必須將所有資料保留在區域內的銀行代理程式。
2. **列出儲存位置.** 針對 Lesson 4 的代理程式，列出會使用哪個能力主機屬性儲存
   其 (a) 聊天記錄， (b) 已上載的員工檔案， (c) 向量嵌入。
3. **設計核准工作流程.** 為代理程式新增一個假設的「建立 Jira 工單」MCP 工具。
   你 `approval_mode` 會使用甚麼，以及原因是甚麼？
4. **成本取捨.** 用兩三句說明高流量代理程式由基本
   設定轉為標準設定對成本的影響。
5. **分類情境：提示代理程式、提示代理程式 + Copilot harness，或託管代理程式.**
   為以下情境選擇方案： (a) 使用受支援搜尋工具的常見問題解答， (b) 使用技能和殼層命令研究檔案的僅限預覽
   實驗，以及 (c) 具有自訂
   中介軟件、核准和專家交接的生產入職工作流程。解釋由誰負責協調，以及原因；並說明為何
   Microsoft Copilot harness **(預覽)** 在 Foundry 中的版本並非生產環境的選擇。

---

## 資源

- [標準設定 Bicep 範本和先決條件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理程式設定 (內置企業就緒功能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理程式環境 (基本與標準設定)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [將連線新增至你的專案](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 伺服器](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [將 Microsoft Copilot harness 用於提示代理程式 (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行的託管代理程式復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的網絡選項](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在你自己的 AKS 叢集上託管代理程式 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ——請參閱 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [在 Copilot Studio 中升級至 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清理:** 如果你佈建了專用實驗室，請檢視其資源，並在完成後移除實驗室的
資源群組。只刪除代理程式並不會停止自帶
搜尋、資料庫、儲存或監視資源的收費。請勿刪除共用資源。

**上一課:** [Lesson 4 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->