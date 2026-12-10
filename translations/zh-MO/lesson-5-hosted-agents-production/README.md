# 第 5 課：正式環境託管代理程式 — 儲存、記憶與治理

在 [第 4 課](../lesson-4-agentdeployment/README.md) 中，您部署了開發人員入門
代理程式作為 **Microsoft Foundry 託管代理程式** ，並在其前端加入 ChatKit 前端。該
課 *"我如何推出代理程式?"*. 本課將回答接下來的問題
在企業環境中： **我的代理程式資料儲存在哪裏？由誰控制？如何符合合規、
網絡和治理要求?**

本課最重要的概念，是理解以下兩者的分別： <strong>託管代理程式</strong> 與
<strong>能力主機</strong> ——這兩個概念容易混淆，但解決的是截然不同的
問題。

## 學習目標

完成本課後，您將能夠：

- 解釋 <strong>託管代理程式</strong> 為您提供甚麼 (Microsoft 管理的執行環境) 以及它 <strong>不</strong>.
- 解釋 <strong>能力主機</strong> 是甚麼，以及確切何時需要使用它。
- 在以下選項之間作出選擇： <strong>基本代理程式設定</strong> (Microsoft 管理的儲存空間) 與 <strong>標準代理程式設定</strong>
  (使用您自己的 Azure 資源).
- 了解 **對話記錄、檔案上載及向量儲存區** 如何持續儲存，以及如何
  將它們重新導向至您自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 套用治理控制：資料主權、私人網絡，以及 **託管 MCP 工具核准**.

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) ——您已部署託管代理程式。
2. 一個 **Microsoft Foundry** 專案，以及具備建立資源權限的 Azure 帳戶
   (Cosmos DB、Storage、Azure AI Search) ，並可在訂用帳戶/資源群組中指派角色。
3. **Azure CLI** 已驗證： `az login` (並且 `az account set --subscription <id>` 如果您有
   多個訂用帳戶).
4. **Azure Developer CLI** (`azd`) 已安裝——標準設定佈建流程會用到。
5. **Python 3.12+** 並已安裝課程所需的相依項目 (`pip install -r ../requirements.txt`).
6. 目前仍受支援的模型部署 (例如 `gpt-5.1`)。避免使用已淘汰的 GPT-4o / GPT-4.1。

> 本課主要講解概念和控制平面。您可以從頭到尾閱讀，而毋須
> 佈建任何資源；準備好設定
> 標準設定

---

## 1. 託管代理程式：Foundry 為您管理的內容

一個 <strong>託管代理程式</strong> 是指其 <em>執行環境</em> 完全由 Microsoft 管理的代理程式
。Foundry Agent Service。部署託管代理程式時 (如您在第 4 課所做)，Foundry 會提供：

- <strong>運算</strong> ——執行代理程式程式碼和工具的執行階段。
- <strong>擴縮</strong> ——複本會隨負載增加或減少 (請參閱 `agent.yaml` `scale` 第 4 課).
- <strong>身分識別</strong> ——為代理程式提供受控識別，讓它無須密碼即可向 Azure 驗證。
- <strong>可觀測性</strong> ——追蹤和遙測 (請參閱第 3 課的可觀測性一節).
- <strong>工作階段管理</strong> ——執行緒/對話，讓多輪聊天能「記住」先前的對話輪次。

> **重點:** 您 <strong>不</strong> 需要設定能力主機，才能 <em>執行</em> 託管
> 代理程式。託管代理程式可直接在 Microsoft 管理的基礎架構上運作。

---

## 2. 託管代理程式與能力主機

**託管代理程式和能力主機解決的是不同問題.**

<strong>託管代理程式</strong> 提供 Microsoft 管理的執行環境，包括運算、擴縮、
身分識別、可觀測性和工作階段管理。您 <strong>不</strong> 需要能力主機即可執行
託管代理程式。

<strong>能力主機</strong> 只有在您希望 Agent Service 使用 **客戶自有
資源** 而非 Microsoft 管理的儲存空間時，才需要使用。如果您滿意預設的
Microsoft 管理的儲存空間、向量搜尋和對話持續儲存方式， **則無須設定能力主機
。.**

如果貴機構要求 **資料主權、私人網絡、合規控制，或
將資料儲存在您自己的 Azure Cosmos DB、Azure Storage 帳戶和 Azure AI Search 資源中**, ，那麼
您需要設定能力主機，將 Agent Service 連接至這些資源。

簡而言之：

> 「 <strong>託管代理程式</strong> 」關乎 <em>代理程式在哪裏執行</em>. 。「 <strong>能力主機</strong> 」關乎 *代理程式的
> 資料儲存在哪裏*.

