# 第 14 課：Foundry 代理程式的長期記憶與可重用技能 (預覽版)

> **狀態：預覽版。資料截至 2026 年 12 月 10 日已核實.** 記憶體儲存、記憶搜尋工具、Foundry
> 技能及 Microsoft Copilot harness 均為預覽功能。名稱、限制及區域可能會
> 變更。請參閱 [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 你將學到的內容

- 記憶體儲存 <strong>記憶體儲存</strong> 如何在不同對話之間保留使用者資料，以及它與
  中的對話儲存有何不同 [第 5 課](../lesson-5-hosted-agents-production/README.md).
- 如何按使用者設定記憶體範圍、使用記憶搜尋工具將其附加至代理程式，以及刪除
  使用者的記憶。
- 如何建立 <strong>技能</strong> (一個有版本管理的 `SKILL.md` 套件)、發佈版本 2，並將指定版本
  附加至代理程式。
- 技能與你在 [第 6 課](../lesson-6-toolbox/README.md).

## 先決條件

| 需求 | 詳情 |
|------|--------|
| Foundry 專案 | 位於支援記憶功能區域的 Microsoft Foundry 專案 (以及用於附加技能步驟的 Copilot harness)。請查看 [來源](#sources). |
| 角色 | 專案中的 Foundry User |
| 聊天模型 | 一個 `gpt-5.1` 部署 (`FOUNDRY_MODEL`) |
| 嵌入模型 | 同一專案中的嵌入部署 (`MEMORY_EMBEDDING_MODEL`)。Learn 範例使用 `text-embedding-3-small`。選擇前請查看模型退役時間表。 |
| 工具 | Python 3.12+、已登入 Azure CLI (`az login`), `azd` 1.40.2 或更新版本，並配備 `azure.ai.skills` 1.0.1 擴充功能 |
| 套件 | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| 成本 | 嵌入部署、模型呼叫及記憶擷取均會收費。請保持容量較小，並在結束時清理。 |

## 1. 概念

### 記憶與對話記錄

| | 對話儲存 (第 5 課) | 記憶體儲存 (本課，預覽版) | 由你自行儲存的記錄 |
|---|---|---|---|
| 儲存內容 | 某個對話中的每一輪訊息 | 整理後的使用者資料、摘要及已學習的指示 | 由你設計的任何內容 |
| 有效期 | 一個對話 | 跨對話儲存，以 `scope` | 為索引 |
| 擷取 | 沒有 (重播) | 由聊天模型代為處理，然後建立嵌入以供搜尋 | 由你撰寫 |
| 需要 | 對話 ID | 聊天模型、嵌入模型，以及每位使用者的範圍 | 資料庫及擷取程式碼 |
| 刪除 | 刪除對話 | `delete_scope` 指定使用者的記憶，或刪除儲存區 | 你的程式碼 |

記憶適用於代理程式 <em>學到的</em> 個人資料。精選內容可使用 Foundry IQ 或 AI Search；
使用者自己的文件則可使用檔案搜尋。

### 技能、工具與 MCP 的比較

| | 工具或 MCP 伺服器 ([第 6 課](../lesson-6-toolbox/README.md)) | 技能 (本課，預覽版) |
|---|---|---|
| 內容 | 可呼叫的端點，用來 <em>執行</em> 某項操作 | 包含 `SKILL.md` 的資料夾，用以告訴模型 <em>如何</em> 執行某項操作 |
| 版本管理 | 工具箱版本 | 不可變的技能版本，以及可移動的預設版本 |
| 執行程式碼 | 是，在伺服器上執行 | 否，這是指示 (及可選的參考檔案) |

技能可固定在使用 Microsoft Copilot harness 的提示代理程式上 (預覽版)，附加至
工具箱，或下載至代理程式專案。

## 2. 記憶

### 建立嵌入部署

記憶體儲存需要嵌入部署。請在 Foundry 帳戶中建立一個 (部署位於
帳戶，而非訂用帳戶)。容量 1 已足夠本課使用。如果你的區域沒有提供 `Standard` ，
請改用 `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### 設定環境

複製 `.env.example`，填寫內容，然後匯出。以下是單一工作階段的範例：

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### 建立儲存區及代理程式，然後執行示範

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` 會建立記憶體儲存 (`MemoryStoreDefaultDefinition` 並使用你的聊天及嵌入模型，
啟用使用者設定檔和聊天摘要) 以及提示代理程式 `MemorySearchPreviewTool`。工具的
範圍為 `{{$userId}}`，Foundry 會從你每次呼叫時傳送的 `x-memory-user-id` 標頭中填入該值。

`demo` 會執行三段對話：

1. Alice 說她是素食者、喜歡深度烘焙咖啡，並使用 Python 工作。
2. 指令碼會等待 <strong>一次</strong> (（預設 70 秒）) ，因為擷取是非同步的，並會經過防抖處理
   `update_delay`.
3. Alice 開始一段全新對話，詢問應該點甚麼。代理程式會想起她的資料。
4. Bob 開始一段新對話並提出相同問題。代理程式對他一無所知。

觀察到的輸出 (已縮短):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### 查看並刪除使用者的記憶

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

這五個項目包括個人資料、聊天摘要，以及兩項 <em>程序性</em> 項目 (學到的
指示)。程序性記憶預設為啟用，因此預期會有多於你輸入的資料。

### 私隱與安全

- 記憶體儲存會保存個人資料。請告知使用者儲存了哪些資料，並提供刪除方法
  (`delete_scope` （按使用者刪除）；刪除儲存區後無法復原).
- 使用 `user_profile_details` 排除敏感資料，並使用 `default_ttl_seconds` (建立時設定的)
  自動到期功能。
- 提示注入可能會污染記憶。請使用 Content Safety，並進行對抗性測試。
- 限制：每個儲存區最多 100 個範圍，每個範圍最多 10,000 個記憶。不支援 VNet。

## 3. 技能

此資料夾中的兩個技能版本分別是 `skills/dev-onboarding/v1` 及 `v2`。版本 2 新增了
強制安全培訓步驟。每個資料夾都有 `SKILL.md` 包含 `name` 及 `description` 前置
資料 (（兩者均不加引號）；名稱須由小寫字母、數字及連字號組成，最多 64 個字元).

### 使用 azd

命令組名稱是 `azd ai skill` (單數形式)。前置資料中的 `name` 必須與技能名稱相同，
因此請使用其 `name` 與你建立的技能相符的資料夾副本。

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` 不會變更現有版本，而是建立下一個版本。 `--set-default-version` 會將
預設版本切換回舊版本以便復原。

### 使用 SDK

`manage_skill.py` 使用 `project.beta.skills`。它會將資料夾壓縮成 zip (並將 `SKILL.md` 放在壓縮檔
根目錄)、檢查名稱，然後上載。

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

上載版本也會將其設為預設版本，因此若要復原，請執行 `default` 。

### 附加至代理程式並提問

附加技能需要使用 Microsoft Copilot harness 的區域及專案 (預覽版)。固定一個
版本，確保預設版本變更時代理程式不會隨之變更：

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

回覆遵循了技能檢查清單，包括版本 2 的安全步驟。Harness 代理程式
只能透過各自的代理程式端點連線，而且每次呼叫都需要一段對話，這由
`ask` 處理。

## 4. 清理

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

使用 agents API 刪除技能代理程式 (`force`)，然後刪除嵌入部署：

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## 疑難排解

| 症狀 | 修正方法 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 使用 `--sku-name GlobalStandard`. |
| Alice 的第二個工作階段沒有想起資料 | 擷取是非同步的。等待時間須長於 `MEMORY_UPDATE_DELAY`，或提高 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 因驗證錯誤而失敗 | azd 使用獨立的登入狀態：請執行 `azd auth login`。SDK 指令碼使用 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` 作為 `manage_skill.py ask` 。 |
| `conversation parameter is required` | 先建立對話，並傳入其 ID。 |
| 技能上載遭拒 | 不加引號的 `name` 及 `description`，名稱須與技能名稱相同，檔案數量最多為 512 個。 |

## 已核實內容

**實際測試 (2026 年 12 月 10 日、臨時專案、美國中北部):** 建立嵌入部署、
記憶體儲存及代理程式；同一使用者跨對話回想資料，以及不同使用者之間的隔離；
`search_memories`, `delete_scope`、儲存區及代理程式刪除；SDK 技能建立、第二個版本、清單、
版本、預設版本切換、附加至 Copilot harness 代理程式、一個 `ask`，以及刪除；嵌入
部署刪除。

**未經實際測試:** 以下 `azd ai skill` 命令 (測試環境中的 azd 驗證失敗
，因此只根據 CLI 說明離線檢查), `azd ai skill download`，以及
將技能附加至工具箱。

**離線:** `tests/test_memory_and_skills.py` 檢查技能前置資料及版本、README
命令和範例輔助程式，過程中沒有連接網絡。

## 來源

- [Foundry Agent Service 中的記憶](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [建立及使用記憶](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [技能](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [透過 Copilot harness 使用工具及技能](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 格式](https://agentskills.io)

## 後續步驟

返回 [第 5 課](../lesson-5-hosted-agents-production/README.md) 了解對話儲存，或前往
前往 [第 6 課](../lesson-6-toolbox/README.md) 了解如何管理工具，以及將技能附加至工具箱。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->