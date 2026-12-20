# 變更記錄

所有值得注意的變更 **Building AI Agents from Zero to Production** 均記錄於此。

此格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非採用版本編號的軟件套件，因此各項記錄會按
變更套件推出的日期分組，而非按語義版本號分組。

## 2026 年 12 月 11 日

- 更新了公開 dev-container 基礎映像至
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`，並保留課程的
  Python 3.12 執行環境及明確指定的映像主版本。
- 新增 CI 測試，建置完整的 dev container、執行其設定指令、
  檢查相依項目，並以非 root `vscode` 使用者身分執行根目錄測試套件。
  離線合約測試可防止映像更新在未更新課程 CI 矩陣的情況下，靜默更改 Python
  版本。

## 2026 年 12 月 10 日

- 新增 [課程 8：在自己的 AKS 叢集上託管代理程式](./lesson-8-hosted-agents-on-aks/README.md)
  ，介紹 <strong>預覽版</strong> 自備 AKS 選項。內容涵蓋何時選用此方案、共用的操作
  模式與身分識別、預覽版限制 (包括不支援部署原始碼，因此需要
  容器映像)、網絡與權限，以及部署、呼叫及監察
  示範。當中包含一個採用容器的示例代理程式，並使用 `azure.yaml` ，
  `agentHosting`以及一個離線 `aks_preflight.py` 工具，用來檢查 AKS 叢集是否符合
  已記錄的要求。亦包括新的 `aks-hosted-agents` 技能及離線測試。
  示例代理程式及其容器映像已在 AKS 以外的即時 `gpt-5.1` 部署中執行。
  叢集佈建、部署至 AKS 及監察均依照 Microsoft Learn 和官方
  範例進行，但未有端對端執行，因為這些步驟需要啟用預覽版的訂閱及
  需付費的 Kata 節點。
- 新增 [已儲存提示代理程式及 Microsoft Copilot 測試框架實驗室](./lesson-2-agent-development/saved-agents/README.md).
  學員可比較有版本控制的提示定義、每段對話均設有檔案
  工作區的預覽版測試框架，以及現有的託管 Python 執行環境。測試框架範例允許讀取及/寫入
  檔案，但不啟用 shell 指令、網頁擷取或子代理程式。
- 更新可執行範例，改用相容且固定版本的 SDK 元件。修正 DevUI 註冊、
  向量儲存索引、評估輸入、託管部署、ChatKit 對話重播、
  經驗證的 Toolbox 探索及 A2A 要求/回應處理。
- 擴充 [課程 CI](./README.md#validate-the-samples) 由位元組編譯及變更文件
  連結檢查，擴展至執行階段合約測試、前端檢查、啟動課程 4 託管代理程式及課程 8 AKS 代理程式的
  容器建置、azd 定義檢查，以及所有受維護的 Markdown 文件。
  提取要求及每週執行均不需要 Azure 認證。另設手動冒煙測試，可
  針對現有的託管、預設提示或受管理測試框架部署。GitHub Actions
  工作流程（包括課程 13 的部署及評估範本）均使用 actionlint 檢查。
  首次在 GitHub 託管環境執行時，發現兩個本機執行未能發現的問題：lychee 0.24 重新封裝了
  其封存檔，因此連結檢查器改用 `lychee-action` 2.9.0；容器探測
  現在會在遇到任何連線錯誤時重試，因為 Linux 上的 Docker 會在容器內的伺服器開始接聽前，重設對已發布連接埠的連線。
  。
- 將 Dependabot 的涵蓋範圍由 GitHub Actions 擴展至七組固定版本的 Python 需求、ChatKit
  前端及容器基礎映像。更新會在七天冷卻期後，合併為每週提取要求，讓課程驗證工作流程在合併前測試更新。
  。
- 將已驗證的工具鏈更新至 **azd 1.40.2** 及 **Foundry agents extension 1.3.1**
  (（之前的版本）。 `1.0.0-beta.22`)提取要求會測試這些固定版本。每週執行亦會測試
  最新的 azd 及 `azd ext install microsoft.foundry`，亦即課程
  教授的安裝方式，確保新上游版本會先在此處顯示，再提供給學員。此
  `microsoft.foundry` 套件不包括 Beta evaluations extension
  (`azure.ai.evaluations`（課程 `azd ai eval`) 或 Beta dataset extension
  (`azure.ai.dataset`所用） `azd ai dataset`)；需要使用這些擴充功能的課程會明確安裝它們。
  乾淨安裝測試顯示，在固定該擴充功能之前，課程 9 清理步驟中的資料集指令無法通過
  文件檢查。
- 新增離線儲存庫合約測試 (`tests/test_repository_contracts.py`)。以刻意損壞的資訊清單執行 CI
  檢查後發現， `azd ai agent doctor --local-only` 並
  不會驗證是否存在程式碼部署進入點，因此測試會檢查每個 azd 定義的專案
  資料夾、進入點、Dockerfile 及已記錄的變數。若測試套件未接入 CI，測試亦會失敗，並會掃描原始碼，搜尋已退役的模型、舊版用戶端，以及即時識別碼或密碼。
  每項規則均以預設違規確認會觸發失敗，而且不會顯示相符的值。
  。
- 新增文件檢查 `.github/scripts/check_azd_docs.py`，會解析 `azd` Markdown 範例及 GitHub Actions
  區塊中的指令，並對照已安裝 CLI 的 `run:` 指令 `--help`；遇到未知子指令或旗標時便會失敗。
  CI 會使用固定版本的擴充功能執行此檢查，
  `.github/azd-extensions.txt`每週亦會使用最新版本執行，因此旗標更名會在學員遇到之前被發現。最後一次本機執行時，在只載有
  固定擴充功能的乾淨 azd 設定中，檢查了 337 個指令
  及 (個不同的) 項目，沒有發現過時指令。較早前以六項預設錯誤測試的
  文件，六項錯誤均已全部檢出。
- 記錄模型生命週期並新增每週防護檢查。Microsoft Learn 列出 `gpt-5-codex` 將於
  2027 年 3 月 17 日退役，而 `gpt-5.1` 則於 2027 年 7 月 13 日退役，因此根目錄 README 及 `AGENTS.md` 現已說明相關資訊，並
  解釋如何轉用較新的模型。 `.github/scripts/check_model_lifecycle.py` 會讀取 Learn 的
  退役時間表，找出原始碼提及的所有模型，並在退役前 180 日發出警告，及在退役前
  60 日失敗。此檢查會按每週時間表執行，而非在提取要求上執行。課程所用模型
  本身沒有變更，仍須在上述日期前作出決定。
- 在即時 Microsoft Foundry 專案中執行課程 1–7 (`gpt-5.1`) 並修正發現的問題。
  課程 7 的用戶端現在會先讀取 A2A Agent Card，然後才呼叫伺服器；伺服器亦不再
  重複最終答案。首次對課程 4 託管代理程式進行即時冒煙測試時，它回答了
  離題要求，因此收緊了範圍指示，而完整冒煙測試集現在全部通過。有一個
  需要個人 GitHub 權杖的課程 2 範例未有執行；課程 5 的自備
  儲存及能力主機步驟亦未有在即時環境中執行。
- 新增 [課程 9：代理程式最佳化器](./lesson-9-agent-optimizer/README.md) (預覽版)，包括
  由評估驅動的最佳化及候選方案審核循環。即時測試中得分最高的方案改善了量度
  分數，但過度擬合小型資料集，因此課程要求使用前先以保留資料集進行評估。
- 新增 [課程 10：例行程序](./lesson-10-routines/README.md) (預覽版)，涵蓋排程及
  事件觸發的代理程式執行、執行記錄、生命週期管理及清理。一次性及每五分鐘執行的
  cron 例行程序已在即時環境中測試；事件觸發路徑仍只作記錄，尚未驗證。
- 新增 [課程 11：語音代理程式](./lesson-11-voice-agents/README.md)，涵蓋正式推出的受管理語音
  路徑，以及即時通訊、電話功能和相關功能的預覽版限制。文字輸入及 WAV
  用戶端已在即時環境中測試；乾淨的 `azd deploy` 及咪高峰輸入仍未驗證。
- 新增 [課程 12：生產環境監察](./lesson-12-production-monitoring/README.md)，涵蓋
  Application Insights 追蹤、KQL 及持續評估。最後執行的篩選查詢、用量查詢及
  錯誤查詢已在即時環境中重新執行，且只會計算一次伺服器端代理程式跨度。
- 新增 [課程 13：代理程式的 CI/及 CD](./lesson-13-agent-cicd/README.md)，附有 GitHub Actions 範本
  ，用於離線提取要求檢查、預備環境冒煙測試、評估閘門、升級及回復。
  相關指令已在臨時專案中重播；GitHub 託管執行及
  `azd pipeline config` 均未執行。
- 新增 [課程 14：記憶及技能](./lesson-14-memory-and-skills/README.md) (預覽版)，涵蓋
  跨對話記憶、使用者隔離、記憶刪除及有版本控制的可重用技能。
  SDK 工作流程已在即時環境中測試； `azd ai skill` CLI 操作仍未驗證。

## 2026 年 12 月 2 日

### 新增
- <strong>選擇代理程式類型</strong> 至課程 1：Foundry 提示代理程式、語音提示代理程式及託管代理程式；
  直接呼叫 Responses API；Microsoft 365 Copilot 宣告式及自訂引擎代理程式；以及
  作為執行環境選擇、而非另一種代理程式類型的 Microsoft Copilot 測試框架。
- 在課程 4–7 加入簡短的相關說明，解釋 Developer Onboarding Agent 為何採用託管
  代理程式、工具箱如何跨代理程式類型運作，以及內置子代理程式與網絡 A2A 同儕的分別。
- 在課程 5 加入生產環境比較、執行環境管理檢查清單項目及情境分類練習，
  並在每課加入最新的來源連結。

### 變更
- 根據 Microsoft 文件驗證更新內容，日期為 **2026 年 12 月 2 日**. Microsoft
  Copilot 測試框架在 Foundry 中仍屬 **(預覽版)**, ，只可在建立時選擇，且不支援
  自備模型，也不建議用於生產環境。
- 區分 Copilot Studio 的升級 **(預覽版)**, （由
  標準代理程式建立新的測試框架代理程式）與 Foundry 只能在建立時選擇的執行環境。
- 修正過時指引： **Azure AI User → Foundry User**, 免費/持續追蹤 →
  明確設定且可能收費的遙測、遷移進行中 → 已
  完成遷移的範例，以及 Code Interpreter 說明 → 已提供的純模型編碼範例。
- 將私人網絡與基本/標準儲存選項分開說明：自備虛擬網絡
  兩者皆支援。保留託管代理程式與能力主機之間的區別。
- 將較早的 Toolbox SDK 節錄標示為歷史或說明用途，並連結至目前的管理
  指引，但不更改程式碼範例或固定的相依項目。另澄清遷移指南記錄的是 7 月的 SDK 簽署，而非目前的相依項目版本。
  。
- 以代理程式類型概覽取代根目錄 README 中有關未來託管選項的佔位文字，並
  將 GitHub Models 退役指引改為過去式。
- 修復已遷移的 ChatKit 及 A2A 資源連結，改為連結至 Learn MCP 文件而非其
  程式化端點，並移除課程 4 中不存在的實作計劃項目。

### 已淘汰 / 於
- **Foundry 宣告式工作流程 (預覽版) 於 2026 年 12 月 1 日退役.** 請使用以程式碼編寫的
  方式，透過 Microsoft Agent Framework 在託管代理程式中進行協調。這不代表 Agent
  Framework 工作流程也會退役。請參閱 [服務遷移指引](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 參考資料，並非服務變更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>供公開分享的儲存庫衛生措施</strong> ——以專用的 `.gitignore` 設定強化
  Python / 筆記簿 / 密碼 / 作業系統區段 (環境檔案變體， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)同時保留所有已 `*.env.example`
  追蹤的檔案。新增此 `CHANGELOG.md`變更記錄、 `AGENTS.md` 貢獻者/代理程式指南及課程技能
  檔案。

### 變更
- 為公開分享做好儲存庫準備：從已發布文件中清除個人及即時環境識別資訊
  (（帳戶、專案、資源群組及身分識別名稱），) 並將內部
  現代化/差距分析報告移出儲存庫 (，其面向學員的摘要則收錄於此
  變更記錄).

## [2026 Foundry modernisation]

全面更新技術內容、術語及課程，令課程與
**Microsoft Foundry 2026** 平台保持一致。請參閱 `MIGRATION-GUIDE.md` 程式碼層面的遷移詳情。

### 新增
- **課程 5 – 生產環境託管代理程式** (`lesson-5-hosted-agents-production/`)：託管代理程式與
  能力主機、自備 Cosmos DB / 儲存體、 / AI Search、記憶及對話串持續性、
  託管 MCP 核准工作流程，以及管理檢查清單。
- **課程 6 – Microsoft Toolbox** (`lesson-6-toolbox/`)：只需定義一次工具，即可集中管理，
  另附可執行的使用範例 (`toolbox_agent.py`) ，透過
  單一 MCP 端點連接工具箱。
- **課程 7 – 多代理程式與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  代理程式對代理程式 (A2A) 協定 (`a2a_server.py`) 公開代理程式，並將遠端代理程式作為同儕使用
  (`a2a_client.py`)。已完成即時端對端驗證。
- <strong>任務推薦代理程式</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存庫設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存庫
  該員工搜尋代理程式所依賴的 (之前曾提及但欠缺).
- **CI 冒煙測試 + 靜態檢查閘門** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 及 markdown-link-check，適用於每次 PR/推送；另一個 `smoke` 工作會執行 AI Smoke Test
  動作，以測試已部署的託管代理程式 (OIDC、 `workflow_dispatch`).
- <strong>先決條件與設定指引</strong> 已加入每一課及根目錄 README
  (Python 3.12+、 `az login`模型指引、成本及清理).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 在整個課程中。
- **SDK 遷移** 至目前的 Microsoft Agent Framework 介面 — 範例現時使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 以及 **Responses API**, 取代
  較早期的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定依賴項版本</strong>: `requirements.txt` 現時固定了 `agent-framework`, `agent-framework-foundry`
  以及相關套件的版本，而非安裝未固定版本的預發行版，令範例可重現。
- <strong>環境變數</strong> 在以下項目之間保持一致： `deploy.py`, `agent.yaml`, `main.py` 以及
  `.env.example` 檔案。
- README 架構圖及代理程式/情境目錄已重寫，以符合已提供的程式碼。

### 已修正
- 修正了根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 撰寫了先前空白的第 3 課 README (評估 + 可觀測性).
- 取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，應用於
  學習推薦代理程式。

### 已棄用 / 已移除
- 移除了所有對已停用的 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現時使用
  **gpt-5.1**; 程式碼範例使用 **gpt-5-codex**.
- 已記錄 **GitHub Models** 將於 (2026 年 7 月 30 日)；課程透過以下平台提供所有模型
  Microsoft Foundry，並不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->