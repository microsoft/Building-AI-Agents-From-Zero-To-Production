# 第 5 課：正式環境託管代理程式 — 儲存、記憶與治理

在 [第 4 課](../lesson-4-agentdeployment/README.md) 中，您已部署 Developer Onboarding
代理程式作為 **Microsoft Foundry Hosted Agent** ，並在其前端配置了 ChatKit。該
課回答了 *"如何交付代理程式?"*. 本課將回答接下來的問題
在企業環境中： **代理程式的資料儲存在哪裏？由誰控制？如何符合合規、
網絡和治理要求?**

本課最重要的概念，是分辨 **Hosted Agent** 與
**Capability Host** 這兩個概念很容易混淆，但解決的是截然不同的
問題。

## 學習目標

完成本課後，您將能夠：

- 解釋 **Hosted Agent** 為您提供甚麼 (由 Microsoft 管理的執行環境) ，以及它 <strong>不</strong>.
- 選擇由誰負責協調流程：提示代理程式、Microsoft Copilot harness **(預覽版)** 在
  Foundry 中，或您的託管代理程式程式碼。
- 解釋 **Capability Host** 是甚麼，以及具體說明何時需要使用。
- 選擇 <strong>基本代理程式設定</strong> (由 Microsoft 管理的儲存空間) 或 <strong>標準代理程式設定</strong>
  (使用自有的 Azure 資源).
- 了解如何持續保存 **對話記錄、檔案上載和向量儲存區** ，以及如何將它們重新導向至您自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
  將它們重新導向至您自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 應用治理控制：資料主權、私人網絡和 **Hosted MCP 工具核准**.

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) — 您已部署託管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具備建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並能在訂用帳戶資源群組中指派角色。/資源群組。
3. **Azure CLI** 已驗證： `az login` (並且 `az account set --subscription <id>` 如果您有
   多個訂用帳戶).
4. 如果您遵循選用的資源佈建程序， **Azure CLI 和 Bicep** 以及所需配額，適用於
   所選的模型、SKU 和區域。本課不需要安裝 Python 套件。

> 本課主要著重概念和控制平面。您可以從頭到尾閱讀，而無須
> 佈建任何資源，然後在準備好設定
> 標準設定時再進行實作練習。

---

## 1. Hosted Agent：Foundry 為您管理的項目

一個 **Hosted Agent** 是其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
。在 Foundry Agent Service 中部署託管代理程式時 (如您在第 4 課所做)，Foundry 會提供：

- <strong>運算</strong> — 執行代理程式程式碼和工具的執行階段。
- <strong>運算規模</strong> — Foundry 管理沙盒配置；第 4 課的 `azure.yaml` 要求
  每個沙盒的 CPU 和記憶體。
- <strong>身分識別</strong> — 代理程式的受控身分識別，讓它無須密碼即可向 Azure 驗證。
- <strong>可觀測性</strong> — 追蹤和遙測 (請參閱第 3 課的可觀測性章節).
- <strong>工作階段管理</strong> — 平台會管理託管工作階段。呼叫端仍須識別
  對話、串接回應，或傳送下一輪所需的歷史記錄。

> **要點:** 您 <strong>不</strong> 需要設定 Capability Host，才能單純 <em>執行</em> Hosted
> Agent。託管代理程式可直接在 Microsoft 管理的基礎架構上運作。

> **託管選項 (預覽版).** Foundry 預設亦會操作運算環境。如果您的
> 機構必須在自己的 Kubernetes 邊界內執行代理程式工作負載，Foundry 可在由您擁有的
> AKS 叢集上託管相同的容器代理程式 **由您擁有的 AKS 叢集**. 這會將叢集操作責任轉移給您
> ，而且功能有所不同。請參閱 [第 8 課](../lesson-8-hosted-agents-on-aks/README.md).

### 操作已部署的託管代理程式

在 <strong>已初始化的部署目錄</strong> 中，查看第 4 課所部署版本及其可呼叫的
端點。 `show` 會回報版本是否處於啟用狀態； `endpoint show` 會回報用戶端如何
連線至該版本。這兩個命令都不會傳送模型請求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

