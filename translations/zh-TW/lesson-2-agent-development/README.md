# 第 2 課：代理程式開發

歡迎來到「從零到正式環境打造 AI 代理程式課程」的第二課!

本課將涵蓋：

- 建立 AI 代理程式的工具
  
- 開發資源的設定說明

- AI 代理程式開發最佳實務
  
- 建立 AI 代理程式的程式碼逐步解說
  
首先來看看我們將用來建立 AI 代理程式的工具。

## 工具與設定說明

### Microsoft Foundry

取得大型語言模型 (LLM) 我們將使用 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)。使用 Foundry 會產生費用，因此如果您尚未取得存取權，請務必依照帳戶設定說明操作。

### OpenAI 模型

本課程中的代理程式程式碼範例已設定為透過 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

使用此指南了解如何使用 Foundry 部署模型： [在 Foundry 入口網站部署 Microsoft Foundry 模型](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

選擇一個 GPT-5 系列模型 (例如 `gpt-5.1`) 作為本課程使用的模型。請避免使用 GPT-4o 和 GPT-4.1 等已淘汰的模型，這些模型將於 2026 年終止服務。

### Microsoft Agent Framework

如前所述，我們將使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 來建立及協調我們的 AI 代理程式。

您需要 **Python 3.12 或更新版本**. 若要安裝 Microsoft Agent Framework 和其他必要套件，請在此專案的根目錄中執行以下命令：

```bash
pip install -r requirements.txt
```

### 使用 Azure 進行驗證

代理程式會使用您的 Azure CLI 認證向 Microsoft Foundry 驗證
(`AzureCliCredential`)，因此您必須先登入，才能執行任何範例：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

請確認您的帳戶在 Foundry **Azure AI User** 角色 (或同等角色) 專案上
，以便呼叫模型和代理程式 API。

### 設定 .env 變數

若要執行本課程中的程式碼範例，您需要在此專案的根目錄中建立一個 `.env` 檔案。 

為了讓操作更簡單，您可以複製提供的 `.env.example` 檔案：

```bash
cp .env.example .env
``` 

接著填入代理程式會讀取的兩個變數 (該 `FoundryChatClient` 會自動取得這些值
自動):

| 變數 | 說明 | 取得位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 您的 Foundry <strong>專案</strong> 結尾為 `/api/projects/<project>` | Foundry 入口網站 → 您的專案 → <strong>概觀</strong> → <em>端點</em> |
| `FOUNDRY_MODEL` | 代理程式所使用的模型部署名稱 (例如 `gpt-5.1`) | Foundry 入口網站 → **模型 + 端點** |

### 建立員工向量儲存區

其中一個範例—— <strong>員工搜尋代理程式</strong> ——會搜尋存放在
Microsoft Foundry <strong>向量儲存區中的員工目錄</strong>. 建立一次，並將顯示的 ID 複製到您的 `.env`
作為 `VECTOR_STORE_ID` (從存放庫根目錄執行，以便取得您的 `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### 執行範例

每個代理程式都會執行自己的本機 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

接著在瀏覽器中開啟顯示的 `http://localhost:<port>` URL，即可與代理程式聊天。

## 本課程中的代理程式

每個範例都是使用 Microsoft Agent Framework 建置的獨立代理程式。這些範例共同
實作您在 [第 1 課](../lesson-1-agent-design/README.md):

| 範例 | 第 1 課情境 | 使用的工具 | 連接埠 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 情境 1 — 員工搜尋 | Foundry 託管的 <strong>檔案搜尋</strong> 向量儲存區 | 8090 |
| `task-recommendation-agent.py` | 情境 2 — 任務推薦 | **GitHub MCP** 伺服器 (託管的 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 情境 3 — 程式碼助理 (研究) | **Microsoft Learn MCP** 伺服器 (託管的 MCP 工具) | 8092 |
| `coding-agent.py` | 情境 3 — 程式碼助理 (程式碼) | <strong>程式碼解譯器</strong> | 8093 |
| `learning-recommendation-agent.py` | 支援代理程式 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 串連各情境 | 多代理程式 <strong>交接</strong> 協調 | 8094 |

> **任務推薦代理程式注意事項.** `task-recommendation-agent.py` 需要一個
> `GITHUB_PERSONAL_ACCESS_TOKEN` 您的 `.env` (請前往此處建立一個
> <https://github.com/settings/personal-access-tokens/new>)。它會讀取開發人員近期的
> GitHub 活動，並推薦 1–3 個符合條件的未結問題——完全符合情境 2 的設計。
> 這是唯一會呼叫 GitHub 的範例；其他範例只需要您的 Foundry 專案。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->