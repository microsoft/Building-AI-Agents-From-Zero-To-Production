# 變更記錄

所有關於 **由零開始構建 AI 代理至正式環境** 的重要變更均記錄於此。

格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
為基礎。本課程是持續更新的課程內容，而非有版本號的軟件套件，因此各項目會按
變更合併的日期分組，而非按語義版本號分組。

## 2026 年 12 月 10 日

- 新增 [第 8 課：在自己的 AKS 叢集上託管代理](./lesson-8-hosted-agents-on-aks/README.md)
  的 <strong>預覽版</strong> 自帶 AKS 選項。內容涵蓋何時選用此選項、共用的操作
  模式與身分識別、預覽版的限制 (包括不支援部署原始碼，因此必須使用
  容器映像)、網絡與權限，以及部署、呼叫和監察
  教學流程。課程包括一個以容器為基礎的範例代理，並使用 `azure.yaml` ，以及
  `agentHosting`離線 `aks_preflight.py` 工具，用來檢查 AKS 叢集是否符合
  已記錄的要求。亦加入新的 `aks-hosted-agents` 技能和離線測試。
  範例代理及其容器映像已在 AKS 以外的實際 `gpt-5.1` 部署中執行。
  叢集佈建、部署至 AKS 及監察步驟均依照 Microsoft Learn 和官方
  範例，但未有端對端執行，因為這些步驟需要啟用預覽功能的訂閱，以及
  需付費的 Kata 節點。