使用 `agent_session_id` 所傳回的 `create` 以進行 `SESSION_ID` 以下操作 (Bash)。此工作階段是
由 VM 隔離的沙盒， <strong>而非</strong> 逐字稿。通常第一次叫用時會為您建立工作階段；
如需在首次請求前暫存檔案，請明確建立工作階段。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 會釋放正在執行的運算資源，並保留一般工作階段的檔案； `delete` 則會永久
移除工作階段及其檔案。兩者都不能取代刪除 Responses 對話。
Foundry 會按 <strong>工作階段</strong>, 而非複本擴展：第 4 課配置的 CPU 和 RAM 會按每個作用中的沙盒計費
包括閒置時間，直至沙盒暫停。選擇部署區域前，請查看 [託管代理程式的區域
可用性和定價](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
。本練習不需要任何預覽版開關。
如要按計時器或事件自動叫用代理程式，請參閱 [第 10 課：例行程序](../lesson-10-routines/README.md) (預覽版).
如需拉取要求評估閘、冒煙測試、分階段部署和升級，請參閱
[第 13 課：代理程式 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent、提示代理程式還是 Copilot harness？

在 [第 1 課](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，您先選擇了代理程式類型，然後才選擇部署細節。
Hosted Agent <strong>所關乎的是</strong> 代理程式的執行位置 *，但*, 類型和執行階段的選擇，也決定了
由誰負責協調流程 **。**. 由 Foundry 託管
不代表 Foundry 會決定您的程式碼控制流程。

| Foundry 中的選項 | 由誰負責協調流程？ | 您需要維護甚麼 | 適用情況 |
|---|---|---|---|
| <strong>提示代理程式</strong> | Foundry 協調已設定的模型和支援的工具 | 已建立版本的定義：模型、指示和工具 | 設定已涵蓋任務需求 |
| **搭配 Microsoft Copilot harness 的提示代理程式 (預覽版)** | Microsoft 操作受管理的循環、工具、技能、沙盒工作區和內置子代理程式委派 | 提示代理程式定義，以及經審核的工具和技能 | 您需要多步驟的工具、技能、檔案或命令操作，但不想操作執行階段 |
| <strong>託管代理程式</strong> | 您負責架構和應用程式控制流程；Foundry 負責託管 | 程式碼、容器、依賴項、中介軟件和復原行為 | 您需要自訂狀態、分支、人工核准、交接或多代理程式協調 |

harness 是 <strong>提示代理程式的執行階段選項</strong>, ，而非另一種代理程式類型。提示代理程式
無論是否使用 harness，均透過 Responses API 叫用。如果
您需要變更架構、依賴項或處理模型，而非設定受管理的
循環，請選擇託管代理程式。託管代理程式的長時間執行復原功能已於
**2026 年 10 月 28 日**; 正式推出；您的應用程式仍須設定檢查點並防止重複操作。
單純保留對話並不會啟用此功能。

> **要點:** Foundry 中的 Microsoft Copilot harness 為 **(預覽版)**. 只能在
> 建立代理程式時選取；不支援切換現有代理程式。不支援自帶模型，且 Microsoft 不建議在正式環境工作負載中使用此預覽執行階段。
> 不支援自帶模型，且 Microsoft 不建議在正式環境工作負載中使用此預覽執行階段。

請將資料決策分開處理。 **Capability Host** 仍會決定 Agent Service 支援的資料儲存位置，
無論您選擇哪種代理程式類型；它們不會選擇協調引擎。
harness 的對話工作區不能取代持久輸出儲存空間，而
Capability Host 也不是重新導向所有沙盒檔案或外部工具資料的開關。
請檢視每項已連線服務的儲存和核准邊界。

Copilot Studio 除了標準 harness，也提供 Microsoft Copilot harness。
其自然語言撰寫功能 **(預覽版)**, 技能、掛鉤、原生 Code Interpreter 和記憶功能
**(預覽版)** 各自具有獨立的支援方式，並按用量以 Copilot Credits 計費。
Studio 的升級功能 **(預覽版)** 會根據標準代理程式建立新的 harness 代理程式，而非
直接切換現有代理程式。
不要將 Foundry 預覽版的限制或計費假設套用至其他平台。

---

## 3. Hosted Agent 與 Capability Host

**Hosted Agent 和 Capability Host 解決的是不同問題.**

**Hosted Agent** 提供由 Microsoft 管理的執行環境，包括運算、擴展、
身分識別、可觀測性和工作階段管理。您 <strong>不</strong> 需要 Capability Host 才能執行
Hosted Agent。

**Capability Host** 只有在您希望 Agent Service 使用 **客戶自有的
資源** 而非由 Microsoft 管理的儲存空間時才需要。如果您接受預設的
Microsoft 管理儲存空間、向量搜尋和對話持續性， **便不需要設定
Capability Host.**

如果您的機構要求 **資料主權、合規控制，或將資料儲存在您自己的
Azure Cosmos DB、Azure Storage Account 和 Azure AI Search 資源中**, ，
則需設定 Capability Host，將 Agent Service 連接至這些資源。
網絡設定請另外選擇：基本或標準設定均支援私人網絡，
但須符合 [網絡要求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

簡而言之：

> 一個 **Hosted Agent** 關乎 <em>代理程式的執行位置</em>. 一個 **Capability Host** 關乎 *代理程式的
> 資料儲存位置*.

| 關注事項 | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| 運算 / 擴展 / 身分識別 | ✅ 已提供 | — |
| 可觀測性 / 追蹤 | ✅ 已提供 | — |
| 對話和執行緒工作階段管理 | ✅ 已提供 | 重新導向 <em>其儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Cosmos DB |
| 已上載檔案的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Storage Account |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure AI Search |
| 執行代理程式是否必需？ | 只有選擇託管代理程式類型時才需要 | ❌ 否 — 選用 |
| 資料主權是否必需？ / 自帶儲存空間？ | ❌ 單靠此項並不足夠 | ✅ 是 |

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

### 適合維持基本設定的情況 (不使用 Capability Host)

- 開發、原型設計和測試。
- 由 Microsoft 管理的儲存空間符合資料處理政策的內部工具。
- 您希望以最少的基礎架構，最快建立可運作的代理程式。

### 需要標準設定的情況 (Capability Host)

- <strong>資料主權</strong> — Agent Service 支援的資料必須保留在您的 Azure 訂用帳戶/區域內。
- <strong>安全控制</strong> — 必須使用您自己的儲存體帳戶、資料庫和搜尋服務。
- <strong>合規</strong> — 您有關於資料儲存位置的監管或組織要求。

單是私人網絡並不要求使用標準設定。基本和標準設定均支援
自帶虛擬網絡；標準設定還會將 Agent Service 支援的資料放在您的資源中。

> **Microsoft 的建議:** 使用 <em>不同的</em> Foundry 帳戶/和專案，分別用於標準設定與
> 基本設定。切換儲存空間時，不會 **遷移
> 現有的代理程式定義、檔案、對話和向量儲存區。** 請勿在正在使用的第 4 課專案中進行試驗。

---

## 5. Capability Host 的運作方式

一個 **Capability Host** 是您設定的子資源，分為 <strong>兩個範圍</strong>: Foundry <strong>帳戶</strong>
和 Foundry <strong>專案</strong>. 它會告知 Agent Service 如何儲存和處理代理程式資料：
對話記錄、檔案上載和向量儲存區。

最重要的是兩項規則：

1. **先設定帳戶，再設定專案.** 除非已有帳戶層級的 capability host，否則
   您無法建立專案 capability host。
2. **設定不會繼承.** Agent Service <strong>實際讀取的</strong> 是專案
   capability host，藉此決定使用哪些儲存、/對話和/向量資源。帳戶層級的
   連線 <em>不會</em> 自動由專案使用 — 專案 capability host 必須
   明確參照這些連線。

### 標準設定所需的連線

Capability Host 會參照 <strong>連線</strong> (這些連線是在您的 Foundry 帳戶/或專案中建立) ，並指向
您的 Azure 資源：

| Capability Host 屬性 | 儲存內容 | 您的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上載 / Blob 儲存體 | Azure Storage Account |
| `vectorStoreConnections` | 用於擷取的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(選用)* | 您自己的模型部署 | Azure OpenAI |

每個連線都必須填入 `authType`, `category`, `target` (服務的 **端點 URL**, 而非
資源 ID)，並填入 `metadata.ResourceId` (完整的 Azure 資源 ID) ，否則 Agent Service
無法在執行階段解析該資源。

### 設定 Capability Host (控制平面)

如要建立新的測試環境，請使用 Microsoft 的 [標準設定 Bicep 範本](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
它會佈建或連接儲存服務、設定連線和角色指派，
並按所需次序建立 Capability Host。部署前請閱讀範本參數， <strong>並先</strong>
選取您所在區域支援的 `gpt-5.1` 模型版本和容量，而非接受預設模型，並檢視選用的遙測資源。即使沒有人叫用代理程式，
這些資源亦可能產生費用。請使用
私人網絡設定 [，而非公用網絡範本（如有此需要）。](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
改用私人網絡設定，而非公用網絡範本。

以下 **Azure Resource Manager** 請求只示範兩個 capability host
資源；它們並 <strong>不會</strong> 建立後端服務、權限或連線。首先
建立 **account** capability host，並等待佈建成功：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然後建立 **project** capability host，並參照你的連線：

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
> - **每個範圍只能有一個 capability host.** 在相同範圍建立第二個會傳回 `409 Conflict`.
> - **不支援更新.** 若要變更設定，你必須 <strong>刪除並重新建立</strong> capability host。
> - **刪除具有破壞性.** 刪除 capability host 會移除代理程式對其所指向檔案的存取權、
>   對話及向量儲存區的存取權。

### 確認運作正常

設定完成後，執行測試對話並確認：

- 對話會顯示在 **你的 Azure Cosmos DB**.
- 已上載的檔案會顯示在 **你的 Azure Storage account**.
- 向量資料會顯示在 **你的 Azure AI Search 索引**.

---

## 6. 記憶體與內容管理

「工作階段管理」 (是 Hosted Agent 功能) 而「執行緒的儲存位置」 (Capability Host
考量) 共同賦予代理程式 **記憶能力：**:

- Foundry <strong>對話</strong> 會保存有序的聊天項目。或者，Responses API 可以
  透過 `previous_response_id`串連呼叫，如 Lesson 4 冒煙測試所示。這並不
  等同於儲存任意程序狀態或記住所有過往聊天。
- 在 <strong>基本設定</strong>, 執行緒/對話狀態會儲存在 Microsoft 管理的儲存空間。
- 在 <strong>標準設定</strong>, 相同狀態會持續儲存至 **你的 Azure Cosmos DB** 透過
  `threadStorageConnections` ——提供持久、可查詢且符合資料主權要求的對話記錄。

Lesson 4 的 **ChatKit 執行緒** 是後端 SQLite 資料庫中的獨立記錄。其
最近項目會在下一個請求中重新載入。Capability Host 不會 <strong>不會</strong> 將該
資料庫、追蹤記錄、MCP 流量或外部工具資料移至 Cosmos DB。設計保留、存取及刪除政策時，請另外考慮這些副本
。

**長期記憶體 (預覽版).** 對話會記住一段聊天。若要記住使用者的資料
並在不同對話之間保留，請使用 Foundry memory store，詳情見
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. 管治與安全檢查清單

將 hosted agent 從原型推廣至正式環境時，請使用此檢查清單：

- [ ] **記錄代理程式類型及執行階段選擇;** 不要將預覽執行階段，例如
      Microsoft Copilot harness **(預覽版)** 用於 Foundry 的版本，部署至正式環境。
- [ ] <strong>決定採用基本或標準設定</strong> 使用 §4 的問題作決定，並記錄此決定。
- [ ] **資料主權:** 如有需要，請設定 Capability Hosts，讓對話記錄
      (Cosmos DB)、檔案 (Storage)和向量 (AI Search) 保留在你的訂用帳戶/區域內。
- [ ] **私人網絡:** 為基本或
      標準設定選擇受支援的自備虛擬網絡組態，並檢視輸出依賴項，不要假設所有工具流量都會留在
      你的網絡內。
- [ ] **RBAC:** 授予最低權限。建立 capability host 需要在 **Contributor** 層級擁有
      Foundry account；將存取權指派至 Azure 資源需要 **User Access Administrator**
      或 **Owner**.
- [ ] **Hosted MCP 工具管治:** 檢視代理程式可呼叫的每部 MCP 伺服器，並設定
      <strong>核准模式</strong> (請參閱 §8)。切勿向正式環境代理程式公開未經檢視的外部工具。
- [ ] **可觀測性:** 確認追蹤/遙測已啟用 (Lesson 3) 以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 由 <em>你的</em> 訂用帳戶付費——
      請調整規模並監察。基本設定會將儲存空間納入受管理服務。

---

## 8. Hosted MCP 工具與核准工作流程

Lesson 4 的 Developer Onboarding Agent 已使用 **Hosted MCP 工具** ——即
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) ——透過以下方式新增：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

此 **Model Context Protocol (MCP)** 是一種開放標準，讓代理程式透過統一介面探索及呼叫
外部工具。 **Hosted MCP 工具** 讓 Foundry 代表
代理程式呼叫 MCP 伺服器。正式環境中有兩項重要的管治措施：

- **`approval_mode`** ——控制是否需要由人工/呼叫者核准每次工具呼叫。
  - `never_require` 適用於 Microsoft Learn 這類可信任的唯讀伺服器。
  - 對於可以 <strong>寫入</strong> 或存取敏感系統的伺服器，請要求核准，確保呼叫在執行前
    經過檢視。這就是你的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> ——只連線至你已檢視並信任的 MCP 伺服器。請將 MCP
  URL 視為任何其他正式環境依賴項。

> **設計練習:** 在紙上將政策變更為 `always_require`。你會在哪裡顯示
> 工具名稱及引數、驗證檢視者身分，以及將其核准或拒絕結果傳回代理程式？
> Lesson 4 的純文字 ChatKit 介面卡並 <strong>不會</strong> 實作該往返流程；
> 單是變更旗標並不會建立確認 UI。

---

## 已驗證項目

於 2026 年 12 月 10 日使用 `azd` 1.40.2 及 `azure.ai.agents` 1.3.1，透過 Lesson 4 代理程式對臨時
Microsoft Foundry 專案進行測試。

- **已實際執行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` 以及 `delete --force`.
- **透過 SDK 而非 CLI 實際執行:** 建立、列出及顯示工作階段。測試機上的登入延遲導致等效的
  呼叫 `azd ai agent sessions create`, `list` 及 `show` 間歇性失敗，因此
  《 [操作已部署的 hosted agent](#operate-a-deployed-hosted-agent) 》中的確切命令未
  對這三個子命令進行實際驗證 (它們確實存在於 CLI 說明中).
- **未執行:** 使用 Capability Hosts 的標準設定 (第 3 至 5 節)、自備儲存空間，以及
  管治檢查清單。請將這些章節視為設計指引，並在你的環境執行前，先對照連結的
  Learn 頁面檢查每個命令。

---

## 實作練習

1. **分類情境.** 對以下每種情況，決定採用 <em>基本</em> 或 <em>標準</em> 設定，並說明理由：
   (a) 黑客松示範、 (b) 處理個人身份資料（PII）的醫療保健入職助理、 (c) 內部
   常見問題機械人、 (d) 必須將所有資料保留在本地區的銀行代理程式。
2. **對應儲存空間.** 對於 Lesson 4 代理程式，列出哪個 capability-host 屬性會儲存其
   ： (a) 聊天記錄、 (b) 已上載的員工檔案、 (c) 向量嵌入。
3. **設計核准工作流程.** 為代理程式新增假設的「建立 Jira 工單」MCP 工具。
   你會 `approval_mode` 使用甚麼，為甚麼？
4. **成本取捨.** 用兩至三句說明高流量代理程式由基本設定
   升級至標準設定的成本影響。
5. **分類情境：prompt agent、prompt agent + Copilot harness，或 hosted agent.**
   為以下情況 (a) 使用支援的搜尋工具的常見問題、 (b) 只限預覽的實驗，透過技能及 shell 命令研究
   檔案，以及 (c) 採用自訂
   中介軟件、核准及專家交接的正式環境入職工作流程。說明由誰負責協調，以及為何
   Microsoft Copilot harness **(預覽版)** 用於 Foundry 的版本並非正式環境選項。

---

## 資源

- [標準設定 Bicep 範本及先決條件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理程式設定 (內建企業就緒能力)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理程式環境 (基本與標準設定)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [將連線新增至你的專案](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的 Prompt agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [將 Microsoft Copilot harness 與 prompt agent 搭配使用 (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及 hosted agent 的復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行 hosted agent 的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的網絡選項](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在你自己的 AKS 叢集上託管代理程式 (預覽版)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ——請參閱 [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [在 Copilot Studio 升級至 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清理:** 如果你佈建了專用實驗室，請檢視其資源，並在完成後移除實驗室
資源群組。只刪除代理程式並不會停止自備的
搜尋、資料庫、儲存或監察資源的收費。請勿刪除共用資源。

**上一課:** [Lesson 4 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->