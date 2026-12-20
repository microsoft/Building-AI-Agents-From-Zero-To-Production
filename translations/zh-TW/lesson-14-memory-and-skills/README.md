# 課程 14：Foundry 代理程式的長期記憶與可重複使用技能 (預覽版)

> **狀態：預覽版。已於 2026 年 12 月 10 日在 Learn 上確認.** 記憶儲存區、記憶搜尋工具、Foundry
> 技能和 Microsoft Copilot harness 都是預覽功能。名稱、限制和區域可能會
> 變更。請參閱 [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 您將學到什麼

- 記憶 <strong>儲存區</strong> 如何在不同對話中保留使用者的相關事實，以及這與
  課程 5 中的對話儲存方式有何不同 [課程 5](../lesson-5-hosted-agents-production/README.md).
- 如何依使用者設定記憶範圍、使用記憶搜尋工具將記憶附加至代理程式，以及刪除
  使用者的記憶。
- 如何建立 <strong>技能</strong> (具版本管理的 `SKILL.md` 套件)、發佈第 2 版，並將固定的
  版本附加至代理程式。
- 技能與您在 [課程 6](../lesson-6-toolbox/README.md).

## 中管理的工具和 MCP 伺服器有何不同

| 需求 | 詳細資料 |
|------|--------|
| Foundry 專案 | 位於支援記憶功能之區域的 Microsoft Foundry 專案 (以及用於技能附加步驟的 Copilot harness)。請查看 [來源](#sources). |
| 角色 | 專案上的 Foundry User |
| 聊天模型 | 一個 `gpt-5.1` 部署 (`FOUNDRY_MODEL`) |
| 嵌入模型 | 同一專案中的嵌入部署 (`MEMORY_EMBEDDING_MODEL`)。Learn 範例使用 `text-embedding-3-small`。選擇模型前，請查看模型退役時程。 |
| 工具 | Python 3.12 以上版本，並已登入 Azure CLI (`az login`), `azd` 1.40.2 以上版本，以及 `azure.ai.skills` 1.0.1 擴充功能 |
| 套件 | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| 成本 | 嵌入部署、模型呼叫和記憶擷取都會計費。請維持低容量，並在結束時清除資源。 |

## 1. 概念

### 記憶與對話歷程記錄

| | 對話儲存 (課程 5) | 記憶儲存區 (本課程，預覽版) | 自行儲存的歷程記錄 |
|---|---|---|---|
| 保存內容 | 單一對話中的每一輪交談 | 整理過的使用者事實、摘要和習得的指示 | 您設計的任何內容 |
| 生命週期 | 一段對話 | 跨對話保存，以 `scope` | 為索引鍵 |
| 直到您將它刪除 | 擷取 (無) | 由聊天模型代為完成，然後嵌入以供搜尋 | 由您撰寫 |
| 需求 | 對話 ID | 聊天模型、嵌入模型，以及每位使用者的範圍 | 資料庫和擷取程式碼 |
| 刪除 | 刪除對話 | `delete_scope` 針對單一使用者，或刪除儲存區 | 您的程式碼 |

使用記憶功能保存代理程式 <em>習得的</em> 個人相關事實。使用 Foundry IQ 或 AI Search 管理精選的
公司知識，並使用檔案搜尋功能搜尋使用者自己的文件。

### 技能、工具與 MCP 的差異

| | 工具或 MCP 伺服器 ([課程 6](../lesson-6-toolbox/README.md)) | 技能 (本課程，預覽版) |
|---|---|---|
| 內容 | 可呼叫的端點，用來 <em>執行</em> 某項操作 | 包含一個 `SKILL.md` 的資料夾，用來告訴模型 <em>如何</em> 執行某項操作 |
| 版本管理 | 工具箱版本 | 不可變更的技能版本，以及可移動的預設版本 |
| 執行程式碼 | 是，在伺服器上執行 | 否，這是指示 (以及選用的參考檔案) |

技能可固定在使用 Microsoft Copilot harness 的提示代理程式上 (預覽版)，附加至
工具箱，或下載至代理程式專案。

## 2. 記憶

### 建立嵌入部署

記憶儲存區需要嵌入部署。請在 Foundry 帳戶中建立一個 (部署位於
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

複製 `.env.example`、填入資料並匯出。以下是一個工作階段的範例：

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

`setup` 會使用您的聊天模型和嵌入模型建立記憶儲存區 (`MemoryStoreDefaultDefinition` ，並啟用使用者設定檔和聊天摘要，
再建立提示代理程式) 並使用 `MemorySearchPreviewTool`。此工具的
範圍為 `{{$userId}}`，Foundry 會從您每次呼叫時傳送的 `x-memory-user-id` 標頭填入此值。

`demo` 會執行三段對話：

1. Alice 表示自己是素食者，喜歡深焙咖啡，並使用 Python 工作。
2. 指令碼會等待 <strong>一次</strong> (預設為 70 秒) ，因為擷取作業是非同步的，且會經過防抖處理
   `update_delay`.
3. 接著以全新對話詢問 Alice 要點什麼。代理程式會想起她的相關事實。
4. 再以一段與 Bob 的新對話詢問相同問題。代理程式對他一無所知。

觀察到的輸出 (（已縮短）):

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

五個項目包含個人資料事實、聊天摘要，以及兩項 <em>程序性</em> 項目，內容是 (習得的
指示)。程序性記憶預設為啟用，因此預期會有多於您輸入的事實。

### 隱私與安全性

- 記憶儲存區會保存個人資料。請告知使用者保存了哪些資料，並提供刪除方式
  (`delete_scope` （依使用者而定）；刪除儲存區後便無法復原).
- 使用 `user_profile_details` 排除敏感資料，並使用 `default_ttl_seconds` (建立時設定的)
  值自動到期。
- 提示注入可能會污染記憶。請使用 Content Safety 並進行對抗性測試。
- 限制：每個儲存區最多 100 個範圍，每個範圍最多 10,000 個記憶項目。不支援 VNet。

## 3. 技能

此資料夾中的兩個技能版本為 `skills/dev-onboarding/v1` 和 `v2`。第 2 版新增了
強制性的安全訓練步驟。每個資料夾都有一個 `SKILL.md` ，內含 `name` 和 `description` 前置
資料 (兩者都不加引號；名稱只能使用小寫字母、數字和連字號，最多 64 個字元).

### 使用 azd

命令群組名稱是 `azd ai skill` (單數形式)。前置資料中的 `name` 必須與技能名稱相同，
因此請使用資料夾副本，且其 `name` 須與您建立的技能相符。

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
預設版本切回舊版以供復原。

### 使用 SDK

`manage_skill.py` 使用 `project.beta.skills`。它會將資料夾壓縮成 zip 檔 (並將 `SKILL.md` 放在封存檔
根目錄)，檢查名稱，然後上傳。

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

上傳版本也會將它設為預設版本，因此若要復原，請執行 `default` 。

### 附加至代理程式並提出問題

附加技能需要支援 Microsoft Copilot harness 的區域和專案 (預覽版)。請固定一個
版本，這樣即使預設版本變更，代理程式也不會跟著變動：

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

回覆遵循了技能檢查清單，包括第 2 版的安全步驟。Harness 代理程式
只能透過自己的代理程式端點存取，而且每次呼叫都需要一段對話；這些需求由
`ask` 處理。

## 4. 清除資源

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

| 症狀 | 修正方式 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 使用 `--sku-name GlobalStandard`. |
| Alice 的第二次工作階段沒有回想起內容 | 擷取作業是非同步的。請等待超過 `MEMORY_UPDATE_DELAY`，或調高 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 發生驗證錯誤 | azd 使用自己的登入狀態：請執行 `azd auth login`。SDK 指令碼使用 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` 做為 `manage_skill.py ask` 。 |
| `conversation parameter is required` | 先建立對話，並傳入其 ID。 |
| 技能上傳遭拒 | 不加引號的 `name` 和 `description`，名稱與技能名稱相同，檔案最多 512 個。 |

## 驗證項目

**即時 (2026 年 12 月 10 日，臨時專案，美國北中部):** 建立嵌入部署、
記憶儲存區和代理程式；確認單一使用者可跨對話回想內容，且另一位使用者的資料受到隔離；
`search_memories`, `delete_scope`、儲存區和代理程式刪除；使用 SDK 建立技能、建立第二個版本、列出
版本、切換預設版本、附加至 Copilot harness 代理程式、一次 `ask`，並刪除；嵌入
部署刪除。

**未經即時驗證:** 這些 `azd ai skill` 命令 (在測試
環境中 azd 驗證失敗，因此僅根據 CLI 說明離線檢查), `azd ai skill download`，以及
將技能附加至工具箱。

**離線:** `tests/test_memory_and_skills.py` 檢查技能前置資料和版本、README
中的命令，以及範例輔助程式；未連線至網路。

## 來源

- [Foundry Agent Service 中的記憶](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [建立及使用記憶](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [技能](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [搭配 Copilot harness 使用工具和技能](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [模型退役時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 格式](https://agentskills.io)

## 後續步驟

返回 [課程 5](../lesson-5-hosted-agents-production/README.md) 以了解對話儲存，或
前往 [課程 6](../lesson-6-toolbox/README.md) 以管理工具並將技能附加至工具箱。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->