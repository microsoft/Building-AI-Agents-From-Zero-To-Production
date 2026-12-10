# 第 5 課：生產環境託管代理 — 儲存、記憶與治理

在 [第 4 課](../lesson-4-agentdeployment/README.md) 中，你部署了 Developer Onboarding
Agent，作為 **Microsoft Foundry 託管代理** ，並為它加上 ChatKit 前端。該
課解答了 *"如何部署代理?"*. 本課則解答企業接下來面對的問題
： **代理的資料儲存在哪裏？由誰控制？如何符合合規、
網絡及治理要求?**

本課最重要的概念是區分 <strong>託管代理</strong> 與
**Capability Host** — 這兩個概念容易混淆，但解決的
問題截然不同。

## 學習目標

完成本課後，你將能夠：

- 解釋 <strong>託管代理</strong> 提供甚麼 (Microsoft 管理的執行環境) 以及它 <strong>不提供甚麼</strong>.
- 解釋 **Capability Host** 是甚麼，以及甚麼時候確實需要它。
- 在 <strong>基本代理設定</strong> (Microsoft 管理的儲存空間) 和 <strong>標準代理設定</strong>
  (自備 Azure 資源).
- 了解 **對話記錄、上載檔案和向量儲存** 如何持久儲存，以及如何
  將它們重新導向至你自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 套用治理控制：資料主權、私人網絡和 **託管 MCP 工具審批**.

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) — 已部署託管代理。
2. 一個 **Microsoft Foundry** 專案，以及有權建立資源
   (Cosmos DB、Storage、Azure AI Search) 並在訂用帳戶/資源群組中指派角色的 Azure 帳戶。
3. **Azure CLI** 已通過驗證： `az login` (及 `az account set --subscription <id>` 如果你有
   多個訂用帳戶).
4. **Azure Developer CLI** (`azd`) 已安裝 — 用於標準設定的資源佈建流程。
5. **Python 3.12+** 及已安裝的課程相依套件 (`pip install -r ../requirements.txt`).
6. 目前可用、尚未淘汰的模型部署 (例如 `gpt-5.1`)。避免使用已淘汰的 GPT-4o / GPT-4.1。

> 本課主要講解概念和控制平面。你可以先完整閱讀，
> 毋須佈建任何資源，待準備好設定
> 標準設定時再進行實作練習。

---

## 1. 託管代理：Foundry 為你管理甚麼

一個 <strong>託管代理</strong> 是指其 <em>執行環境</em> 完全由 Microsoft
Foundry Agent Service 管理的代理。當你部署託管代理 (如你在第 4 課所做)時，Foundry 會提供：

- <strong>運算</strong> — 執行代理程式碼和工具的運行環境。
- <strong>擴展</strong> — 複本會隨負載增加或減少 (參閱 `agent.yaml` `scale` 第 4 課).
- <strong>身分</strong> — 代理的受控身分，讓它毋須使用密鑰即可向 Azure 驗證。
- <strong>可觀察性</strong> — 追蹤和遙測 (參閱第 3 課的可觀察性章節).
- <strong>工作階段管理</strong> — 執行緒/對話，讓多輪聊天「記住」先前的對話回合。

> **重點:** 你 <strong>不需要</strong> 設定 Capability Host 便可 <em>執行</em> 託管
> 代理。託管代理可直接在 Microsoft 管理的基礎架構上運作。

---

## 2. 託管代理與 Capability Host

**託管代理和 Capability Host 解決不同的問題.**

<strong>託管代理</strong> 提供 Microsoft 管理的執行環境，包括運算、擴展、
身分、可觀察性及工作階段管理。你 <strong>不需要</strong> 使用 Capability Host 便可執行
託管代理。

**Capability Host** 只在你希望 Agent Service 使用 **客戶擁有的
資源** 而非 Microsoft 管理的儲存空間時才需要。如果你滿意預設的
Microsoft 管理的儲存空間、向量搜尋和對話持久儲存， **便無需
設定 Capability Host.**

如果你的機構要求 **資料主權、私人網絡、合規控制，或
將資料儲存在你自己的 Azure Cosmos DB、Azure Storage Account 和 Azure AI Search 資源中**, ，那麼
你便要設定 Capability Host，將 Agent Service 連接至這些資源。

一句概括：

> 一個 <strong>託管代理</strong> 關乎 <em>代理在哪裏執行</em>. 一個 **Capability Host** 關乎 *代理的資料
> 儲存在哪裏*.

