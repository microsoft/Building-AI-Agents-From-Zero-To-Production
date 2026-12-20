# 變更記錄

所有值得注意的變更 **由零開始建構 AI Agent，直至投入生產** 均記錄於此。

此格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非採用版本控制的軟件套件，因此各項記錄會按變更
發佈日期分組，而非按語義版本號分組。

## 2026 年 12 月 11 日

- 更新了公開版開發容器基礎映像至
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`，同時保留課程的
  Python 3.12 執行環境及明確指定的映像主要版本。
- 新增 CI 覆蓋範圍，以建置完整的開發容器、執行其設定命令、
  檢查相依項目，並以非 root `vscode` 使用者身分執行根目錄測試套件。
  離線合約測試可防止映像更新在未更新課程 CI 矩陣的情況下，
  悄然變更 Python 版本。

## 2026 年 12 月 10 日

- 新增 [第 8 課：在自己的 AKS 叢集上託管 Agent](./lesson-8-hosted-agents-on-aks/README.md)
  以供 <strong>預覽版</strong> 自備 AKS 選項使用。內容涵蓋何時選用此方案、共用的操作
  模式與身分識別、預覽版的限制 (（包括不能部署原始程式碼，因此必須使用
  容器映像)）、網絡和權限，以及部署、呼叫和監察的
  操作指南。當中包括一個以容器為基礎的範例 Agent，使用 `azure.yaml` 並採用
  `agentHosting`，以及一個離線 `aks_preflight.py` 工具，用來檢查 AKS 叢集是否符合
  已記錄的要求。亦新增了 `aks-hosted-agents` 技能和離線測試。
  範例 Agent 及其容器映像已在 AKS 以外的即時 `gpt-5.1` 部署環境中執行。
  叢集佈建、部署至 AKS 及監察均依照 Microsoft Learn 和官方
  範例進行，但未有端對端執行，因為這些步驟需要啟用預覽版的訂閱，以及
  需要付費的 Kata 節點。
- 新增 [已儲存提示 Agent 與 Microsoft Copilot 測試工具實驗室](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較具版本控制的提示定義、每段對話均設有
  檔案工作區的預覽版測試工具，以及現有的託管 Python 執行環境。測試工具範例允許讀取/及寫入
  檔案，但不允許執行 Shell 命令、擷取網頁內容或使用子 Agent。
- 將可執行範例更新為相容且固定版本的 SDK 元件。修正了 DevUI 註冊、
  向量儲存索引、評估輸入、託管部署、ChatKit 對話重播、
  已驗證的 Toolbox 探索及 A2A 要求/回應處理。
- 擴充 [課程 CI](./README.md#validate-the-samples) 的覆蓋範圍，從位元組碼編譯及變更文件
  連結，擴展至執行階段合約測試、前端檢查、可啟動第 4 課託管 Agent
  及第 8 課 AKS Agent 的容器建置、azd 定義檢查，以及所有維護中的 Markdown 文件。
  Pull request 和每週執行均毋須 Azure 認證。獨立的手動冒煙測試可
  以現有的託管部署、預設提示部署或受管理測試工具部署為目標。GitHub Actions
  工作流程會使用 actionlint 進行 lint 檢查，包括第 13 課的部署和評估範本。
  首次由 GitHub 託管的執行發現兩個本機執行無法發現的缺陷：lychee 0.24 重新封裝了
  其封存檔，因此連結檢查器改用 `lychee-action` 2.9.0；容器探測程序
  現在會在遇到任何連線錯誤時重試，因為 Linux 上的 Docker 會在容器內的伺服器開始接聽前，重設對已發佈連接埠的連線。
  。
- 將 Dependabot 的涵蓋範圍由 GitHub Actions 擴展至七組固定版本的 Python 需求、ChatKit
  前端及容器基礎映像。更新會在七日冷卻期後，分組成每週 pull request，讓
  課程驗證工作流程先測試更新，再合併。
- 將已驗證的工具鏈更新至 **azd 1.40.2** 及 **Foundry agents extension 1.3.1**
  (（先前版本為 `1.0.0-beta.22`)）。Pull request 會測試這些固定版本。每週執行亦會測試
  最新的 azd 及 `azd ext install microsoft.foundry`，這正是課程
  教學的安裝方式，因此上游新版本會先在此顯示，然後才供學員使用。此
  `microsoft.foundry` 套件不包括 Beta evaluations extension
  (`azure.ai.evaluations`，該擴充功能用於 `azd ai eval`) ，亦不包括 Beta dataset extension
  (`azure.ai.dataset`，該擴充功能用於 `azd ai dataset`)；需要使用這些擴充功能的課程會明確安裝它們。
  乾淨安裝測試發現，第 9 課清理步驟中的資料集命令未固定擴充功能前，無法通過
  文件檢查。
- 新增離線儲存庫合約測試 (`tests/test_repository_contracts.py`)。以刻意設為錯誤的資訊清單執行 CI
  檢查後發現， `azd ai agent doctor --local-only` 不會
  驗證是否存在程式碼部署入口點，因此測試會檢查每個 azd 定義中的專案
  資料夾、入口點、Dockerfile 及已記錄的變數。如果測試套件未納入 CI，測試亦會失敗，並掃描原始碼，檢查已停用的模型、舊版用戶端，以及即時識別碼或密鑰。
  。
  每項規則均透過植入違規項目確認能觸發失敗，且不會印出相符的值。
- 新增文件檢查工具 `.github/scripts/check_azd_docs.py`，可解析 `azd` 命令
  Markdown 範例及 GitHub Actions `run:` 程式碼區塊中的命令，並以已安裝 CLI 的 `--help`進行比對；遇到未知子命令或旗標時便會失敗。
  CI 會使用固定版本的擴充功能執行此檢查，
  `.github/azd-extensions.txt`而每週亦會使用最新版本執行，因此重新命名的旗標會在學員遇到前被發現。最後一次本機執行在僅安裝固定
  擴充功能的乾淨 azd 設定中，檢查了 337 個命令，
  涵蓋 64 個不同的 (項目，未發現過時命令。較早前的一次測試) 文件含有六項植入的錯誤，六項均有被報告。
  。
- 記錄模型生命週期並新增每週防護檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日退役，而 `gpt-5.1` 將於 2027 年 7 月 13 日退役，因此根目錄 README 和 `AGENTS.md` 現在均已說明此事，並
  說明如何遷移至較新的模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  退役時間表，找出原始碼中提及的所有模型，並在退役前 180 日發出警告，退役前 60 日
  則會令檢查失敗。此檢查會按每週排程執行，而非在 pull request 上執行。課程中的模型
  本身沒有變更，仍須在這些日期前作出決定。
- 在即時 Microsoft Foundry 專案上執行第 1 至 7 課 (`gpt-5.1`) 並修正測試中發現的問題。
  第 7 課的用戶端現在會在呼叫伺服器前讀取 A2A Agent Card，而伺服器不再
  重複最終答案。第 4 課託管 Agent 的首次即時冒煙測試回應了一個離題要求，因此其範圍指示更嚴謹，完整的冒煙測試組合現在均可通過。另有一個
  需要個人 GitHub token 的第 2 課範例未有執行，而第 5 課的自備
  儲存空間及能力主機步驟亦未有在即時環境中執行。
  。
- 新增 [第 9 課：Agent Optimizer](./lesson-9-agent-optimizer/README.md) (預覽版)，包括
  由評估結果驅動的最佳化及候選項目審核流程。即時測試中勝出的方案提升了測量分數，
  但對小型資料集過度擬合，因此課程要求先使用保留的評估資料進行評估，才可使用。
- 新增 [第 10 課：Routines](./lesson-10-routines/README.md) (預覽版)，包括排程及
  事件觸發的 Agent 執行、執行記錄、生命週期管理及清理。一次性及每五分鐘執行的
  cron routines 已在即時環境中測試；事件觸發流程仍只作記錄，尚未驗證。
- 新增 [第 11 課：語音 Agent](./lesson-11-voice-agents/README.md)，涵蓋正式推出的受管理語音
  方案，以及即時通訊、電話和相關功能的預覽版限制。文字輸入及 WAV
  用戶端已在即時環境中測試；乾淨的 `azd deploy` 及麥克風輸入仍未驗證。
- 新增 [第 12 課：生產環境監察](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 及持續評估。最後一次重新執行已篩選的查詢、用量及
  錯誤查詢，並確認伺服器端的 Agent span 只計算一次。
- 新增 [第 13 課：Agent 的 CI/CD](./lesson-13-agent-cicd/README.md)，包括 GitHub Actions 範本
  ，用於離線 pull request 檢查、預備環境冒煙測試、評估閘門、推廣及回復。
  相關命令已在一次性專案上重播；GitHub 託管的執行和
  `azd pipeline config` 均未有執行。
- 新增 [第 14 課：記憶與技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除及具版本控制的可重用技能。
  SDK 工作流程已在即時環境中測試； `azd ai skill` CLI 操作仍未驗證。

## 2026 年 12 月 2 日

### 新增
- **選擇 Agent 類型** 至第 1 課：Foundry 提示 Agent、語音提示 Agent 及託管 Agent；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式 Agent 及自訂引擎 Agent；以及
  作為執行環境選項，而非另一種 Agent 類型的 Microsoft Copilot 測試工具。
- 在第 4 至 7 課加入簡短連結，說明 Developer Onboarding Agent 為何使用託管
  Agent、工具箱如何支援不同 Agent 類型，以及內建子 Agent 與網絡化 A2A 同儕有何不同。
- 在第 5 課加入生產環境比較、執行環境治理檢查項目及情境分類練習，
  並在每一課加入最新的來源連結。

### 變更
- 已根據 Microsoft 文件驗證更新內容，資料截至 **2026 年 12 月 2 日**. Microsoft
  Foundry 中的 Copilot 測試工具仍處於 **(預覽版)**, ，只能在建立時選擇、不支援
  自備模型，亦不建議用於生產環境。
- 區分 Copilot Studio 的升級 **(預覽版)**, （會從
  標準 Agent 建立新的測試工具 Agent）與 Foundry 僅能在建立時選擇的執行環境選項。
- 修正舊版指引： **Azure AI User → Foundry User**, 免費/一律啟用追蹤 →
  明確設定並可能產生費用的遙測；遷移進行中 → 已完成
  遷移的範例；以及 Code Interpreter 說明 → 已發佈的純模型編碼範例。
- 將私人網絡與基本的/標準儲存空間選項分開說明：自備虛擬網絡
  兩者均支援。保留託管 Agent 與能力主機之間的區別。
- 將較早的 Toolbox SDK 節錄標示為歷史資料或示例，並連結至最新管理
  指引，不變更程式碼範例或固定的相依項目。澄清遷移指南
  記錄的是 7 月的 SDK 簽章，而非目前的相依項目版本。
- 將根目錄 README 中有關未來託管選項的佔位內容，替換為 Agent 類型概覽，並
  將 GitHub Models 退役指引改為過去式。
- 修復已遷移的 ChatKit 和 A2A 資源連結，改為連結 Learn MCP 文件而非其
  程式化端點，並移除第 4 課中不存在的實作計劃項目。

### 已棄用 / 已移除
- **Foundry 宣告式工作流程 (預覽版) 已於 2026 年 12 月 1 日退役.** 請使用以程式碼為基礎的
  協調流程，並在託管 Agent 中使用 Microsoft Agent Framework。此變更不會令 Agent
  Framework 工作流程退役。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，而非服務變更指引。

## 2026 年 7 月 13 日

### 新增
- <strong>供公開分享的儲存庫衛生檢查</strong> — 強化 `.gitignore` 並設有專用的
  Python / Notebook / 密鑰 / 作業系統章節 (環境變數檔案變體、 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同時保留所有 `*.env.example`
  追蹤中的檔案。新增本 `CHANGELOG.md`項目、一份 `AGENTS.md` 貢獻者/Agent 指引，以及課程技能
  檔案。

### 變更
- 為公開分享做好儲存庫準備：清除已發佈文件中的個人資料及即時環境識別資料，
  (包括帳戶、專案、資源群組及身分識別名稱) ，並將內部
  現代化/差距分析報告移出儲存庫 (，其面向學員的摘要則收錄於此
  變更記錄).

## [2026 Foundry modernisation]

全面更新技術內容、術語及課程內容，使課程符合
**Microsoft Foundry 2026** 平台。程式碼層級的遷移詳細資料請參閱 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 課－生產環境託管 Agent** (`lesson-5-hosted-agents-production/`)：託管 Agent 與能力主機
  、自備 Cosmos DB / 儲存空間 / 、AI Search、記憶與對話串持續儲存，
  託管 MCP 核准工作流程，以及治理檢查清單。
- **第 6 課－Microsoft Toolbox** (`lesson-6-toolbox/`)：只需定義一次工具並集中管理，
  另附可執行的使用範例 (`toolbox_agent.py`) ，可透過
  單一 MCP 端點連接 Toolbox。
- **第 7 課－多 Agent 與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  Agent-to-Agent (A2A) 通訊協定 (`a2a_server.py`) 公開 Agent，並將遠端 Agent 作為同儕使用
  (`a2a_client.py`)。已完成即時端對端驗證。
- <strong>任務推薦代理程式</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存區設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存區
  員工搜尋代理程式所依賴的 (先前曾提及但缺失的).
- **CI 冒煙測試 + 靜態檢查閘道** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 以及在每次 PR/推送時執行；另一個 `smoke` 工作會執行 AI Smoke Test
  動作，針對已部署的代管代理程式 (OIDC、 `workflow_dispatch`).
- <strong>先決條件及設定指引</strong> 已加入每一課及根目錄 README
  (Python 3.12+、 `az login`模型指引、成本及清理).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更
- <strong>品牌更新</strong>: *Azure AI Foundry* → **Microsoft Foundry** 貫穿整個課程。
- **SDK 遷移** 至現行 Microsoft Agent Framework 介面 — 範例現使用
  `agent-framework` `1.2.0` 並配合 `FoundryChatClient` 以及 **Responses API**, 取代了
  先前的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依套件</strong>: `requirements.txt` 現會固定 `agent-framework`, `agent-framework-foundry`
  及相關套件，而非安裝未固定版本的預發行套件，讓範例可重複使用。
- <strong>環境變數</strong> 已在各處保持一致，涵蓋 `deploy.py`, `agent.yaml`, `main.py` 及
  `.env.example` 檔案。
- README 架構圖及代理程式/情境目錄已重寫，以配合已交付的程式碼。

### 已修正
- 修正了根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 撰寫了原本空白的第 3 課 README (評估 + 可觀測性).
- 取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，應用於
  學習推薦代理程式。

### 已棄用 / 已移除
- 已移除所有對已退役 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現使用
  **gpt-5.1**; 程式編寫範例使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 將於 (2026 年 7 月 30 日)退役；課程透過 Microsoft Foundry 提供所有模型
  ，且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->