| 考量事項 | 託管代理程式 | 能力主機 |
|---------|--------------|-----------------|
| 運算 / 擴縮 / 身分識別 | ✅ 提供 | — |
| 可觀測性 / 追蹤 | ✅ 提供 | — |
| 對話與執行緒工作階段管理 | ✅ 提供 | 重新導向 <em>資料的儲存位置</em> |
| 對話記錄的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Cosmos DB |
| 上載檔案的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure Storage 帳戶 |
| 向量嵌入的儲存位置 | 預設由 Microsoft 管理 | 您的 Azure AI Search |
| 執行代理程式是否必須具備？ | ✅ 是 (它 <em>是</em> 代理程式主機) | ❌ 否——可選 |
| 資料主權是否必須具備？ / 使用自有儲存空間？ | ❌ 單靠此項並不足夠 | ✅ 是 |

---

## 3. 基本與標準代理程式設定

Foundry 將兩種資料設定稱為 <strong>基本</strong> 和 <strong>標準</strong> 代理程式設定。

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

### 適合繼續使用基本設定的情況 (無須能力主機)

- 開發、原型製作和測試。
- Microsoft 管理的儲存空間符合您的資料處理政策的內部工具。
- 您希望以最快捷的方式建立可運作的代理程式，並盡量減少基礎架構。

### 需要標準設定的情況 (能力主機)

- <strong>資料主權</strong> ——所有代理程式資料都必須保留在您的 Azure 訂用帳戶/區域內。
- <strong>安全控制</strong> ——您必須使用自己的儲存帳戶、資料庫和搜尋服務。
- <strong>合規</strong> ——您有關於資料儲存位置的監管或機構要求。
- <strong>私人網絡</strong> ——流量必須留在您的虛擬網絡內 (自備虛擬網絡).

> **Microsoft 的建議:** 使用 <em>不同的</em> Foundry 帳戶/和專案，分別用於標準及
> 基本設定。避免在同一 Foundry 帳戶中混用不同設定類型。

---

## 4. 能力主機的運作方式

能力主機 <strong>能力主機</strong> 是您在以下兩個範圍設定的子資源： <strong>兩個範圍</strong>: Foundry <strong>帳戶</strong>
以及 Foundry <strong>專案</strong>. 它會告訴 Agent Service 在哪裏儲存及處理代理程式資料：
對話記錄、檔案上載及向量儲存區。

有兩項最重要的規則：

1. **先設定帳戶，再設定專案.** 除非已存在
   帳戶層級能力主機，否則您無法建立專案能力主機。
2. **設定不會繼承.** Agent Service 實際讀取的是 <strong>專案</strong> 能力主機，用以決定要使用哪些儲存、
   對話/和/向量資源。帳戶層級的
   連線 <em>不會</em> 自動供專案使用——專案能力主機必須
   明確參照這些連線。

### 標準設定所需的連線

能力主機會參照 **您 Foundry 帳戶** (或/專案中建立的連線，) 這些連線會指向
您的 Azure 資源：

| 能力主機屬性 | 儲存內容 | 您的 Azure 資源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理程式定義及對話記錄 | Azure Cosmos DB |
| `storageConnections` | 檔案上載 / Blob 儲存體 | Azure Storage 帳戶 |
| `vectorStoreConnections` | 用於檢索的向量嵌入/搜尋 | Azure AI Search |
| `aiServicesConnections` *(可選)* | 您自己的模型部署 | Azure OpenAI |

每個連線都必須填寫 `authType`, `category`, `target` (服務的 **端點 URL**, 而非
資源 ID)；並且 `metadata.ResourceId` (必須填寫完整的 Azure 資源 ID) ，否則 Agent Service
在執行階段無法解析該資源。

### 設定能力主機 (控制平面)

目前透過以下方式管理能力主機： **Azure Resource Manager REST API** (目前尚無
用於管理能力主機的 SDK)。首先建立 <strong>帳戶</strong> 能力主機：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然後建立 <strong>專案</strong> 能力主機，並參照您的連線：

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
> - **每個範圍只能有一個能力主機.** 在相同範圍建立第二個能力主機會傳回錯誤 `409 Conflict`.
> - **無法更新.** 如要更改設定，您必須 <strong>刪除並重新建立</strong> 能力主機。
> - **刪除具有破壞性.** 刪除能力主機會移除代理程式對其所指向的檔案、
>   對話和向量儲存區的存取權。

### 驗證是否運作正常

完成設定後，執行測試對話並確認：

- 對話會出現在 **您的 Azure Cosmos DB**.
- 上載的檔案會出現在 **您的 Azure Storage 帳戶**.
- 向量資料會出現在 **您的 Azure AI Search 索引**.

---

## 5. 記憶與內容管理

「工作階段管理」 (是託管代理程式的功能) 而「執行緒的儲存位置」則是 (能力主機
要處理的範疇) 兩者結合後，便能為代理程式提供 <strong>記憶</strong>:

- 一個 <strong>執行緒</strong> (對話) 會保存聊天中按順序排列的對話輪次。Responses API 會透過執行緒將呼叫串連
  起來 `previous_response_id` (您已在第 4 課的冒煙測試中看過這種情況).
- 使用 <strong>基本設定</strong>, 時，執行緒/的對話狀態會儲存在 Microsoft 管理的儲存空間。
- 使用 <strong>標準設定</strong>, 時，同一狀態會持續儲存至 **您的 Azure Cosmos DB** ，透過
  `threadStorageConnections` ——讓您擁有耐久、可查詢且具主權的對話記錄。

這就是「代理程式在工作階段內記住內容」與企業
系統的分別；後者會在您自己的合規範圍內保留每段對話。

---

## 6. 治理與安全檢查清單

將託管代理程式從原型提升至正式環境時，請使用此檢查清單：

- [ ] <strong>決定使用基本還是標準設定</strong> 根據 §3 的問題作出決定，並記錄結果。
- [ ] **資料主權:** 如有需要，設定能力主機，確保對話記錄
      (Cosmos DB)、檔案 (Storage)和向量資料 (AI Search) 都留在您的訂用帳戶/區域內。
- [ ] **私人網絡:** 使用標準設定時，透過自備虛擬網絡限制流量
      ，確保資料不會離開您的網絡 (有助防止資料外洩).
- [ ] **RBAC:** 授予最低權限。建立能力主機需要 <strong>參與者</strong> 角色；對您的 Azure 資源指派存取權則需要
      Foundry 帳戶上的 <strong>使用者存取管理員</strong>
      或 <strong>擁有者</strong>.
- [ ] **託管 MCP 工具治理:** 檢查代理程式可呼叫的每個 MCP 伺服器，並設定
      <strong>核准模式</strong> (請參閱 §7)。切勿讓未經審查的外部工具供正式環境代理程式使用。
- [ ] **可觀測性:** 確認追蹤/和遙測已啟用 (第 3 課) ，以便稽核工具呼叫。
- [ ] **成本:** 自備資源 (Cosmos DB、AI Search、Storage) 的費用會計入 <em>您的</em> 訂用帳戶——
      請調整容量並監察用量。基本設定會將儲存空間整合至受控服務中。

---

## 7. 託管 MCP 工具與核准工作流程

第 4 課中的開發人員入門代理程式已使用 **託管 MCP 工具** ——即
[Microsoft Learn MCP 伺服器](https://learn.microsoft.com/api/mcp) ——透過以下方式新增：

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

「 **模型上下文協定 (MCP)** 」是一種開放標準，讓代理程式能夠探索並呼叫
透過統一介面提供的外部工具。 **託管 MCP 工具** 可讓 Foundry 代表
代理程式呼叫 MCP 伺服器。正式環境中有兩項重要的治理控制：

- **`approval_mode`** ——控制是否需要由真人/呼叫者核准每次工具呼叫。
  - `never_require` 對於 Microsoft Learn 這類可信任的唯讀伺服器，使用起來很方便。
  - 對於能夠 <strong>寫入資料</strong> 或存取敏感系統的伺服器，請要求核准，確保每次呼叫都會
    在執行前接受審查。這就是您的 <strong>核准工作流程</strong>.
- <strong>伺服器允許清單</strong> ——只連接您已審查並信任的 MCP 伺服器。請將 MCP
  URL 視為任何其他正式環境相依項目。

> **試試看:** 變更第 4 課代理程式的 `approval_mode` 設定以要求核准，然後重新部署，並
> 觀察工具呼叫如何在執行前暫停，等待確認。

---

## 動手練習

1. **為情境分類.** 對於以下各項，判斷應使用 <em>基本</em> 還是 <em>標準</em> 設定，並說明理由：
   (a：) 黑客松示範， (b：) 處理個人身份資料的醫療保健入門助理， (c：) 內部
   常見問題機器人， (d：) 必須將所有資料留在指定區域內的銀行代理程式。
2. **對應儲存方式.** 對於第 4 課的代理程式，列出哪個能力主機屬性會儲存其
   以下內容： (a：) 聊天記錄， (b：) 上載的員工檔案， (c：) 向量嵌入。
3. **設計核准工作流程.** 為代理程式加入假設的「建立 Jira 票證」MCP 工具。
   您會 `approval_mode` 使用甚麼設定？為甚麼？
4. **成本取捨.** 用兩三句說明，對於流量大的代理程式，從基本設定改為
   標準設定會如何影響成本。

---

## 資源

- [能力主機 — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [標準代理程式設定 (內置企業就緒功能)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用您自己的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [設定你的代理程式環境（基本與標準）](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [為 Foundry Agent Service 設定私人網絡](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [為你的專案新增連線](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 伺服器](https://learn.microsoft.com/training/support/mcp)
- [模型內容通訊協定](https://modelcontextprotocol.io/)

---

**上一課：** [第 4 課 — 代理程式部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一課：** [第 6 課 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->