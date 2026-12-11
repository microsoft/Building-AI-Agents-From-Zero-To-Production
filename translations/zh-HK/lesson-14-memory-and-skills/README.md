# 第 14 課：Foundry 代理程式的長期記憶與可重用技能 (預覽版)

> **狀態：預覽版。Learn 於 2026 年 12 月 10 日核實.** 記憶儲存區、記憶搜尋工具、Foundry
> 技能和 Microsoft Copilot harness 均為預覽功能。名稱、限制和區域可能
> 會變更。請參閱 [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 你將學到的內容

- 記憶 <strong>儲存區</strong> 如何跨對話保留有關使用者的資料，以及這與
  對話儲存方式的分別，請參閱 [第 5 課](../lesson-5-hosted-agents-production/README.md).
- 如何為每位使用者設定記憶範圍、使用記憶搜尋工具將記憶連結至代理程式，以及刪除
  使用者的記憶。
- 如何建立 <strong>技能</strong> (一個有版本控制的 `SKILL.md` 套件)、發佈版本 2，並將指定的
  版本連結至代理程式。
- 技能與你在 [第 6 課](../lesson-6-toolbox/README.md).

## 先決條件

| 需求 | 詳細資料 |
|------|--------|
| Foundry 專案 | 位於支援記憶功能區域的 Microsoft Foundry 專案 (以及在連結技能的步驟中使用 Copilot harness)。請查看 Learn 頁面中的 [來源](#sources). |
| 角色 | 專案上的 Foundry User 角色 |
| 聊天模型 | 一個 `gpt-5.1` 部署 (`FOUNDRY_MODEL`) |
| 嵌入模型 | 同一個專案中的嵌入部署 (`MEMORY_EMBEDDING_MODEL`)。Learn 範例使用 `text-embedding-3-small`。選擇前請查看模型停用時間表。 |
| 工具 | Python 3.12+，以及已登入 Azure CLI (`az login`), `azd` 1.40.2 或更新版本，並安裝 `azure.ai.skills` 1.0.1 擴充功能 |
| 套件 | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| 費用 | 嵌入部署、模型呼叫和記憶擷取都會產生費用。請保持容量較小，並在結束時清理資源。 |

## 1. 概念

### 記憶與對話記錄的分別

| | 對話儲存 (第 5 課) | 記憶儲存區 (本課，預覽版) | 自行儲存的記錄 |
|---|---|---|---|
| 保存內容 | 單一對話中的每一個回合 | 經整理的使用者資料、摘要和學到的指示 | 由你設計的任何內容 |
| 保存期限 | 一段對話 | 跨多段對話，並以 `scope` | 直到你刪除為止 |
| 擷取 | 無 (重新播放) | 由聊天模型代為完成，然後嵌入以供搜尋 | 由你撰寫 |
| 所需項目 | 對話 ID | 聊天模型、嵌入模型，以及每位使用者各自的範圍 | 資料庫和擷取程式碼 |
| 刪除 | 刪除對話 | `delete_scope` 單一使用者的記憶，或刪除記憶儲存區 | 你的程式碼 |

請將記憶用於代理程式 <em>學到的</em> 個人資料。使用 Foundry IQ 或 AI Search 管理整理過的
公司知識，並使用檔案搜尋處理使用者自己的文件。

### 技能、工具與 MCP 的分別

| | 工具或 MCP 伺服器 ([第 6 課](../lesson-6-toolbox/README.md)) | 技能 (本課，預覽版) |
|---|---|---|
| 內容 | 可呼叫的端點，能 <em>執行</em> 某項操作 | 包含一個 `SKILL.md` 檔案，告訴模型 <em>如何</em> 執行某項操作的資料夾 |
| 版本控制 | 工具箱版本 | 不可變的技能版本，以及可移動的預設版本 |
| 執行程式碼 | 可以，在伺服器上 | 不可以，這是指示 (以及可選的參考檔案) |

技能可以固定在使用 Microsoft Copilot harness 的提示代理程式上 (預覽版)，連結至
工具箱，或下載到代理程式專案中。

## 2. 記憶

### 建立嵌入部署

記憶儲存區需要嵌入部署。請在 Foundry 帳戶中建立一個 (部署位於
帳戶，而非訂用帳戶)。本課使用容量 1 已足夠。如果 `Standard` 未有提供
你所在的區域，請使用 `GlobalStandard`.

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

複製 `.env.example`、填妥資料並匯出。以下是一個工作階段的範例：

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

### 建立儲存區和代理程式，然後執行示範

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` 會建立記憶儲存區 (`MemoryStoreDefaultDefinition` 並使用你的聊天模型和嵌入模型，
啟用使用者設定檔和聊天摘要) 以及一個提示代理程式，並使用 `MemorySearchPreviewTool`。工具的
範圍是 `{{$userId}}`，Foundry 會從你每次呼叫時傳送的 `x-memory-user-id` 標頭中填入此值。

`demo` 會執行三段對話：

1. Alice 表示自己是素食者、喜歡深焙咖啡，並使用 Python 工作。
2. 指令碼會等待 <strong>一次</strong> (預設為 70 秒) ，因為擷取作業會以非同步方式進行，並使用防抖處理
   `update_delay`.
3. Alice 開始一段全新的對話，詢問該點甚麼。代理程式會想起她的資料。
4. Bob 開始一段新對話，並提出相同問題。代理程式對他一無所知。

觀察到的輸出 (已縮短):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### 檢視並刪除使用者的記憶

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

五個項目包括個人資料、聊天摘要和兩個 <em>程序性</em> 項目 (學到的
指示)。程序性記憶預設為啟用，因此預期會看到比你輸入的資料更多的內容。

### 私隱與安全

- 記憶儲存區會儲存個人資料。請告知使用者會保留哪些資料，並提供刪除資料的方法
  (`delete_scope` 以便逐一處理使用者；刪除儲存區後便無法還原).
- 使用 `user_profile_details` 排除敏感資料，並使用 `default_ttl_seconds` (建立時設定的值)
  設定自動到期。
- 提示注入可能會污染記憶。請使用 Content Safety，並進行對抗性測試。
- 限制：每個儲存區最多 100 個範圍，每個範圍最多 10,000 個記憶。不支援 VNet。

## 3. 技能

此資料夾中的兩個技能版本分別是 `skills/dev-onboarding/v1` 和 `v2`。版本 2 新增了
強制執行的安全培訓步驟。每個資料夾都包含一個 `SKILL.md` 並附有 `name` 和 `description` 前置
資料 (兩者均不加引號；名稱只能使用小寫字母、數字和連字號，最多 64 個字元).

### 使用 azd

命令組是 `azd ai skill` (單數形式)。前置資料中的 `name` 必須與技能名稱相同，
因此請使用資料夾副本，其 `name` 名稱與你建立的技能相符。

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

`update` 不會更改現有版本，而是建立下一個版本。 `--set-default-version` 會將
預設版本切換回舊版以供復原。

### 使用 SDK

`manage_skill.py` 會使用 `project.beta.skills`。它會壓縮資料夾 (並將 `SKILL.md` 放在封存檔的
根目錄)，再核對名稱並上載。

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

上載版本也會將它設為預設版本，因此如要還原，請執行 `default` 。

### 連結至代理程式並提出問題

連結功能需要一個支援 Microsoft Copilot harness 的區域和專案 (預覽版)。固定一個
版本，避免代理程式隨預設版本變更：

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

回覆依照技能的檢查清單執行，包括版本 2 的安全步驟。Harness 代理程式
只能透過自己的代理程式端點存取，而且每次呼叫都需要一段對話，這由
`ask` 負責處理。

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
| Alice 的第二個工作階段無法想起資料 | 擷取作業是非同步的。等待時間請長於 `MEMORY_UPDATE_DELAY`，或調高 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 時發生驗證錯誤 | azd 使用自己的登入狀態：請執行 `azd auth login`。SDK 指令碼使用 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` 作為 `manage_skill.py ask` 。 |
| `conversation parameter is required` | 請先建立對話，並傳入其 ID。 |
| 技能上載遭拒 | 不含引號的 `name` 和 `description`，名稱必須與技能名稱相同，檔案最多 512 個。 |

## 驗證內容

**已實際驗證 (2026 年 12 月 10 日，臨時專案，North Central US):** 建立嵌入部署、
記憶儲存區和代理程式；同一使用者跨對話回想資料，並確認另一位使用者的資料隔離；
`search_memories`, `delete_scope`、儲存區和代理程式刪除；SDK 技能建立、第二個版本、列出
版本、切換預設版本、連結至 Copilot harness 代理程式、一個 `ask`，以及刪除；嵌入
部署刪除。

**未經實際驗證:** 以下 `azd ai skill` 命令 (測試環境中的 azd 驗證失敗
，因此只根據 CLI 說明離線核對), `azd ai skill download`，以及
將技能連結至工具箱。

**離線:** `tests/test_memory_and_skills.py` 會核對技能前置資料和版本、README
命令和範例輔助程式，不會連接網絡。

## 來源

- [Foundry Agent Service 中的記憶](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [建立及使用記憶](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [技能](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [透過 Copilot harness 使用工具和技能](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [模型停用時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 格式](https://agentskills.io)

## 後續步驟

返回 [第 5 課](../lesson-5-hosted-agents-production/README.md) 了解對話儲存，或前往
查看 [第 6 課](../lesson-6-toolbox/README.md) 了解如何管理工具並將技能連結至工具箱。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->