| 範疇 | 託管代理 | Capability Host |
|---------|--------------|-----------------|
| 運算 / 擴展 / 身分 | ✅ 已提供 | — |
| 可觀察性 / 追蹤 | ✅ 已提供 | — |
| 對話及執行緒工作階段管理 | ✅ 已提供 | 重新導向 <em>儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 上載檔案的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure Storage Account |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 你的 Azure AI Search |
| 執行代理時必需？ | ✅ 是 (它 <em>就是</em> 代理主機) | ❌ 否 — 可選 |
| 資料主權 / 自備儲存空間所必需？ | ❌ 單靠它不足夠 | ✅ 是 |

---

## 3. 基本與標準代理設定

Foundry 將兩種資料設定稱為 <strong>基本</strong> 和 <strong>標準</strong> 代理設定。

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### 甚麼時候繼續使用基本設定 (沒有 Capability Host)

- 開發、原型製作及測試。
- Microsoft 管理的儲存空間符合你的資料處理政策的內部工具。
- 你希望以最少基礎架構，最快建立可運作的代理。

### 甚麼時候需要標準設定 (Capability Host)

- <strong>資料主權</strong> — 所有代理資料必須保留在你的 Azure 訂用帳戶/區域內。
- <strong>安全控制</strong> — 你必須使用自己的儲存體帳戶、資料庫和搜尋服務。
- <strong>合規</strong> — 你須遵守有關資料儲存位置的法規或機構要求。
- <strong>私人網絡</strong> — 流量必須保留在你的虛擬網絡內 (自備虛擬網絡).

> **Microsoft 的建議:** 標準和 <em>基本設定</em> 應使用獨立的 Foundry 帳戶/專案。避免
> 在同一個 Foundry 帳戶內混用不同設定類型。

---

## 4. Capability Host 如何運作

一個 **Capability Host** 是你在 <strong>兩個範圍</strong>: 設定的子資源：Foundry <strong>帳戶</strong>
和 Foundry <strong>專案</strong>. 。它會告訴 Agent Service 在哪裏儲存和處理代理資料：
對話記錄、上載檔案和向量儲存。

最重要的兩項規則：

1. **先設帳戶，再設專案.** 除非已有
   帳戶層級的 Capability Host，否則無法建立專案 Capability Host。
2. **設定不會繼承.** Agent Service <strong>實際讀取的是專案</strong> 的 Capability Host，
   以決定使用哪些儲存/對話/向量資源。帳戶層級的
   連線 <em>不會</em> 自動供專案使用 — 專案 Capability Host 必須
   明確參照這些連線。

### 標準設定需要的連線

Capability Host 會參照 <strong>連線</strong> (在你的 Foundry 帳戶/專案中建立) ，這些連線指向
你的 Azure 資源：

| Capability Host 屬性 | 儲存內容 | 你的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 上載檔案 / Blob 儲存 | Azure Storage Account |
| `vectorStoreConnections` | 用於擷取/搜尋的向量嵌入 | Azure AI Search |
| `aiServicesConnections` *(可選)* | 你自己的模型部署 | Azure OpenAI |

每個連線都必須填寫 `authType`, `category`, `target` (服務的 **端點 URL**, 而非
資源 ID)，以及 `metadata.ResourceId` (完整的 Azure 資源 ID) ，否則 Agent Service
無法在運行時解析該資源。

### 設定 Capability Host (控制平面)

目前須透過 **Azure Resource Manager REST API** (管理 Capability Host，目前尚無
用於管理 Capability Host 的 SDK)。首先建立 <strong>帳戶</strong> Capability Host：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然後建立 <strong>專案</strong> Capability Host，並在其中參照你的連線：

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

> **須記住的限制:**
> - **每個範圍只可有一個 Capability Host.** 在同一範圍建立第二個會傳回 `409 Conflict`.
> - **不可更新.** 要更改設定，必須 <strong>刪除並重新建立</strong> Capability Host。
> - **刪除具有破壞性.** 刪除 Capability Host 會令代理無法存取它所指向的檔案、
>   對話及向量儲存。

### 驗證是否運作

完成設定後，進行一次測試對話，確認：

- 對話出現在 **你的 Azure Cosmos DB**.
- 上載檔案出現在 **你的 Azure Storage 帳戶**.
- 向量資料出現在 **你的 Azure AI Search 索引**.

---

## 5. 記憶與上下文管理

「工作階段管理」 (託管代理功能) 與「執行緒的儲存位置」 (Capability Host
的範疇) 結合起來，為你的代理提供 <strong>記憶</strong>:

