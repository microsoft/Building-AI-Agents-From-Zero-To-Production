# 變更紀錄

所有重要變更 **從零到正式環境打造 AI 代理程式** 都記錄於此。

此格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非具版本號的軟體套件，因此變更項目會依
變更發布日期分組，而非依語意版本號分組。

## 2026 年 12 月 10 日

- 新增 [第 8 課：在自己的 AKS 叢集上託管代理程式](./lesson-8-hosted-agents-on-aks/README.md)
  的 <strong>預覽版</strong> 自備 AKS 選項。內容涵蓋何時選擇此選項、共用的操作
  模式和身分識別、預覽版限制 (包括無法部署原始程式碼，因此必須使用
  容器映像)，以及網路和權限，並逐步示範部署、呼叫和監控。
  操作流程。內容包含一個以容器為基礎的範例代理程式，並搭配 `azure.yaml` 使用
  `agentHosting`的離線 `aks_preflight.py` 工具，可依據
  記載的需求檢查 AKS 叢集。另新增 `aks-hosted-agents` 技能和離線測試。
  範例代理程式及其容器映像已在 AKS 以外的即時 `gpt-5.1` 部署中執行。
  叢集佈建、部署至 AKS 和監控會依循 Microsoft Learn 與官方
  範例進行，但未端對端執行，因為這些步驟需要啟用預覽功能的訂用帳戶以及
  需計費的 Kata 節點。
