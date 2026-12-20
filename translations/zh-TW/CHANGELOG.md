# 變更記錄

《 **從零到正式環境打造 AI 代理程式** 》的所有重要變更都記錄於此。

格式參照 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非有版本號的軟體套件，因此變更項目會依
變更發布日期分組，而不是依語意版本號分組。

## 2026 年 12 月 11 日

- 更新公開 dev container 的基礎映像檔至
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`，同時保留課程的
  Python 3.12 執行階段，並明確指定映像檔的主版本。
- 新增 CI 測試，建置完整的 dev container、執行其設定命令、
  檢查相依套件並以非 root `vscode` 使用者身分執行根目錄的測試套件。
  新增離線契約測試，確保映像檔更新不會在未更新課程 CI 矩陣的情況下，悄悄變更 Python
  版本。

## 2026 年 12 月 10 日

- 新增 [課程 8：在自己的 AKS 叢集上託管代理程式](./lesson-8-hosted-agents-on-aks/README.md)
  ，介紹 <strong>預覽版</strong> 自備 AKS 選項。內容涵蓋何時選用此方案、共用的操作
  模式與身分識別、預覽版的限制 (（包括無法部署原始程式碼，因此需要
  容器映像檔)）、網路與權限，以及部署、呼叫和監控
  逐步指南。課程包含以容器為基礎的範例代理程式，使用 `azure.yaml` ，並搭配
  `agentHosting`，以及離線 `aks_preflight.py` 工具，用來檢查 AKS 叢集是否符合
  文件所列的需求。另附 `aks-hosted-agents` 技能與離線測試。
  範例代理程式及其容器映像檔已在 AKS 以外的即時 `gpt-5.1` 部署環境中執行。
  叢集佈建、部署至 AKS 及監控依循 Microsoft Learn 與官方
  範例，並未進行端對端測試，因為這些步驟需要啟用預覽功能的訂用帳戶及
  需付費的 Kata 節點。
- 新增 [已儲存提示的代理程式與 Microsoft Copilot harness 實驗室](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較版本化的提示定義、每段對話使用個別
  檔案工作區的預覽版 harness，以及既有的託管 Python 執行階段。Harness 範例啟用檔案讀取/與寫入
  功能，但不啟用 Shell 命令、網頁擷取或子代理程式。
- 將可執行範例更新為相容且固定版本的 SDK 元件。修正 DevUI 註冊、
  向量儲存索引、評估輸入、託管部署、ChatKit 對話重播、
  已驗證的 Toolbox 探索及 A2A 要求/回應處理。
- 擴充 [課程 CI](./README.md#validate-the-samples) 涵蓋範圍，從位元組碼編譯與變更文件的
  連結檢查，擴充至執行階段契約測試、前端檢查、可啟動課程 4 託管代理程式
  與課程 8 AKS 代理程式的容器建置、azd 定義檢查，以及所有維護中的 Markdown 文件。
  提取要求與每週執行不需要 Azure 認證。另有獨立的手動冒煙測試，可
  指定現有的託管部署、預設提示部署或受管理 harness 部署。GitHub Actions
  工作流程會使用 actionlint 進行 lint 檢查，包括課程 13 的部署與評估範本。
  第一次由 GitHub 託管的執行發現兩個本機執行無法發現的缺陷：lychee 0.24 重新封裝了
  其封存檔，因此連結檢查器改用 `lychee-action` 2.9.0；容器探測
  現在會在任何連線錯誤時重試，因為 Linux 上的 Docker 會在容器內的伺服器開始接聽之前，重設連至已發布連接埠的連線。
  。
- 將 Dependabot 的涵蓋範圍從 GitHub Actions 擴大至七組固定版本的 Python 需求、ChatKit
  前端與容器基礎映像檔。更新會在七天冷卻期後，合併為每週提取要求，讓課程驗證工作流程先測試再合併。
  。
- 將已驗證的工具鏈更新至 **azd 1.40.2** 與 **Foundry agents extension 1.3.1**
  (（先前版本）。 `1.0.0-beta.22`)提取要求會測試這些固定版本。每週執行也會測試
  最新的 azd 與 `azd ext install microsoft.foundry`，也就是課程
  教學的安裝方式，因此新的上游版本會先出現在這裡，再提供給學員。
  `microsoft.foundry` 套件不包含 Beta evaluations extension
  (`azure.ai.evaluations`，課程 `azd ai eval`) 或 Beta dataset extension
  (`azure.ai.dataset`使用； `azd ai dataset`)需要這些擴充功能的課程會明確安裝它們。
  乾淨安裝測試發現，課程 9 清理步驟中的資料集命令，在固定該擴充功能之前，無法通過
  文件檢查。
- 新增離線儲存庫契約測試 (`tests/test_repository_contracts.py`)。使用刻意損毀的資訊清單執行 CI
  檢查後發現， `azd ai agent doctor --local-only` 並
  不會驗證是否存在程式碼部署的進入點，因此測試會檢查每個 azd 定義的專案資料夾、
  進入點、Dockerfile 與文件中說明的變數。若測試套件未納入 CI，測試也會失敗，並掃描原始碼中的已淘汰模型、舊版用戶端，以及即時識別碼或秘密。
  。
  每項規則都已透過植入違規項目確認能使測試失敗，且不會輸出相符的值。
- 新增文件檢查 `.github/scripts/check_azd_docs.py`，會解析 `azd` Markdown 範例與 GitHub Actions
  區塊中的命令，並比對已安裝 CLI 的 `run:` ，若發現 `--help`不明的子命令或旗標便會失敗。
  CI 會使用
  `.github/azd-extensions.txt`中固定的擴充功能版本執行此檢查，每週也會使用最新版本執行，因此重新命名的旗標能在學員遇到之前被發現。最後一次本機執行在乾淨的 azd 設定中，僅使用
  固定版本的擴充功能，檢查了 337 個命令
  ，涵蓋 (64 個不同的) 命令，沒有任何過時命令。先前的探測
  文件植入了六個錯誤，六個錯誤全都被回報。
- 記錄模型生命週期並新增每週防護檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日淘汰，並列出 `gpt-5.1` 將於 2027 年 7 月 13 日淘汰，因此根目錄的 README 與 `AGENTS.md` 現在都會說明此資訊，並
  解釋如何遷移至較新的模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  淘汰時程，找出原始碼提及的所有模型，並在淘汰前 180 天發出警告、
  在淘汰前 60 天失敗。此檢查會按每週排程執行，而非在提取要求時執行。課程中的模型
  本身並未變更，仍須在這些日期前決定如何處理。
- 使用即時 Microsoft Foundry 專案執行課程 1–7 (`gpt-5.1`) 並修正測試中發現的問題。
  課程 7 的用戶端現在會先讀取 A2A Agent Card，再呼叫伺服器；伺服器也不再重複
  最終答案。課程 4 託管代理程式的第一次即時冒煙測試回應了離題要求，因此其範圍指示更嚴謹，完整冒煙測試組現在也全部通過。
  一個需要個人 GitHub 權杖的課程 2 範例未執行；課程 5 的自備
  儲存體與 Capability Host 步驟也未在即時環境中執行。
  。
- 新增 [課程 9：代理程式最佳化工具](./lesson-9-agent-optimizer/README.md) (預覽版)，包含
  以評估為導向的最佳化與候選項目審查循環。即時測試中的優勝者提高了測得分數，但對小型資料集過度擬合，因此課程要求使用前先進行留出評估。
  。
- 新增 [課程 10：例行工作](./lesson-10-routines/README.md) (預覽版)，包含排程與
  事件觸發的代理程式執行、執行歷程記錄、生命週期管理及清理。已在即時環境測試單次與五分鐘一次的
  cron 例行工作；事件觸發路徑僅有文件說明，尚未驗證。
- 新增 [課程 11：語音代理程式](./lesson-11-voice-agents/README.md)，涵蓋 GA 託管語音
  路徑，以及 realtime、電話語音和相關功能的預覽版界線。已在即時環境測試輸入文字與 WAV
  用戶端；乾淨的 `azd deploy` 與麥克風輸入尚未驗證。
- 新增 [課程 12：正式環境監控](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 與持續評估。最後的篩選執行、流量及
  錯誤查詢已在即時環境重新執行，且伺服器端代理程式跨度只計算一次。
- 新增 [課程 13：代理程式的 CI/／CD](./lesson-13-agent-cicd/README.md)，提供 GitHub Actions 範本
  ，用於離線提取要求檢查、預備環境冒煙測試、評估閘道、升級與復原。
  這些命令已在臨時專案中重播；GitHub 託管的執行與
  `azd pipeline config` 均未執行。
- 新增 [課程 14：記憶體與技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除及版本化可重複使用技能。
  SDK 工作流程已在即時環境測試； `azd ai skill` CLI 操作尚未驗證。

## 2026 年 12 月 2 日

### 新增
- <strong>代理程式類型的選擇</strong> 至課程 1：Foundry 提示、語音式提示與託管代理程式；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式與自訂引擎代理程式；以及
  Microsoft Copilot harness 作為執行階段選項，而非另一種代理程式類型。
- 在課程 4–7 加入簡短說明，闡述 Developer Onboarding Agent 為何使用託管
  代理程式、工具箱如何跨越不同代理程式類型，以及內建子代理程式與網路連線的 A2A 對等代理程式有何不同。
- 在課程 5 加入正式環境比較、執行階段治理檢查項目與情境分類練習，
  並在每堂課加入最新的來源連結。

### 變更
- 依據截至 **2026 年 12 月 2 日**. 的 Microsoft 文件驗證更新內容。Microsoft
  Foundry 中的 Copilot harness 仍為 **(預覽版)**, ，只能在建立時選擇，且不支援
  自備模型，也不建議用於正式環境。
- 釐清 Copilot Studio 的升級 **(預覽版)**, 會從
  標準代理程式建立新的 harness 代理程式，並將此功能與 Foundry 僅能在建立時選擇執行階段的方式區分。
- 修正過時的指引： **Azure AI User → Foundry User**, 免費/永遠啟用追蹤 →
  明確設定且可能產生費用的遙測；遷移進行中 → 已完成遷移
  的範例；Code Interpreter 說明 → 隨附的僅限模型的程式碼範例。
- 將私人網路與基本的/標準儲存體選項分開說明：自備虛擬網路
  兩者皆支援。保留 Hosted Agent 與 Capability Host 的區別。
- 標示較早的 Toolbox SDK 摘錄為歷史內容或示例，並連結至目前的管理
  指引，但不變更程式碼範例或固定版本的相依項目。另釐清遷移指南
  記錄的是 7 月的 SDK 簽章，而非目前的相依項目版本。
- 以代理程式類型概覽取代根目錄 README 中未來託管選項的佔位內容，並
  將 GitHub Models 淘汰指引改為過去式。
- 修復已移動的 ChatKit 與 A2A 資源連結，改為連結 Learn MCP 文件而非其
  程式化端點，並移除課程 4 中不存在的實作計畫項目。

### 已淘汰 / 移除
- **Foundry 宣告式工作流程 (預覽版) 已於 2026 年 12 月 1 日淘汰.** 請改用以程式碼為基礎的
  協調流程，並在託管代理程式中使用 Microsoft Agent Framework。這不代表 Agent
  Framework 工作流程也已淘汰。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，而非服務變更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>公開分享的儲存庫整潔性</strong> — 強化 `.gitignore` 並新增專屬的
  Python / 筆記本 / 秘密資料 / OS 區段 (環境檔變體， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)同時保留所有 `*.env.example`
  追蹤中的檔案。新增本 `CHANGELOG.md`變更記錄、 `AGENTS.md` 貢獻者/代理程式指南與課程技能
  檔案。

### 變更
- 為公開分享做好儲存庫準備：清除已發布文件中的個人與即時環境識別資訊
  (（帳戶、專案、資源群組與身分識別名稱），) 並將內部
  現代化/差距分析報告移出儲存庫 (，其面向學員的摘要則保留在本
  變更記錄中。).

## [2026 Foundry modernisation]

全面更新技術內容、術語與課程內容，使其與
**Microsoft Foundry 2026** 平台一致。請參閱 `MIGRATION-GUIDE.md` 程式碼層級的遷移詳細資訊。

### 新增
- **課程 5 – 正式環境託管代理程式** (`lesson-5-hosted-agents-production/`)：託管代理程式與
  Capability Host、自備 Cosmos DB / 儲存體、 / AI Search、記憶體與執行緒持續性、
  託管 MCP 核准工作流程，以及治理檢查清單。
- **課程 6 – Microsoft Toolbox** (`lesson-6-toolbox/`)：只定義一次工具並集中治理，
  另提供可執行的使用範例， (`toolbox_agent.py`) 透過
  單一 MCP 端點連線至工具箱。
- **課程 7 – 多代理程式與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  代理程式對代理程式 (A2A) 通訊協定公開代理程式， (`a2a_server.py`) 並將遠端代理程式作為對等代理程式使用。
  (`a2a_client.py`)已完成即時端對端驗證。
- <strong>任務推薦代理程式</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作 Lesson 1 Scenario 2。
- <strong>向量儲存庫設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存庫
  員工搜尋代理程式所依賴的 (先前曾提及但缺少).
- **CI 冒煙測試 + 靜態檢查** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 以及 markdown-link-check，並在每個 PR/推送時執行；另一個 `smoke` 工作會執行 AI Smoke Test
  動作，對已部署的託管代理程式進行測試 (OIDC， `workflow_dispatch`).
- <strong>先決條件與設定指南</strong> 已新增至每堂課以及根目錄 README
  (Python 3.12+、 `az login`、模型指南、成本與清理方式).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更內容
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已套用至整門課程。
- **SDK 遷移** 改用目前的 Microsoft Agent Framework 介面——範例現在使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 以及 **Responses API**, 取代
  先前的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依套件版本</strong>: `requirements.txt` 現在會固定 `agent-framework`, `agent-framework-foundry`
  及相關套件的版本，不再安裝未固定版本的預發行套件，讓範例可重現。
- <strong>環境變數</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 與
  `.env.example` 檔案中統一。
- README 架構圖與代理程式/情境目錄已改寫，以符合已發布的程式碼。

### 已修正
- 已修正根目錄 README 中指向 Lesson 4 的失效連結 (`lesson-4-agentdeployment`).
- 已撰寫先前空白的 Lesson 3 README (評估 + 可觀測性).
- 已取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，改用於
  學習推薦代理程式。

### 已棄用 / 已移除
- 已移除所有對已淘汰 **GPT-4o / GPT-4.1** 模型的使用。聊天與評估範例現在使用
  **gpt-5.1**; 程式碼範例使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 即將於 (2026 年 7 月 30 日)停止服務；本課程透過 Microsoft Foundry 提供所有模型
  且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->