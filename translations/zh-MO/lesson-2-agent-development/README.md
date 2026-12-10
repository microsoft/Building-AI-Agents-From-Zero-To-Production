# 第 2 課：智能體開發

歡迎來到「從零到正式環境構建 AI 智能體課程」的第二課!

本課將涵蓋：

- 建立 AI 智能體的工具
  
- 開發資源的設定指引

- AI 智能體開發最佳做法
  
- 建立 AI 智能體的程式碼逐步講解
  
首先來看看我們將用哪些工具建立 AI 智能體。

## 工具及設定指引

### Microsoft Foundry

為了使用大型語言模型 (（LLM）) 我們將使用 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)。使用 Foundry 會產生費用，因此如果你尚未取得存取權，請務必按照指引設定帳戶。

### OpenAI 模型

本課程中的智能體程式碼範例已設定為透過 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

使用此指引，了解如何使用 Foundry 部署模型： [在 Foundry 入口網站部署 Microsoft Foundry 模型](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

選擇一個 GPT-5 系列模型 (例如 `gpt-5.1`) 供本課程使用。請避免使用 GPT-4o 和 GPT-4.1 等已退役模型，這些模型將於 2026 年終止服務。

### Microsoft Agent Framework

如前所述，我們將使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 來建立及協調 AI 智能體。

你需要 **Python 3.12 或更新版本**. 若要安裝 Microsoft Agent Framework 和其他必要套件，請在此專案的根目錄中執行以下指令：

```bash
pip install -r requirements.txt
```

### 使用 Azure 驗證

智能體使用你的 Azure CLI 認證向 Microsoft Foundry 驗證
(`AzureCliCredential`)，因此執行任何範例前，你必須先登入：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

請確保你的帳戶在 Foundry **Azure AI User** 角色 (或同等角色) 專案上
，以便呼叫模型和智能體 API。

### 設定 .env 變數

若要執行本課程中的程式碼範例，你需要在此專案的根目錄中建立一個 `.env` 檔案。 

為了方便，你可以複製提供的 `.env.example` 檔案：

```bash
cp .env.example .env
``` 

然後填寫智能體讀取的兩個變數 (這個 `FoundryChatClient` 會自動取得這些值
。):

| 變數 | 說明 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry <strong>專案</strong> 端點，以結尾為 `/api/projects/<project>` | Foundry 入口網站 → 你的專案 → <strong>概覽</strong> → <em>端點</em> |
| `FOUNDRY_MODEL` | 智能體所使用的模型部署名稱 (例如 `gpt-5.1`) | Foundry 入口網站 → **模型 + 端點** |

### 建立員工向量儲存庫

其中一個範例—— <strong>員工搜尋智能體</strong> ——會搜尋儲存在
Microsoft Foundry <strong>向量儲存庫中的員工名錄</strong>. 建立一次，並將顯示的 ID 複製到你的 `.env`
作為 `VECTOR_STORE_ID` (從儲存庫根目錄執行，讓它能取得你的 `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### 執行範例

每個智能體都會執行自己的本機 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

然後在瀏覽器中開啟顯示的 `http://localhost:<port>` URL，即可與智能體聊天。

## 本課的智能體

每個範例都是使用 Microsoft Agent Framework 建立的獨立智能體。這些範例合起來
實作你在 [第 1 課](../lesson-1-agent-design/README.md):

| 範例 | 第 1 課的情境 | 所用工具 | 連接埠 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 情境 1 — 員工搜尋 | 由 Foundry 託管的 <strong>檔案搜尋</strong> （透過向量儲存庫） | 8090 |
| `task-recommendation-agent.py` | 情境 2 — 任務推薦 | **GitHub MCP** 伺服器 (託管的 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 情境 3 — 程式碼助理 (研究) | **Microsoft Learn MCP** 伺服器 (託管的 MCP 工具) | 8092 |
| `coding-agent.py` | 情境 3 — 程式碼助理 (程式碼) | <strong>程式碼解譯器</strong> | 8093 |
| `learning-recommendation-agent.py` | 支援智能體 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 將各個情境串連起來 | 多智能體 <strong>交接</strong> 協調 | 8094 |

> **任務推薦智能體注意事項.** `task-recommendation-agent.py` 需要一個
> `GITHUB_PERSONAL_ACCESS_TOKEN` 在你的 `.env` (可在此建立：
> <https://github.com/settings/personal-access-tokens/new>)。它會讀取開發者最近的
> GitHub 活動，並推薦 1–3 個相符的未解決議題——完全符合情境 2 的設計。
> 這是唯一會呼叫 GitHub 的範例；其他範例只需要你的 Foundry 專案。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->