- 新增 [已儲存提示的代理程式和 Microsoft Copilot harness 實驗室](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較版本化的提示定義、每個對話都有個別
  檔案工作區的預覽版 harness，以及現有的託管 Python 執行階段。harness 範例啟用檔案讀取/和寫入
  功能，但不啟用 Shell 命令、網頁擷取或子代理程式。
- 更新可執行範例，改用相容且固定版本的 SDK 元件。修正 DevUI 註冊、
  向量儲存索引、評估輸入、託管部署、ChatKit 對話重播、
  已驗證的 Toolbox 探索和 A2A 要求/回應處理。
- 擴充 [課程 CI](./README.md#validate-the-samples) 涵蓋範圍，從位元組碼編譯和變更文件
  連結，擴充至執行階段合約測試、前端檢查、會啟動第 4 課託管代理程式和第 8 課 AKS 代理程式的容器建置、
  azd 定義檢查，以及所有維護中的 Markdown 文件。
  提取要求和每週執行都不需要 Azure 認證。個別的手動煙霧測試可
  指定現有的託管、預設提示或受控 harness 部署。GitHub Actions
  工作流程會以 actionlint 檢查語法，包括第 13 課的部署和評估範本。
  首次由 GitHub 託管的執行發現兩個本機執行未能發現的缺陷：lychee 0.24 重新封裝了
  其封存檔，因此連結檢查工具改用 `lychee-action` 2.9.0；容器探測
  現在會在發生任何連線錯誤時重試，因為 Linux 上的 Docker 會在容器內的伺服器開始接聽前，重設對已發布連接埠的連線。
  。
- 將 Dependabot 的範圍從 GitHub Actions 擴充至七組固定版本的 Python 需求套件、ChatKit
  前端和容器基礎映像。更新會在七天冷卻期後彙整成每週提取要求，讓課程驗證工作流程在合併前測試更新。
  。
- 將經驗證的工具鏈更新為 **azd 1.40.2** 和 **Foundry agents extension 1.3.1**
  (（先前版本）。 `1.0.0-beta.22`)提取要求會測試這些固定版本。每週執行也會測試
  最新版 azd 和 `azd ext install microsoft.foundry`，這是課程所
  教導的安裝方式，因此上游新版本會在學員使用前先顯示於此處。
  `microsoft.foundry` 套件不包含 Beta evaluations extension
  (`azure.ai.evaluations`，此擴充功能用於 `azd ai eval`) ；也不包含 Beta dataset extension
  (`azure.ai.dataset`，此擴充功能用於 `azd ai dataset`)；需要這些擴充功能的課程會明確安裝它們。
  乾淨安裝執行顯示，第 9 課清除作業中的資料集命令，在固定該擴充功能前無法通過
  文件檢查。
- 新增離線存放庫合約測試 (`tests/test_repository_contracts.py`)。將 CI
  檢查套用至刻意設為有問題的資訊清單後，發現 `azd ai agent doctor --local-only` 並
  不會驗證程式碼部署的進入點是否存在，因此測試會檢查每個 azd 定義中的專案
  資料夾、進入點、Dockerfile 和文件所列的變數。若測試套件未
  納入 CI，也會導致測試失敗；此外還會掃描原始碼，找出已淘汰的模型、舊版用戶端，以及即時識別碼或密鑰。
  每項規則都已確認：在植入違規項目時會測試失敗，而且不會輸出符合的值。
- 新增文件檢查 `.github/scripts/check_azd_docs.py`，會解析 `azd` Markdown 範例和 GitHub Actions
  區塊中的命令，並以已安裝 CLI 的 `run:` 內容進行比對；若 `--help`遇到
  未知的子命令或旗標，就會失敗。CI 會使用
  `.github/azd-extensions.txt`中固定的擴充功能版本執行此檢查；每週也會使用最新版本執行，因此旗標更名能在
  學員遇到問題前被發現。最後一次本機執行使用乾淨的 azd 設定，其中僅安裝了
  固定版本的擴充功能，檢查了 337 個命令 (涵蓋 64 個不同的) 命令，沒有發現過時命令。先前一次探測
  文件中植入的六個錯誤，也全部都被回報。
- 記錄模型生命週期並新增每週檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日淘汰，並列出 `gpt-5.1` 將於 2027 年 7 月 13 日淘汰，因此根目錄 README 和 `AGENTS.md` 現在都會說明此事，並
  說明如何改用較新的模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  淘汰時程，找出原始碼中提及的每個模型，並在淘汰前 180 天發出警告、前 60 天判定失敗。
  此檢查會依每週排程執行，而非在提取要求時執行。課程使用的
  模型本身並未變更，仍須在這些日期之前做出決定。
- 在即時 Microsoft Foundry 專案中執行第 1–7 課 (`gpt-5.1`) 並修正發現的問題。
  第 7 課的用戶端現在會在呼叫伺服器前讀取 A2A Agent Card，而伺服器也不再
  重複提供最終答案。第 4 課託管代理程式的首次即時煙霧測試，對離題要求作出回應，因此已收緊其範圍指示，現在整套煙霧測試皆可通過。另有一個
  第 2 課範例需要個人 GitHub 權杖，因此未執行；第 5 課的自備
  儲存體和能力主機步驟也未在即時環境中執行。
  。
- 新增 [第 9 課：代理程式最佳化工具](./lesson-9-agent-optimizer/README.md) (預覽版)，包含
  以評估為導向的最佳化和候選項目審查循環。即時測試中勝出的版本提升了測量分數，
  但對小型資料集過度擬合，因此課程要求使用前先以保留資料進行評估。
- 新增 [第 10 課：例行工作](./lesson-10-routines/README.md) (預覽版)，涵蓋排程和
  事件觸發的代理程式執行、執行歷程記錄、生命週期管理和清除作業。一次性和每五分鐘執行的
  cron 例行工作已在即時環境中測試；事件觸發路徑僅有文件說明，尚未驗證。
- 新增 [第 11 課：語音代理程式](./lesson-11-voice-agents/README.md)，涵蓋 GA 受控語音
  路徑，以及 realtime、電話服務和相關功能的預覽版限制。文字輸入和 WAV
  用戶端已在即時環境中測試；乾淨的 `azd deploy` 和麥克風輸入尚未驗證。
- 新增 [第 12 課：正式環境監控](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 和持續評估。已在即時環境中重新執行最後的篩選執行項目、容量和
  錯誤查詢，並確認伺服器端代理程式跨度只會計算一次。
- 新增 [第 13 課：代理程式 CI/CD](./lesson-13-agent-cicd/README.md)，包含 GitHub Actions 範本
  ，用於離線提取要求檢查、預備環境煙霧測試、評估閘道、升級和復原。
  這些命令已在一次性專案中重播；未執行 GitHub 託管的工作流程，也未執行
  `azd pipeline config` 。
- 新增 [第 14 課：記憶和技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除和版本化的可重複使用技能。
  SDK 工作流程已在即時環境中測試； `azd ai skill` CLI 操作尚未驗證。

## 2026 年 12 月 2 日

### 新增
- <strong>代理程式類型的選擇</strong> 於第 1 課：Foundry 提示、語音提示和託管代理程式；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式代理程式和自訂引擎代理程式；以及
  Microsoft Copilot harness 是執行階段選項，而非另一種代理程式類型。
- 第 4–7 課新增精簡銜接內容，說明 Developer Onboarding Agent 為何使用託管
  代理程式、工具箱如何跨代理程式類型運作，以及內建子代理程式與透過網路連線的 A2A 對等代理程式有何不同。
- 第 5 課新增正式環境比較、執行階段治理檢查清單項目和情境分類練習，
  並在每一課加入最新來源連結。

### 變更
- 依據截至 **2026 年 12 月 2 日的 Microsoft 文件驗證更新內容。**. Microsoft
  Foundry 中的 Copilot harness 仍處於 **(預覽版)**, ，只能在建立時選取，不支援
  自備模型，也不建議用於正式環境。
- 區分 Copilot Studio 的升級 **(預覽版)**, （會從
  標準代理程式建立新的 harness 代理程式）與 Foundry 僅能在建立時選擇的執行階段選項。
- 修正過時的指引： **Azure AI User → Foundry User**, 免費/永遠啟用的追蹤 →
  明確設定的遙測資料（可能產生費用）、遷移進行中 → 已完成
  遷移的範例，以及 Code Interpreter 說明 → 已發布的僅限模型編碼範例。
- 將私人網路與基本的/標準儲存體選項區分開來：自備虛擬網路
  兩者皆支援。保留託管代理程式與能力主機之間的區別。
- 將先前的 Toolbox SDK 摘錄標示為歷史內容或示意範例，並連結目前的管理
  指引，但不變更程式碼範例或固定的相依性。釐清遷移指南記錄的是 7 月的 SDK 簽章，而非目前的相依性版本。
  。
- 將根目錄 README 中關於未來託管選項的佔位文字，替換為代理程式類型概覽，並
  將 GitHub Models 淘汰指引改為過去式。
- 修復已移動的 ChatKit 和 A2A 資源連結，改為連結 Learn MCP 文件而非其
  程式化端點，並移除第 4 課中不存在的實作計畫項目。

### 已淘汰 / 已移除
- **Foundry 宣告式工作流程 (預覽版) 已於 2026 年 12 月 1 日淘汰.** 請在託管代理程式中使用以程式碼為基礎的
  協調流程，並採用 Microsoft Agent Framework。這不會使 Agent
  Framework 工作流程淘汰。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，而非服務變更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>供公開分享的存放庫衛生措施</strong> — 強化 `.gitignore` ，並新增專屬的
  Python / 筆記本 / 密鑰 / 作業系統區段 (env-file 變體 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同時保留所有 `*.env.example`
  追蹤中的檔案。新增本 `CHANGELOG.md`變更紀錄、一份 `AGENTS.md` 貢獻者/代理程式指南，以及課程技能
  檔案。

### 變更
- 為公開分享做好存放庫準備：清除已發布文件中的個人識別資訊和即時環境識別資訊
  (（包括帳戶、專案、資源群組和身分識別名稱）) ，並將內部
  現代化/差距分析報告移出存放庫； (面向學員的摘要則保留於此
  變更紀錄。).

## [2026 Foundry modernisation]

全面更新技術內容、術語和課程架構，使課程符合
**Microsoft Foundry 2026** 平台。程式碼層級的遷移詳細資訊請參閱 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 課 – 正式環境託管代理程式** (`lesson-5-hosted-agents-production/`)：託管代理程式與
  能力主機、自備 Cosmos DB / 儲存體 / AI Search、記憶和執行緒持續性、
  託管 MCP 核准工作流程，以及治理檢查清單。
- **第 6 課 – Microsoft Toolbox** (`lesson-6-toolbox/`)：工具定義一次即可集中管理，
  另附可執行的使用範例 (`toolbox_agent.py`) ，透過
  單一 MCP 端點連接工具箱。
- **第 7 課 – 多代理程式與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  代理程式對代理程式 (A2A) 通訊協定公開代理程式 (`a2a_server.py`) ，並將遠端代理程式作為對等代理程式使用
  (`a2a_client.py`)。已完成即時端對端驗證。
- <strong>任務建議代理程式</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  以 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存
  ，供員工搜尋代理程式使用；該代理程式 (先前有提及，但缺少對應檔案。).
- **CI 冒煙測試 + 靜態檢查閘門** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 並在每個 PR 上執行 markdown-link-check/推送；另一個 `smoke` 工作會執行 AI Smoke Test
  action，針對已部署的託管代理程式 (OIDC， `workflow_dispatch`).
- <strong>先決條件與設定指南</strong> 已新增至每堂課及根目錄 README
  (Python 3.12 以上版本、 `az login`、模型指南、成本與清理).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更內容
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已套用至整個課程。
- **SDK 遷移** 至目前的 Microsoft Agent Framework 介面 — 範例現在使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 以及 **Responses API**, 取代
  先前的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依套件版本</strong>: `requirements.txt` 現在會固定 `agent-framework`, `agent-framework-foundry`
  及相關套件的版本，而非安裝未固定版本的預發行版，讓範例可重現。
- <strong>環境變數</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 及
  `.env.example` 檔案中保持一致。
- README 架構圖與代理程式/情境目錄已改寫，以符合實際發布的程式碼。

### 修正
- 修正根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 撰寫先前內容空白的第 3 課 README (評估 + 可觀測性).
- 取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式於
  學習建議代理程式中。

### 已棄用 / 已移除
- 移除所有對已停用的 **GPT-4o / GPT-4.1** 模型的使用。聊天與評估範例現在使用
  **gpt-5.1**; 程式設計範例使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 即將停用 (2026 年 7 月 30 日)；本課程透過所有模型提供服務
  透過 Microsoft Foundry，且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->