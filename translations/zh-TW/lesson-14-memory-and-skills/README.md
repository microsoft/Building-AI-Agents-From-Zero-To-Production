# 課程 14：Foundry 代理程式的長期記憶與可重複使用技能 (預覽版)

> **狀態：預覽版。Learn 檢查日期：2026 年 12 月 10 日.** 記憶存放區、記憶搜尋工具、Foundry
> 技能和 Microsoft Copilot harness 都是預覽功能。名稱、限制和區域可能會
> 變更。請參閱 [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 您將學到

- 如何使用 <strong>記憶存放區</strong> 在不同對話中保留使用者的資訊，以及這與
  對話儲存 [課程 5](../lesson-5-hosted-agents-production/README.md).
- 如何依使用者設定記憶範圍、使用記憶搜尋工具將記憶附加至代理程式，以及刪除
  使用者的記憶。
- 如何建立 <strong>技能</strong> (一個具版本管理的 `SKILL.md` 套件)，發佈第 2 版，並將固定的
  版本附加至代理程式。
- 技能與您在 [課程 6](../lesson-6-toolbox/README.md).

## 先決條件

| 需求 | 詳細資料 |
|------|--------|
| Foundry 專案 | 位於支援記憶功能之區域的 Microsoft Foundry 專案 (以及在技能附加步驟中使用 Copilot harness)。請查看 [來源](#sources). |
| 角色 | 專案上的 Foundry 使用者 |
| 聊天模型 | 一個 `gpt-5.1` 部署 (`FOUNDRY_MODEL`) |
| 嵌入模型 | 同一個專案中的嵌入部署 (`MEMORY_EMBEDDING_MODEL`)。Learn 範例使用 `text-embedding-3-small`。選擇模型前，請查看模型淘汰時程。 |
| 工具 | Python 3.12+、已登入的 Azure CLI (`az login`), `azd` 1.40.2 或更新版本，並搭配 `azure.ai.skills` 1.0.1 擴充功能 |
| 套件 | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| 成本 | 嵌入部署、模型呼叫和記憶擷取都會計費。請維持較小的容量，並在最後清理資源。 |

## 1. 概念

### 記憶與對話記錄

| | 對話儲存 (課程 5) | 記憶存放區 (本課程，預覽版) | 自行儲存的記錄 |
|---|---|---|---|
| 保存內容 | 單一對話中的每一個回合 | 整理後的使用者資訊、摘要和學到的指示 | 由您設計的內容 |
| 存留時間 | 一個對話 | 跨對話保存，以 `scope` | 為鍵值 |
| 擷取 | 無 (重播) | 由聊天模型代為完成，然後建立嵌入以供搜尋 | 由您撰寫 |
| 需求 | 對話 ID | 聊天模型、嵌入模型，以及每位使用者的範圍 | 資料庫和擷取程式碼 |
| 刪除 | 刪除對話 | `delete_scope` 針對單一使用者，或刪除存放區 | 您的程式碼 |

使用記憶來保存代理程式 <em>學到的</em> 個人資訊。使用 Foundry IQ 或 AI Search 來管理策選過的
公司知識，並使用檔案搜尋來搜尋使用者自己的文件。

### 技能、工具與 MCP 的比較

| | 工具或 MCP 伺服器 ([課程 6](../lesson-6-toolbox/README.md)) | 技能 (本課程，預覽版) |
|---|---|---|
| 定義 | 可呼叫的端點，可 <em>執行</em> 某項工作 | 包含一個 `SKILL.md` 的資料夾，告訴模型 <em>如何</em> 執行某項工作 |
| 版本管理 | 工具箱版本 | 不可變更的技能版本，以及可移動的預設版本 |
| 執行程式碼 | 是，在伺服器上執行 | 否，這是指示 (以及選用的參考檔案) |

技能可固定在使用 Microsoft Copilot harness 的提示代理程式上 (預覽版)，附加至
工具箱，或下載至代理程式專案。

## 2. 記憶

### 建立嵌入部署

記憶存放區需要嵌入部署。請在 Foundry 帳戶中建立一個 (部署會位於
帳戶，而非訂用帳戶)。本課程使用容量 1 即可。如果 `Standard` 未提供
於您的區域，請使用 `GlobalStandard`.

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

複製 `.env.example`、填入內容並匯出。單一工作階段的範例：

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

### 建立存放區和代理程式，然後執行示範

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` 會使用您的聊天模型和嵌入模型來建立記憶存放區 (`MemoryStoreDefaultDefinition` ，並啟用使用者設定檔和聊天摘要，
以及建立提示代理程式) 和 `MemorySearchPreviewTool`。此工具的
範圍為 `{{$userId}}`，Foundry 會從您每次呼叫所傳送的 `x-memory-user-id` 標頭填入此值。

`demo` 會執行三段對話：

1. Alice 表示自己是素食者，喜歡深焙咖啡，並使用 Python 工作。
2. 指令碼會等待 <strong>一次</strong> (（預設為 70 秒）) ，因為擷取作業是非同步的，且會經過防抖處理
   `update_delay`.
3. 接著在 Alice 的全新對話中詢問該點什麼。代理程式會想起她的資訊。
4. 再以 Bob 的新對話詢問相同問題。代理程式對他一無所知。

觀察到的輸出 (已縮短):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### 檢查並刪除使用者的記憶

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

五個項目包含個人檔案資訊、聊天摘要，以及兩個 <em>程序性</em> 項目 (學到的
指示)。程序性記憶預設為開啟，因此預期會有比您輸入的資訊更多的內容。

### 隱私權與安全性

- 記憶存放區會儲存個人資料。請告知使用者會保存哪些資料，並提供刪除方式
  (`delete_scope` 讓每位使用者都能使用；刪除存放區後無法復原).
- 使用 `user_profile_details` 排除敏感資料，並使用 `default_ttl_seconds` (建立時設定的)
  自動到期功能。
- 提示注入可能會污染記憶。請使用 Content Safety 並進行對抗性測試。
- 限制：每個存放區最多 100 個範圍，每個範圍最多 10,000 個記憶。不支援 VNet。

## 3. 技能

此資料夾中的兩個技能版本為 `skills/dev-onboarding/v1` 和 `v2`。第 2 版新增了
必要的安全訓練步驟。每個資料夾都有一個 `SKILL.md` 包含 `name` 和 `description` 前置
中繼資料 (兩者都不加引號；名稱只能使用小寫字母、數字和連字號，且最多 64 個字元).

### 使用 azd

命令群組採用 `azd ai skill` (單數形式)。前置中繼資料中的 `name` 必須與技能名稱相同，
因此請使用資料夾副本，其 `name` 與您建立的技能相符。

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
預設版本切換回舊版以供復原。

### 使用 SDK

`manage_skill.py` 使用 `project.beta.skills`。它會將資料夾壓縮 (並將 `SKILL.md` 放在封存檔的
根目錄)，接著檢查名稱並上傳。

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

上傳版本也會將該版本設為預設版本，因此若要復原，請執行 `default` 。

### 附加至代理程式並提出問題

附加技能需要支援 Microsoft Copilot harness 的區域和專案 (預覽版)。請固定某個
版本，避免代理程式隨著預設版本變更：

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

回覆遵循了技能的檢查清單，包含第 2 版的安全步驟。Harness 代理程式
只能透過自己的代理程式端點存取，而且每次呼叫都需要一段對話，這由
`ask` 處理。

## 4. 清除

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

| 徵狀 | 修正方法 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 使用 `--sku-name GlobalStandard`. |
| Alice 的第二個工作階段沒有想起先前的資訊 | 擷取作業是非同步的。等待時間應長於 `MEMORY_UPDATE_DELAY`，或調高 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 發生驗證錯誤 | azd 使用自己的登入狀態：請執行 `azd auth login`。SDK 指令碼使用 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` 作為 `manage_skill.py ask` 也會使用。 |
| `conversation parameter is required` | 請先建立對話，並傳入其 ID。 |
| 技能上傳遭拒 | 不含引號的 `name` 和 `description`，名稱必須等於技能名稱，檔案數量最多為 512。 |

## 驗證內容

**即時 (2026 年 12 月 10 日，臨時專案，美國北中部):** 建立嵌入部署、
記憶存放區和代理程式；確認單一使用者可跨對話找回資訊，且另一位使用者的資訊受到隔離；
`search_memories`, `delete_scope`，刪除存放區和代理程式；使用 SDK 建立技能、建立第二個版本、列出
版本、切換預設版本、附加至 Copilot harness 代理程式、執行一個 `ask`，並刪除嵌入
部署。

**未經即時驗證:** 這些 `azd ai skill` 命令 (在測試環境中 azd 驗證失敗
，因此僅依據 CLI 說明離線檢查), `azd ai skill download`，以及
將技能附加至工具箱。

**離線:** `tests/test_memory_and_skills.py` 檢查技能前置中繼資料和版本、README
中的命令，以及範例輔助工具；未使用網路。

## 來源

- [Foundry Agent Service 中的記憶](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [建立和使用記憶](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [技能](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [搭配 Copilot harness 使用工具和技能](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 格式](https://agentskills.io)

## 後續步驟

返回 [課程 5](../lesson-5-hosted-agents-production/README.md) 以了解對話儲存，或
前往 [課程 6](../lesson-6-toolbox/README.md) 以管理工具並將技能附加至工具箱。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->