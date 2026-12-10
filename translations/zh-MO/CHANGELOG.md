# 變更日誌

所有值得注意的變更 **從零開始到投入正式環境的 AI Agent 建構** 均記錄於此。

格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非採用版本管理的軟件套件，因此各項記錄按
一組變更合併的日期分類，而非按語義版本號分類。

## 2026年7月13日

### 新增
- <strong>供公開分享的儲存庫整理</strong> — 已加強 `.gitignore` 並設有專門的
  Python / notebooks / secrets / OS 區段 (env 檔案變體， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同時保留所有 `*.env.example`
  受版本控制。新增此 `CHANGELOG.md`、一份 `AGENTS.md` 貢獻者/agent 指南及課程 skill
  檔案。

### 已變更
- 為公開分享做好準備：從已發布的文件中清除個人及即時環境識別資料
  (帳戶、專案、資源群組及身分名稱) ，並將內部
  現代化/差距分析報告移出儲存庫 (；面向學員的摘要則收錄於此
  變更日誌).

## [2026 Foundry modernisation]

全面更新技術內容、術語及課程內容，使課程與以下平台保持一致：
**Microsoft Foundry 2026** 平台。請參閱 `MIGRATION-GUIDE.md` 了解程式碼層面的遷移詳情。

### 新增
- **第 5 課－正式環境 Hosted Agents** (`lesson-5-hosted-agents-production/`)：Hosted Agents 與
  Capability Hosts、自備 Cosmos DB / 儲存體、 / AI Search、記憶體及對話執行緒持久化，
  Hosted MCP 核准工作流程，以及治理檢查清單。
- **第 6 課－Microsoft Toolbox** (`lesson-6-toolbox/`)：只需定義一次工具，並
  集中管理，另附可執行的使用範例 (`toolbox_agent.py`) ，可透過
  單一 MCP 端點連接 toolbox。
- **第 7 課－多 Agent 與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  Agent-to-Agent (A2A) 通訊協定 (`a2a_server.py`) 公開 agent，並將遠端 agent 作為同級代理使用
  (`a2a_client.py`)。已在線上完成端對端驗證。
- **任務推薦 Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  以 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存庫設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存庫
  ，員工搜尋 agent 會用到該儲存庫 (先前曾有提及，但缺少相關內容).
- **CI smoke test + 靜態檢查閘門** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會在每次 PR
  `py_compile` 及推送時執行 markdown-link-check；另一個/工作會執行 `smoke` AI Smoke Test
  action，針對已部署的 Hosted Agent 進行測試 (OIDC、 `workflow_dispatch`).
- **每一課及根目錄 README 均新增先決條件及設定指引** ，
  (Python 3.12+、 `az login`、模型指引、費用及清理說明).
- <strong>新增旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 已變更
- <strong>品牌重新命名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已在整個課程中統一使用。
- **SDK 遷移** 至目前的 Microsoft Agent Framework 介面 — 範例現在使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 及 **Responses API**, 取代
  較早期的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>鎖定依賴項</strong>: `requirements.txt` 現在會鎖定 `agent-framework`, `agent-framework-foundry`
  及相關套件，而不再安裝未鎖定版本的預發行套件，令範例可重現。
- <strong>環境變數</strong> 已在以下內容中統一： `deploy.py`, `agent.yaml`, `main.py` 及
  `.env.example` 檔案。
- README 架構圖及 agent/情境目錄已重寫，與已發布的程式碼保持一致。

### 已修正
- 修正根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 撰寫先前內容為空的第 3 課 README (評估 + 可觀測性).
- 已取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，應用於
  學習推薦 agent。

### 已棄用 / 已移除
- 已移除所有對已停用的 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現在使用
  **gpt-5.1**; 程式碼範例則使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 即將於 (2026年7月30日)停用；本課程提供的所有模型
  均透過 Microsoft Foundry 提供，且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->