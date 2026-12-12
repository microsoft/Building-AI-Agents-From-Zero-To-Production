# 變更記錄

所有值得注意的變更均記錄於 **《由零開始建構 AI 代理至投入生產》** 。

格式參照 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非採用版本編號的軟件套件，因此各項記錄按
一批變更推出的日期分類，而非按語義版本號分類。

## 2026 年 12 月 10 日

- 新增 [第 8 課：在自己的 AKS 叢集上託管代理](./lesson-8-hosted-agents-on-aks/README.md)
  中有關 <strong>預覽版</strong> 自備 AKS 選項的內容，涵蓋何時應選用此選項、共用的運作
  模式和身分識別、預覽版的限制 (包括不支援以原始碼部署，因此必須使用
  容器映像)、網絡與權限，以及部署、呼叫和監察
  操作指南。課程包括一個使用 `azure.yaml` 的容器式範例代理
  `agentHosting`，以及一個離線 `aks_preflight.py` 工具，用於檢查 AKS 叢集是否符合
  所列的要求。另新增一項 `aks-hosted-agents` 技能和離線測試。
  範例代理及其容器映像已在 AKS 以外的即時 `gpt-5.1` 環境中測試。
  叢集佈建、部署至 AKS 及監察的步驟依照 Microsoft Learn 和官方範例，未有進行端對端測試，
  因為這些步驟需要啟用了預覽功能的訂閱，以及
  收費的 Kata 節點。
