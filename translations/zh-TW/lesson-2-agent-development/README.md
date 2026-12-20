# 第 2 課：代理程式開發

在第 1 課中，你將入職問題對應到工具。在這裡，你將設定第一個本機代理程式，根據員工名錄驗證答案，並了解協調器如何將要求交給專門代理程式。

## 工具與設定說明

### Microsoft Foundry

範例會在你的 Python 程序中執行，並使用 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 進行模型推論並使用代管工具。開啟其 DevUI 並不會部署代理程式。傳送訊息和儲存檔案可能會產生費用。

### OpenAI 模型

本課程中的代理程式程式碼範例已設定為透過 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

請依照 [設定 Microsoft Foundry 資源](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 來部署 `gpt-5.1` 以供聊天使用。若要處理程式碼相關要求，也請在同一個專案中部署 `gpt-5-codex` 。記下 <strong>部署名稱</strong>, 這些名稱不一定要與模型名稱相同。

### Microsoft Agent Framework

如前所述，我們將使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 來建立及協調 AI 代理程式。

在存放庫根目錄中，使用 **Python 3.12 或更新版本** 建立虛擬環境並啟用它。接著安裝指定版本的課程套件：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 使用 Azure 驗證

代理程式會使用你的 Azure CLI 認證向 Microsoft Foundry 驗證
(`AzureCliCredential`)，因此執行任何範例之前都必須先登入：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

請確認你的帳戶在 Foundry 專案中具有 **Foundry 使用者** 角色，才能建置
和測試代理程式。此角色先前稱為 **Azure AI 使用者**; ；其角色 ID 和核心
權限並未變更。請參閱 [Foundry 角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
如果入口網站在名稱更新期間仍顯示舊名稱。

### 設定 .env 變數

若要執行本課程中的程式碼範例，你需要在此專案的根目錄中建立 `.env` 檔案。 

為了方便起見，你可以複製提供的 `.env.example` 檔案：

```bash
cp .env.example .env
``` 

填入以下部署設定：

| 變數 | 內容 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry <strong>專案</strong> 端點，結尾為 `/api/projects/<project>` | Foundry 入口網站 → 你的專案 → <strong>概觀</strong> → <em>端點</em> |
| `FOUNDRY_MODEL` | 代理程式執行所使用的模型部署名稱 (例如 `gpt-5.1`) | Foundry 入口網站 → **模型 + 端點** |
| `FOUNDRY_CODING_MODEL` | 用於程式碼的部署 (預設為 `gpt-5-codex`) | 同一個專案 → **模型 + 端點** |

### 建立員工向量存放區

員工代理程式、交接工作流程和第 3 課會搜尋存放於
Microsoft Foundry <strong>向量存放區</strong>. 中員工名錄。建立一次，並將顯示的 ID 複製到你的 `.env`
中，作為 `VECTOR_STORE_ID` (。從存放庫根目錄執行，讓它能載入你的 `.env`):

```bash
python setup_vector_store.py
```

。兩個設定入口都會將相同的 [`data/employees.md`](../data/employees.md) 上傳至新的存放區；只執行其中一個即可。如果你使用自己的儲存體帳戶，請確認 [檔案搜尋權限](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)，包括 **儲存體 Blob 資料參與者** 上傳權限。

### 執行範例

每個代理程式都會執行自己的本機 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

開啟 `http://localhost:8090`。如果 DevUI 要求持有人權杖，請貼上終端機中的 **本機 DevUI 權杖** ，而不是 Azure 或 GitHub 認證。試著詢問「誰是 AI Engineering Team 的主管？」並根據 [`data/employees.md`](../data/employees.md)確認答案。使用 Ctrl+C 停止伺服器。第 3 課會重複使用此向量存放區；完成課程後，請從專案中移除該存放區和已上傳的檔案。

## 本課程中的代理程式

每個範例都是使用 Microsoft Agent Framework 建置的獨立代理程式。這些代理程式共同
實作你在 [第 1 課](../lesson-1-agent-design/README.md):

| 範例 | 第 1 課情境 | 使用的工具 | 連接埠 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 情境 1 — 員工搜尋 | Foundry 代管 <strong>檔案搜尋</strong> （使用向量存放區） | 8090 |
| `task-recommendation-agent.py` | 情境 2 — 工作推薦 | **GitHub MCP** 伺服器 (代管 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 情境 3 — 程式碼助理 (研究) | **Microsoft Learn MCP** 伺服器 (代管 MCP 工具) | 8092 |
| `coding-agent.py` | 情境 3 — 程式碼助理 (程式碼) | 直接使用程式碼模型；不使用 Code Interpreter 工具 | 8093 |
| `learning-recommendation-agent.py` | 支援代理程式 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 轉接人員、學習和程式碼相關問題 (不會呼叫 GitHub) | 多代理程式 <strong>交接</strong> 協調 | 8094 |

若要試用交接功能，請啟動 `python lesson-2-agent-development/agent-orchestration.py` 並開啟連接埠 8094。詢問「給我一個使用 HTTP 觸發的 Azure Function 的 Python 範例。」觀察分類代理程式是否先將要求交給學習代理程式查找文件，再交給程式碼代理程式產生程式碼片段。執行前請先檢查產生的程式碼。

> **工作推薦代理程式注意事項.** `task-recommendation-agent.py` 需要一個
> `GITHUB_PERSONAL_ACCESS_TOKEN` 放在你的 `.env` (中，請至
> <https://github.com/settings/personal-access-tokens/new>)建立。它會讀取開發人員最近的
> GitHub 提交記錄，以及你指定之存放庫中的未處理議題。請使用具備唯讀
> 權限的短效 **Contents** 和 **Issues** 權杖，且僅授予所需存放庫的存取權。
> 代理程式會透過 Foundry 將權杖轉送至 GitHub。請勿將權杖貼到 DevUI。

若要將這些程序內代理程式與 Foundry 中具版本管理的資源進行比較，請繼續閱讀 [已儲存提示代理程式和 Microsoft Copilot harness 範例](./saved-agents/README.md)。若要讓使用者透過交談而非輸入文字與代理程式互動，請參閱 [第 11 課：語音代理程式](../lesson-11-voice-agents/README.md).

## 資源

- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配提示代理程式使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與代管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->