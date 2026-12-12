# 課程 2：代理程式開發

在課程 1 中，你將入職問題對應至工具。在這裏，你會設定首個本機代理程式，根據員工目錄核實答案，並了解協調器如何將要求交給專門代理程式處理。

## 工具及設定指示

### Microsoft Foundry

範例會在你的 Python 程序中執行，並使用 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 進行模型推論及使用託管工具。開啟其 DevUI 並不會部署代理程式。傳送訊息及儲存檔案可能會產生費用。

### OpenAI 模型

本課程中的代理程式程式碼範例已設定為透過 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

請按照 [設定 Microsoft Foundry 資源](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 來部署 `gpt-5.1` 以供聊天使用。若要處理程式編寫要求，亦請在同一個專案中部署 `gpt-5-codex` 。記下 <strong>部署名稱</strong>, 部署名稱毋須與模型名稱相同。

### Microsoft Agent Framework

如前所述，我們會使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 來建立及協調 AI 代理程式。

在儲存庫根目錄中建立虛擬環境，並使用 **Python 3.12 或更新版本** ，然後啟用環境。接着安裝課程指定版本的套件：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 使用 Azure 驗證

代理程式會使用你的 Azure CLI 認證向 Microsoft Foundry 驗證
(`AzureCliCredential`)，因此執行任何範例前都必須先登入：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

確保你的帳戶在 Foundry 專案中具有 **Foundry User** 角色，讓它可以建置
及測試代理程式。此角色以前稱為 **Azure AI User**; ，其角色 ID 及核心
權限維持不變。請參閱 [Foundry 角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
，如果入口網站在名稱更改逐步推出期間仍顯示舊名稱。

### 設定 .env 變數

若要執行本課程的程式碼範例，你需要在此專案的根目錄中建立一個 `.env` 檔案 

。為方便起見，你可以複製提供的 `.env.example` 檔案：

```bash
cp .env.example .env
``` 

填寫以下部署設定：

| 變數 | 內容 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry <strong>專案</strong> 端點（結尾為 `/api/projects/<project>` | Foundry 入口網站 → 你的專案 → <strong>概觀</strong> → <em>端點</em> |
| `FOUNDRY_MODEL` | 代理程式執行所用的模型部署名稱 (例如 `gpt-5.1`) | Foundry 入口網站 → **模型 + 端點** |
| `FOUNDRY_CODING_MODEL` | 用於程式編寫的部署 (預設為 `gpt-5-codex`) | 同一個專案 → **模型 + 端點** |

### 建立員工向量儲存區

員工代理程式、交接工作流程及課程 3，均會搜尋儲存在
Microsoft Foundry <strong>向量儲存區</strong>. 中的員工目錄。只需建立一次，並將顯示的 ID 複製到你的 `.env`
作為 `VECTOR_STORE_ID` (，請從儲存庫根目錄執行，讓它能載入你的 `.env`):

```bash
python setup_vector_store.py
```

兩個設定入口都會將相同的 [`data/employees.md`](../data/employees.md) 上載至新的儲存區；只執行其中一個即可。如果你使用自己的儲存體帳戶，請檢查 [檔案搜尋權限](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)，包括 **Storage Blob Data Contributor** 上載所需的權限。

### 執行範例

每個代理程式都會執行自己的本機 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

開啟 `http://localhost:8090`。如果 DevUI 要求持有人權杖，請貼上終端機中的 **本機 DevUI 權杖** ，而非 Azure 或 GitHub 認證。試問「誰管理 AI Engineering Team？」並根據 [`data/employees.md`](../data/employees.md)核對答案。使用 Ctrl+C 停止伺服器。課程 3 會重用此向量儲存區；完成課程後，請從專案中移除該儲存區及上載的檔案。

## 本課程中的代理程式

每個範例都是使用 Microsoft Agent Framework 建立的獨立代理程式。它們合力
實現你在 [課程 1](../lesson-1-agent-design/README.md):

| 範例 | 課程 1 情境 | 所用工具 | 連接埠 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 情境 1 — 搜尋員工 | Foundry 託管 <strong>檔案搜尋</strong> （透過向量儲存區） | 8090 |
| `task-recommendation-agent.py` | 情境 2 — 任務建議 | **GitHub MCP** 伺服器 (託管 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 情境 3 — 程式碼助理 (研究) | **Microsoft Learn MCP** 伺服器 (託管 MCP 工具) | 8092 |
| `coding-agent.py` | 情境 3 — 程式碼助理 (程式碼) | 直接使用程式編寫模型；不使用 Code Interpreter 工具 | 8093 |
| `learning-recommendation-agent.py` | 支援代理程式 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 處理人物、學習及程式編寫問題 (不會呼叫 GitHub) | 多代理程式 <strong>交接</strong> 協調 | 8094 |

若要試用交接功能，請啟動 `python lesson-2-agent-development/agent-orchestration.py` 並開啟連接埠 8094。試問「請提供一個以 HTTP 觸發的 Azure Function 的 Python 範例。」留意分流代理程式會先將要求交給學習代理程式查找文件，然後再交給程式編寫代理程式產生程式碼片段。自行執行程式碼前，請先檢查產生的程式碼。

> **關於任務建議代理程式的注意事項.** `task-recommendation-agent.py` 需要一個
> `GITHUB_PERSONAL_ACCESS_TOKEN` 在你的 `.env` (請在
> <https://github.com/settings/personal-access-tokens/new>)建立。它會讀取你指定的儲存庫中開發人員近期的
> GitHub 提交記錄及未結問題。請使用具備唯讀
> 權限的短效 **Contents** 及 **Issues** 權限，並只授予所需儲存庫的存取權。
> 代理程式會透過 Foundry 將權杖轉交 GitHub。請勿將權杖貼到 DevUI。

若要將這些程序內代理程式與 Foundry 中具版本管理的資源作比較，請繼續了解 [已儲存提示代理程式及 Microsoft Copilot harness 範例](./saved-agents/README.md)。若要讓使用者以交談方式使用代理程式，而非輸入文字，請參閱 [課程 11：語音代理程式](../lesson-11-voice-agents/README.md).

## 資源

- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->