- 新增了 [已儲存提示代理及 Microsoft Copilot 測試框架實驗課](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較已作版本管理的提示定義、每段對話均配有
  檔案工作區的預覽版測試框架，以及現有的託管 Python 執行階段。測試框架範例啟用了檔案讀取/和寫入
  功能，但沒有啟用 Shell 指令、網頁擷取或子代理。
- 更新可執行範例，改用相容且固定版本的 SDK 元件。修正 DevUI 註冊、
  向量儲存索引、評估輸入、託管部署、ChatKit 對話重播、
  已驗證的 Toolbox 探索，以及 A2A 要求/回應處理。
- 擴充了 [課程 CI](./README.md#validate-the-samples) 的檢查範圍，由位元組碼編譯和變更文件
  連結，擴展至執行階段合約測試、前端檢查、容器建置（會啟動第 4 課託管代理
  及第 8 課 AKS 代理）、azd 定義檢查，以及所有持續維護的 Markdown 文件。
  提取要求和每週執行均不需要 Azure 認證。另可手動執行煙霧測試，
  以現有的託管部署、預設提示部署或受管理的測試框架部署為目標。GitHub Actions
  工作流程均使用 actionlint 檢查，包括第 13 課的部署和評估範本。
  首次在 GitHub 託管環境執行時，發現兩個本機執行未能發現的問題：lychee 0.24 重新打包了
  其封存檔，因此連結檢查器改用 `lychee-action` 2.9.0；容器探測
  現在會在任何連線錯誤時重試，因為在 Linux 上使用 Docker 時，容器內的伺服器開始監聽前，連接至已發佈連接埠的連線會被重設。
  。
- 將 Dependabot 的更新範圍由 GitHub Actions 擴大至七組固定版本的 Python requirements、ChatKit
  前端及容器基礎映像。更新會每週整理成提取要求，並在
  七日冷卻期後提交，讓課程驗證工作流程在合併前測試這些更新。
- 已驗證的工具鏈已更新至 **azd 1.40.2** 及 **Foundry agents extension 1.3.1**
  (（此前使用 `1.0.0-beta.22`)）。提取要求會測試這些固定版本。每週執行亦會測試
  最新的 azd 和 `azd ext install microsoft.foundry`（即課程教學採用的安裝方式），以便在新版本推出後、學員使用前先行發現問題。
  安裝組合
  `microsoft.foundry` 不包括 Beta evaluations extension
  (`azure.ai.evaluations`，第 `azd ai eval`) 課會使用此擴充功能；也不包括 Beta dataset extension
  (`azure.ai.dataset`，第 `azd ai dataset`)課會使用此擴充功能；需要這些擴充功能的課程會明確安裝。
  全新安裝測試發現，第 9 課清理步驟中的資料集指令在固定此擴充功能版本前，無法通過
  文件檢查。
- 新增離線儲存庫合約測試 (`tests/test_repository_contracts.py`)。以刻意損壞的資訊清單執行 CI
  檢查後發現，azd `azd ai agent doctor --local-only` 不會
  驗證是否存在程式碼部署進入點，因此測試會檢查每項 azd 定義的專案
  資料夾、進入點、Dockerfile 和文件所列的變數。若測試套件未接入 CI，測試也會失敗，並會掃描原始碼，查找已停用的模型、舊版用戶端，以及即時識別資料或密碼。
  。
  已確認每條規則在植入違規項目時均會失敗，且不會輸出匹配值。
- 新增文件檢查 `.github/scripts/check_azd_docs.py`，可解析 `azd` 中的指令
  Markdown 範例和 GitHub Actions `run:` 區塊，並以已安裝 CLI 的 `--help`進行比對；若出現
  未知子命令或旗標便會失敗。CI 會使用
  `.github/azd-extensions.txt`中固定的擴充功能版本執行檢查；每週亦會使用最新版本執行，確保在學員遇到重新命名的旗標前便能發現問題。
  最後一次本機執行是在全新 azd 設定中進行，當中只安裝了固定版本的擴充功能；檢查了 337 個指令，
  涵蓋 (64 個不同的) 項目，沒有發現過時指令。較早前曾以一份植入六項錯誤的探測
  文件進行測試，六項錯誤均已被報告。
- 記錄模型生命週期並新增每週防護檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日退役，並列出 `gpt-5.1` 將於 2027 年 7 月 13 日退役，因此根目錄 README 和 `AGENTS.md` 現在均已註明此事，並
  說明如何轉用較新的模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  退役時間表、找出原始碼中提及的每個模型，並在退役前 180 日發出警告、提前 60 日使檢查失敗。
  此檢查按每週排程執行，而非在提取要求中執行。課程所用模型
  本身並未變更，仍須在這些日期前作出決定。
- 在即時 Microsoft Foundry 專案中執行第 1 至 7 課 (`gpt-5.1`) ，並修正測試發現的問題。
  第 7 課的用戶端現在會先讀取 A2A Agent Card，再呼叫伺服器；伺服器亦不再
  重複輸出最終答案。首次對第 4 課託管代理進行即時煙霧測試時，代理回應了
  偏離主題的要求，因此現已收緊範圍指示，完整煙霧測試集現已全部通過。其中一個
  需要個人 GitHub token 的第 2 課範例未有執行；第 5 課的自備
  儲存空間和功能主機步驟亦未有在即時環境中執行。
- 新增 [第 9 課：代理最佳化器](./lesson-9-agent-optimizer/README.md) (預覽版)，包括
  以評估為基礎的最佳化和候選方案審查流程。即時測試中表現最佳的方案提升了測量分數，
  但對小型資料集過度擬合，因此課程要求使用前先進行保留資料評估。
- 新增 [第 10 課：例行工作](./lesson-10-routines/README.md) (預覽版)，包括排程及
  事件觸發的代理執行、執行記錄、生命週期管理和清理。一次性及每五分鐘執行的
  cron 例行工作已在即時環境中測試；事件觸發流程仍有文件說明，但尚未驗證。
- 新增 [第 11 課：語音代理](./lesson-11-voice-agents/README.md)，涵蓋正式推出的受管理語音
  方案，以及即時通訊、電話和相關功能的預覽版限制。文字輸入和 WAV
  用戶端已在即時環境中測試；全新 `azd deploy` 環境和麥克風輸入尚未驗證。
- 新增 [第 12 課：生產環境監察](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 和持續評估。最後一次重新執行已篩選的執行記錄、用量及
  錯誤查詢時，確認每次只計算一次伺服器端代理追蹤跨度。
- 新增 [第 13 課：代理的 CI/和 CD](./lesson-13-agent-cicd/README.md)，包括 GitHub Actions 範本
  ，涵蓋離線提取要求檢查、預備環境煙霧測試、評估閘門、升級和回復。
  已在一次性專案中重新執行這些指令；未有執行 GitHub 託管工作流程，也未有執行
  `azd pipeline config` 。
- 新增 [第 14 課：記憶與技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除及具版本管理的可重用技能。
  SDK 工作流程已在即時環境中測試； `azd ai skill` CLI 操作尚未驗證。

## 2026 年 12 月 2 日

### 新增
- <strong>選擇代理類型</strong> 內容至第 1 課：Foundry 提示代理、語音提示代理和託管代理；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式代理和自訂引擎代理；以及
  將 Microsoft Copilot 測試框架視為執行階段選項，而非另一種代理類型。
- 在第 4 至 7 課加入簡短的銜接內容，說明 Developer Onboarding Agent 為何使用託管
  代理、工具箱如何跨代理類型使用，以及內建子代理與網絡 A2A 對等代理有何不同。
- 在第 5 課加入生產環境比較、執行階段治理檢查清單項目及情境分類練習，
  並在每課加入目前的原始資料連結。

### 變更
- 已根據 Microsoft 文件驗證更新內容，日期為 **2026 年 12 月 2 日**. Microsoft
  Foundry 中的 Copilot 測試框架仍處於 **(預覽版)**, ，僅可在建立時選擇，不支援
  自備模型，也不建議用於生產環境。
- 區分了 Copilot Studio 的升級 **(預覽版)**, （會根據
  標準代理建立新的測試框架代理）與 Foundry 僅可在建立時選擇的執行階段選項。
- 修正舊版指引： **Azure AI User → Foundry User**, 免費/常駐追蹤 →
  明確設定的遙測（可能產生費用）；遷移進行中 →
  已完成遷移的範例；以及 Code Interpreter 說明 → 已提供的純模型程式編寫範例。
- 將私人網絡與基本/標準儲存空間選項分開說明：自備虛擬網絡
  兩者均支援。保留 Hosted Agent 與 Capability Host 之間的區別。
- 標示較早期的 Toolbox SDK 節錄為歷史內容或說明示例，並連結至目前的管理指引；
  沒有更改程式碼範例或固定版本的相依項目。並澄清遷移指南
  記錄的是 7 月的 SDK 簽章，而非目前的相依項目版本。
- 將根目錄 README 中尚待補充的未來託管選項佔位內容，改為代理類型概覽，並
  將 GitHub Models 退役指引改為過去式。
- 修復已移動的 ChatKit 和 A2A 資源連結，改為連結至 Learn MCP 文件而非其
  程式化端點，並移除第 4 課中不存在的實作計劃項目。

### 已棄用 / 已移除
- **Foundry 宣告式工作流程 (預覽版) 於 2026 年 12 月 1 日退役.** 請在託管代理中使用以程式碼為基礎的
  編排方式，並採用 Microsoft Agent Framework。這不代表 Agent
  Framework 工作流程已退役。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，而非服務變更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>供公開分享的儲存庫整理措施</strong> — 加強了 `.gitignore` 並新增專門的
  Python / notebooks / secrets / OS 區段 (env-file 變體， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)同時保留所有 `*.env.example`
  追蹤項目。另新增本 `CHANGELOG.md`變更記錄、 `AGENTS.md` 貢獻者/代理指南及課程技能
  檔案。

### 變更
- 為公開分享做好儲存庫準備：清除已發佈文件中的個人及即時環境識別資料，
  (包括帳戶、專案、資源群組和身分名稱，) 並將內部
  現代化/差距分析報告移出儲存庫； (面向學員的摘要則收錄於本
  變更記錄。).

## [2026 Foundry modernisation]

全面更新技術內容、術語和課程安排，使課程與
**Microsoft Foundry 2026** 平台接軌。程式碼層面的遷移詳情請參閱 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 課 – 生產環境託管代理** (`lesson-5-hosted-agents-production/`)：託管代理與
  功能主機、自備 Cosmos DB / 儲存空間、 / AI Search、記憶與執行緒持續性、
  託管 MCP 核准工作流程，以及治理檢查清單。
- **第 6 課 – Microsoft Toolbox** (`lesson-6-toolbox/`)：工具只需定義一次並集中管理，
  另附可執行的使用範例， (`toolbox_agent.py`) 透過
  單一 MCP 端點連接工具箱。
- **第 7 課 – 多代理與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  Agent-to-Agent (（A2A）) 協定 (`a2a_server.py`) 公開代理，並將遠端代理作為對等代理使用
  (`a2a_client.py`)。已通過即時端對端驗證。
- <strong>任務推薦代理</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存
  （員工搜尋代理所需） (；此前曾有提及，但實際上並不存在。).
- **CI 冒煙測試 + 靜態檢查關卡** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 作業會執行
  `py_compile` 並在每個 PR 上執行 markdown-link-check/；一個 `smoke` 作業會執行 AI Smoke Test
  action，針對已部署的託管代理程式 (OIDC， `workflow_dispatch`).
- <strong>先決條件及設定指南</strong> 已新增至每一課及根目錄 README
  (Python 3.12+， `az login`、模型指引、成本及清理).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 已變更
- <strong>品牌重新命名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 貫穿整個課程。
- **SDK 遷移** 遷移至目前的 Microsoft Agent Framework 介面 — 範例現使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 以及 **Responses API**, 取代了
  舊有的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依套件</strong>: `requirements.txt` 現已固定 `agent-framework`, `agent-framework-foundry`
  及相關套件，而非安裝未固定版本的預發佈版本，令範例可重現。
- <strong>環境變數</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 及
  `.env.example` 檔案中保持一致。
- README 架構圖及代理程式/情境目錄已重寫，以符合已交付的程式碼。

### 已修正
- 修正根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 撰寫了先前空白的第 3 課 README (評估 + 可觀測性).
- 取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式
  學習建議代理程式中的模式。

### 已棄用 / 已移除
- 移除了所有對已退役 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現使用
  **gpt-5.1**; 程式編寫範例使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 將於 (2026 年 7 月 30 日)；課程透過 Microsoft Foundry 提供所有模型
  ，且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->