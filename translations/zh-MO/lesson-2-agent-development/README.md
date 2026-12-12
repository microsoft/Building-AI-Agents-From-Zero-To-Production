# 第 2 課：智能代理開發

在第 1 課中，您將入職問題對應至工具。在本課中，您會設定首個本機智能代理，根據員工目錄核實答案，並了解協調器如何將請求交給專門智能代理。

## 工具和設定指示

### Microsoft Foundry

範例會在您的 Python 程序中執行，並使用 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 進行模型推理和代管工具。開啟其 DevUI 並不會部署智能代理。傳送訊息和儲存檔案可能會產生費用。

### OpenAI 模型

本課程中的智能代理程式碼範例已設定為透過 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

請按照 [設定 Microsoft Foundry 資源](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 部署 `gpt-5.1` 以供聊天使用。對於程式編寫要求，亦請在同一個專案中部署 `gpt-5-codex` 。記下 <strong>部署名稱</strong>, 部署名稱不一定與模型名稱相同。

### Microsoft Agent Framework

如前所述，我們將使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 建立及協調我們的 AI 智能代理。

在存放庫根目錄中，使用 **Python 3.12 或更新版本** 建立虛擬環境並啟用。然後安裝指定版本的課程套件：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 使用 Azure 進行驗證

智能代理會使用您的 Azure CLI 認證向 Microsoft Foundry 進行驗證
(`AzureCliCredential`)，因此您必須先登入，才能執行任何範例：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

請確保您的帳戶在 Foundry 專案中具有 **Foundry User** 角色，以便建立
及測試智能代理。此角色以前稱為 **Azure AI User**; ；其角色 ID 和核心
權限維持不變。請參閱 [Foundry 角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
若在更名推行期間，入口網站仍顯示舊名稱。

### 設定 .env 變數

若要執行本課程中的程式碼範例，您需要在此專案的根目錄中建立一個 `.env` 檔案。 

為方便起見，您可以複製提供的 `.env.example` 檔案：

```bash
cp .env.example .env
``` 

填入以下部署設定：

| 變數 | 說明 | 位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 您的 Foundry <strong>專案</strong> 端點，以 `/api/projects/<project>` | 結尾 **Foundry 入口網站 → 您的專案 →** → <em>概觀</em> |
| `FOUNDRY_MODEL` | 智能代理所使用的模型部署名稱 (例如 `gpt-5.1`) | Foundry 入口網站 → **模型 + 端點** |
| `FOUNDRY_CODING_MODEL` | 用於程式編寫的部署 (預設為 `gpt-5-codex`) | 同一個專案 → **模型 + 端點** |

### 建立員工向量儲存區

員工智能代理、交接工作流程和第 3 課會搜尋儲存在
Microsoft Foundry <strong>向量儲存區</strong>. 中的員工目錄。建立一次後，請將顯示的 ID 複製到您的 `.env`
並設為 `VECTOR_STORE_ID` (從存放庫根目錄執行，讓它載入您的 `.env`):

```bash
python setup_vector_store.py
```

兩個設定入口點都會將相同的 [`data/employees.md`](../data/employees.md) 上載至新的儲存區；只需執行其中一個。如果您使用自己的儲存體帳戶，請檢查 [檔案搜尋權限](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)，包括 **Storage Blob Data Contributor** 上載所需的權限。

### 執行範例

每個智能代理都會執行自己的本機 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

開啟 `http://localhost:8090`。如果 DevUI 要求提供持有人權杖，請貼上終端機中的 **本機 DevUI 權杖** 而非您的 Azure 或 GitHub 認證。試問「誰是 AI Engineering Team 的主管？」並根據 [`data/employees.md`](../data/employees.md)核對答案。使用 Ctrl+C 停止伺服器。第 3 課可重用此向量儲存區；完成課程後，請將其連同已上載的檔案從專案中移除。

## 本課中的智能代理

每個範例都是使用 Microsoft Agent Framework 建立的獨立智能代理。這些範例共同
實作您在 [第 1 課](../lesson-1-agent-design/README.md):

| 範例 | 第 1 課情境 | 所用工具 | 連接埠 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 情境 1 — 員工搜尋 | Foundry 代管 <strong>檔案搜尋</strong> （透過向量儲存區） | 8090 |
| `task-recommendation-agent.py` | 情境 2 — 任務建議 | **GitHub MCP** 伺服器 (代管 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 情境 3 — 程式碼助理 (研究) | **Microsoft Learn MCP** 伺服器 (代管 MCP 工具) | 8092 |
| `coding-agent.py` | 情境 3 — 程式碼助理 (程式碼) | 直接使用程式編寫模型；不使用 Code Interpreter 工具 | 8093 |
| `learning-recommendation-agent.py` | 支援型智能代理 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 將人員、學習和程式編寫問題轉交處理 (不會呼叫 GitHub) | 多智能代理 <strong>交接</strong> 協調 | 8094 |

如要試用交接功能，請啟動 `python lesson-2-agent-development/agent-orchestration.py` 並開啟連接埠 8094。詢問：「請示範如何建立由 HTTP 觸發的 Azure Function。」查看系統是否先將請求交給學習智能代理查找文件，再交給程式編寫智能代理產生程式碼片段。請先檢查產生的程式碼，再自行執行。

> **任務建議智能代理注意事項.** `task-recommendation-agent.py` 需要在您的
> `GITHUB_PERSONAL_ACCESS_TOKEN` 中設定 `.env` (，請前往
> <https://github.com/settings/personal-access-tokens/new>)建立一個。它會讀取開發人員在您指定的存放庫中的近期
> GitHub 認可項目和未解決問題。請使用具有限時效期且唯讀的
> 權杖，並只授予所需存放庫的 <strong>內容</strong> 及 <strong>問題</strong> 存取權。
> 智能代理會透過 Foundry 將權杖轉交給 GitHub。請勿將權杖貼到 DevUI 中。

若要將這些程序內智能代理與 Foundry 中的版本化資源作比較，請繼續參閱 [已儲存的提示智能代理和 Microsoft Copilot harness 範例](./saved-agents/README.md)。若要讓使用者透過交談而非輸入文字與智能代理互動，請參閱 [第 11 課：語音智能代理](../lesson-11-voice-agents/README.md).

## 資源

- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示智能代理中使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及代管智能代理的恢復能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 支援的智能代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式智能代理與自訂引擎智能代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的角色型存取控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->