- 一個 <strong>執行緒</strong> (對話) 按次序保存聊天的各個回合。Responses API 透過
  將呼叫串連起來 `previous_response_id` (你在第 4 課的冒煙測試中見過).
- 使用 <strong>基本設定</strong>, 時，執行緒/對話狀態會儲存在 Microsoft 管理的儲存空間。
- 使用 <strong>標準設定</strong>, 時，相同的狀態會透過 **你的 Azure Cosmos DB** 持久儲存，所用的是
  `threadStorageConnections` — 讓你擁有持久、可查詢且符合資料主權要求的對話記錄。

這就是只能「在工作階段內記住」的代理，與每段對話均保留在你自己的合規範圍內的企業
系統之間的分別。

---

## 6. 治理與安全檢查清單

將託管代理從原型提升至生產環境時，請使用此檢查清單：

- [ ] <strong>決定使用基本還是標準設定</strong> 根據第 3 節的問題作決定，並記錄決定。
- [ ] **資料主權:** 如有需要，設定 Capability Host，讓對話記錄
      (Cosmos DB)、檔案 (Storage)及向量 (AI Search) 保留在你的訂用帳戶/區域內。
- [ ] **私人網絡:** 對於標準設定，使用自備虛擬
      網絡限制流量，確保資料不會離開你的網絡 (有助防止資料外洩).
- [ ] **RBAC:** 授予最低權限。建立 Capability Host 需要 **Contributor** 角色，作用範圍為
      Foundry 帳戶；指派 Azure 資源的存取權則需要 **User Access Administrator**
      或 **Owner**.
- [ ] **託管 MCP 工具治理:** 審查代理可呼叫的每個 MCP 伺服器，並設定
      <strong>審批模式</strong> (參閱第 7 節)。切勿讓生產環境代理使用未經審查的外部工具。
- [ ] **可觀察性:** 確認已啟用追蹤/遙測 (第 3 課) 以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 的費用會計入 <em>你的</em> 訂用帳戶 —
      請調整其規模並加以監察。基本設定則將儲存成本納入受控服務。

---

## 7. 託管 MCP 工具與審批工作流程

第 4 課的 Developer Onboarding Agent 已使用一個 **託管 MCP 工具** —
[Microsoft Learn MCP server](https://learn.microsoft.com/api/mcp) — 新增方式如下：

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

這個 **Model Context Protocol (MCP)** 是一項開放標準，讓代理透過統一介面探索和呼叫
外部工具。 **託管 MCP 工具** 讓 Foundry 代表
代理呼叫 MCP 伺服器。生產環境中有兩項重要的治理控制：

- **`approval_mode`** — 控制是否需要人員/呼叫者批准每次工具呼叫。
  - `never_require` 對 Microsoft Learn 等可信的唯讀伺服器而言，這個設定很方便。
  - 對於可以 <strong>寫入</strong> 或存取敏感系統的伺服器，應要求審批，使呼叫在
    執行前獲得審查。這就是你的 <strong>審批工作流程</strong>.
- <strong>伺服器允許清單</strong> — 只連接你已審查並信任的 MCP 伺服器。應像對待其他生產環境相依項目一樣，
  看待 MCP URL。

> **試一試:** 更改第 4 課代理的 `approval_mode` ，使其要求審批，然後重新部署，
> 觀察工具呼叫現在如何在執行前暫停並等待確認。

---

## 實作練習

1. **為情境分類.** 就以下每個情境，決定使用 <em>基本</em> 還是 <em>標準</em> 設定，並說明理由：
   (a) 黑客松示範， (b) 處理個人身分資料的醫療入職助理， (c) 內部
   常見問題機械人， (d) 必須將所有資料保留在區域內的銀行代理。
2. **對應儲存位置.** 就第 4 課的代理，列出哪個 Capability Host 屬性會儲存
   它的 (a) 聊天記錄， (b) 上載的員工檔案， (c) 向量嵌入。
3. **設計審批工作流程.** 為代理加入一個假設的「建立 Jira 工單」MCP 工具。
   你會使用甚麼 `approval_mode` ，為甚麼？
4. **成本取捨.** 用兩三句話說明高流量代理由基本設定
   轉為標準設定對成本的影響。

---

## 資源

- [Capability Host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理設定 (內建企業就緒能力)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定代理程式環境（基本版與標準版）](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [將連線新增至你的專案](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 伺服器](https://learn.microsoft.com/training/support/mcp)
- [模型內容通訊協定](https://modelcontextprotocol.io/)

---

**上一課：** [第 4 課 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課：** [第 6 課 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->