- 新增 [已儲存提示代理及 Microsoft Copilot harness 實驗室](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較有版本控制的提示定義、每個對話都有獨立
  檔案工作區的預覽版 harness，以及現有的託管 Python 執行環境。harness 範例支援讀取及/寫入檔案
  但不啟用 shell 命令、網頁擷取或子代理。
- 更新可執行範例，改用相容且固定版本的 SDK 元件。修正 DevUI 註冊、
  向量儲存庫索引、評估輸入、託管部署、ChatKit 對話重播、
  已驗證的 Toolbox 探索及 A2A 請求/回應處理。
- 擴充 [課程 CI](./README.md#validate-the-samples) 測試範圍，由位元組編譯和變更文件
  連結擴展至執行階段合約測試、前端檢查、會啟動第 4 課託管代理和第 8 課 AKS 代理的
  容器建置、azd 定義檢查，以及所有持續維護的 Markdown 文件。
  提取要求和每週執行均毋須 Azure 憑證。另設手動煙霧測試，可
  以現有的託管部署、預設提示部署或受管理 harness 部署為目標。GitHub Actions
  工作流程均以 actionlint 檢查，包括第 13 課的部署和評估範本。
  首次由 GitHub 託管的執行發現兩個本機執行未能發現的缺陷：lychee 0.24 重新封裝了
  其封存檔，因此連結檢查器改用 `lychee-action` 2.9.0，而容器探測
  現在會在任何連線錯誤時重試，因為在容器內的伺服器開始接聽之前，Linux 上的 Docker 會重設已發佈連接埠的連線。
  。
- 將 Dependabot 的涵蓋範圍由 GitHub Actions 擴展至七組固定版本的 Python 套件需求、ChatKit
  前端和容器基礎映像。更新會整理成每週提取要求，並在
  七天冷卻期後提出，讓課程驗證工作流程先測試更新，再將其合併。
- 將已驗證的工具鏈更新至 **azd 1.40.2** 及 **Foundry agents extension 1.3.1**
  (（先前的版本）。 `1.0.0-beta.22`)提取要求會測試這些固定版本。每週執行亦會測試
  最新的 azd 和 `azd ext install microsoft.foundry`，即課程教學採用的安裝方式
  ，確保上游新版本會先在此顯示，再提供給學員。該
  `microsoft.foundry` 套件不包括 Beta evaluations extension
  (`azure.ai.evaluations`（由 `azd ai eval`) 使用），也不包括 Beta dataset extension
  (`azure.ai.dataset`（由 `azd ai dataset`)使用）；需要這些擴充功能的課程會明確安裝它們。
  一次全新安裝測試顯示，第 9 課清理步驟中的資料集命令，在固定該擴充功能之前未能通過
  文件檢查。
- 新增離線儲存庫合約測試 (`tests/test_repository_contracts.py`)。以刻意損壞的資訊清單執行 CI
  檢查後發現，該工具 `azd ai agent doctor --local-only` 不會
  驗證是否存在程式碼部署進入點，因此測試會檢查每個 azd 定義的專案
  資料夾、進入點、Dockerfile 和已記錄的變數。如果測試套件未有
  接入 CI，測試亦會失敗；此外還會掃描原始碼，查找已停用模型、舊版用戶端，以及即時識別碼或密碼。
  已確認每條規則在加入違規項目後都會失敗，而且不會列印相符的值。
- 新增文件檢查 `.github/scripts/check_azd_docs.py`，用來解析 `azd` Markdown 範例和 GitHub Actions
  區塊中的命令，並根據已安裝 CLI 的 `run:` 檢查這些命令 `--help`；遇到
  未知子命令或旗標時便會失敗。CI 會使用固定在
  `.github/azd-extensions.txt`中的擴充功能版本執行檢查；每週亦會使用最新版本執行，確保重新命名的旗標能在
  學員遇到之前被發現。最後一次本機執行使用全新的 azd 設定，當中只安裝了
  固定版本的擴充功能，檢查了 337 個命令 (，涵蓋 64 個不同的) 項目，沒有發現過時命令。較早前，一份
  預先加入六個錯誤的文件中，六個錯誤均被報告。
- 記錄模型生命週期並新增每週防護檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日退役，而 `gpt-5.1` 將於 2027 年 7 月 13 日退役，因此根目錄 README 和 `AGENTS.md` 現在均已註明，並
  說明如何轉用較新模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  退役時間表，找出來源中提及的所有模型，並在退役前 180 天發出警告、前 60 天令檢查失敗。
  此檢查按每週排程執行，而非在提取要求時執行。課程中的模型
  本身沒有變更，仍須在上述日期前作出決定。
- 已在即時 Microsoft Foundry 專案上執行第 1 至 7 課 (`gpt-5.1`) 並修正過程中發現的問題。
  第 7 課的用戶端現在會先讀取 A2A Agent Card，才呼叫伺服器；伺服器亦不再
  重複最後答案。第 4 課託管代理首次進行即時煙霧測試時，曾回應離題要求，因此已收緊其範圍指示，完整煙霧測試集現已全部通過。另有一個
  第 2 課範例需要個人 GitHub 權杖，因此未有執行；第 5 課自帶
  儲存空間和能力主機步驟亦未有在即時環境執行。
  。
- 新增 [第 9 課：代理最佳化器](./lesson-9-agent-optimizer/README.md) (預覽版)，包括
  由評估結果驅動的最佳化及候選方案審核循環。實際測試中勝出的方案提升了量度分數，
  但過度配合小型資料集，因此課程要求使用前先進行保留資料評估。
- 新增 [第 10 課：例行工作](./lesson-10-routines/README.md) (預覽版)，包括排程及
  事件觸發的代理執行、執行記錄、生命週期管理及清理。一次性及每五分鐘執行的
  cron 例行工作已在即時環境測試；事件觸發流程仍有記錄，但未經驗證。
- 新增 [第 11 課：語音代理](./lesson-11-voice-agents/README.md)，涵蓋 GA 版受管理語音
  流程，以及即時通訊、電話和相關功能的預覽版限制。文字輸入和 WAV
  用戶端已在即時環境測試；全新 `azd deploy` 安裝和麥克風輸入仍未經驗證。
- 新增 [第 12 課：正式環境監察](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 和持續評估。最後一次篩選後的執行記錄、用量和
  錯誤查詢已在即時環境重新執行，而且只計算一次伺服器端代理跨度。
- 新增 [第 13 課：代理的 CI/CD](./lesson-13-agent-cicd/README.md)，包括 GitHub Actions 範本
  ，用於離線提取要求檢查、預備環境煙霧測試、評估閘門、推廣和回復。
  這些命令已在臨時專案上重播；GitHub 託管的執行和
  `azd pipeline config` 均未執行。
- 新增 [第 14 課：記憶與技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除及有版本控制的可重用技能。
  SDK 工作流程已在即時環境測試； `azd ai skill` CLI 操作仍未經驗證。

## 2026 年 12 月 2 日

### 新增
- <strong>選擇代理類型</strong> 至第 1 課：Foundry 提示代理、語音提示代理和託管代理；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式代理和自訂引擎代理；以及
  Microsoft Copilot harness 作為執行階段選項，而非另一種代理類型。
- 在第 4 至 7 課加入簡短連結，說明 Developer Onboarding Agent 為何使用託管
  代理、工具箱如何涵蓋不同代理類型，以及內置子代理與網絡 A2A 對等代理有何分別。
- 在第 5 課加入正式環境比較、執行階段治理清單項目和情境分類練習，
  並在每課加入最新的來源連結。

### 變更
- 根據 Microsoft 文件驗證更新內容，日期為 **2026 年 12 月 2 日**. Microsoft
  Foundry 中的 Copilot harness 仍屬 **(預覽版)**, ，選擇只限建立時進行，不支援
  自帶模型，亦不建議用於正式環境。
- 區分 Copilot Studio 的升級 **(預覽版)**, （會從
  標準代理建立新的 harness 代理）與 Foundry 僅限建立時選用的執行階段選項。
- 修正舊版指引： **Azure AI User → Foundry User**, 免費/持續追蹤 →
  須明確設定的遙測（可能產生費用）、遷移進行中 → 已完成遷移的範例，以及 Code Interpreter 聲稱 → 已發布的純模型編碼範例。
  。
- 將私人網絡與基本/標準儲存空間選項分開說明：自帶虛擬網絡
  兩者均支援。保留託管代理與能力主機的區別。
- 將較早的 Toolbox SDK 摘錄標示為歷史或示例內容，並連結至現行管理
  指引，且不更改程式碼範例或固定版本的相依項目。亦澄清遷移指南記錄的是 7 月的 SDK 簽章，而非目前的相依項目版本。
  。
- 以代理類型概覽取代根目錄 README 中尚待填寫的未來託管選項佔位內容，並將 GitHub Models 退役指引改為過去式。
  。
- 修復已遷移的 ChatKit 和 A2A 資源連結，改為連結 Learn MCP 文件而非其程式化端點，並移除第 4 課中不存在的實施計劃項目。
  。

### 已棄用 / 已移除
- **Foundry 宣告式工作流程 (預覽版) 已於 2026 年 12 月 1 日退役.** 請使用以程式碼為基礎的
  協調方式，並在託管代理中採用 Microsoft Agent Framework。此變更並不代表 Agent
  Framework 工作流程已退役。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，並非服務變更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>供公開分享的儲存庫整理</strong> ——加強 `.gitignore` ，並設有專屬的
  Python / notebooks / secrets / OS 區段 (環境檔案變體 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同時保留所有 `*.env.example`
  受版本控制的檔案。新增本 `CHANGELOG.md`文件、 `AGENTS.md` 貢獻者/代理指南及課程技能
  檔案。

### 變更
- 為公開分享作好儲存庫準備：從已發布文件中清除個人及即時環境識別資料
  (（帳戶、專案、資源群組和身分識別名稱），) 並將內部
  現代化/差距分析報告移出儲存庫； (供學員閱讀的摘要則放在此
  變更記錄中。).

## [2026 Foundry modernisation]

全面更新技術內容、術語和課程內容，使課程與
**Microsoft Foundry 2026** 平台一致。請參閱 `MIGRATION-GUIDE.md` 程式碼層面的遷移詳情。

### 新增
- **第 5 課——正式環境託管代理** (`lesson-5-hosted-agents-production/`)：託管代理與
  能力主機、自帶 Cosmos DB / 儲存空間、 / AI Search、記憶和執行緒持續性、
  託管 MCP 核准工作流程，以及治理清單。
- **第 6 課——Microsoft Toolbox** (`lesson-6-toolbox/`)：工具只需定義一次，並由
  中央管理；另有可執行的使用範例 (`toolbox_agent.py`) ，透過
  單一 MCP 端點連接工具箱。
- **第 7 課——多代理與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  代理對代理 (A2A) 通訊協定 (`a2a_server.py`) 公開代理，並將遠端代理作為對等代理使用
  (`a2a_client.py`)。已完成即時端對端驗證。
- <strong>任務推薦代理</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存庫設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存庫
  ，供員工搜尋代理使用；該儲存庫 (先前有提及，但一直缺失。).
- **CI 冒煙測試 + 靜態檢查閘門** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 以及 markdown-link-check，適用於每個 PR/及推送；另一個 `smoke` 工作會執行 AI Smoke Test
  動作，針對已部署的託管代理程式 (OIDC， `workflow_dispatch`).
- <strong>先決條件及設定指引</strong> 已加入每個課程及根目錄 README
  (Python 3.12+ `az login`、模型指引、成本及清理).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 已變更
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 整個課程中。
- **SDK 遷移** 遷移至目前的 Microsoft Agent Framework 介面——範例現使用
  `agent-framework` `1.2.0` 配合 `FoundryChatClient` 以及 **Responses API**, 取代了
  較早的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依套件版本</strong>: `requirements.txt` 現已固定版本 `agent-framework`, `agent-framework-foundry`
  及相關套件，而不再安裝未固定版本的預發行套件，令範例可重現。
- <strong>環境變數</strong> 已在以下位置保持一致： `deploy.py`, `agent.yaml`, `main.py` 以及
  `.env.example` 檔案。
- README 架構圖及代理程式/情境目錄已改寫，以配合已發布的程式碼。

### 已修正
- 已修正根目錄 README 中指向 Lesson 4 的失效連結 (`lesson-4-agentdeployment`).
- 已撰寫原本空白的 Lesson 3 README (評估 + 可觀測性).
- 已取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，應用於
  learning-recommendation 代理程式。

### 已棄用 / 已移除
- 已移除所有對已退役 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現使用
  **gpt-5.1**; 編碼範例使用 **gpt-5-codex**.
- 已記錄 **GitHub Models** 將於 (2026 年 7 月 30 日)；課程透過 Microsoft Foundry 提供所有模型
  ，而且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->