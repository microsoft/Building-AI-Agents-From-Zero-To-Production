# 更新日誌

所有對 **從零開始建構 AI 代理直至投產** 的重要變更均記錄於此。

格式以 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是一套持續更新的課程，而非按版本發佈的軟件套件，因此條目按
一組變更落實的日期分類，而非按語義化版本編號分類。

## 2026 年 7 月 13 日

### 新增
- <strong>公開分享前的儲存庫整理</strong> — 強化了 `.gitignore` ，加入專用的
  Python / notebook / 機密資料 / 作業系統章節 (包括 env 檔案變體、 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同時繼續追蹤每個 `*.env.example`
  。新增了這份 `CHANGELOG.md`、一份 `AGENTS.md` 貢獻者/代理指南，以及課程技能
  檔案。

### 變更
- 準備公開分享儲存庫：從已發佈的文件中清除個人及實際環境的識別資料
  (帳戶、專案、資源群組及身分名稱) ，並將內部
  現代化/差距分析報告移出儲存庫 (其面向學員的摘要載於本
  更新日誌).

## [2026 Foundry modernisation]

全面更新技術、術語及課程內容，使課程與
**Microsoft Foundry 2026** 平台保持一致。程式碼層面的遷移詳情請參閱 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 課－生產環境託管代理** (`lesson-5-hosted-agents-production/`)：託管代理與
  Capability Hosts 的比較、自備 Cosmos DB / Storage / AI Search、記憶及執行緒持久化、
  Hosted MCP 核准工作流程，以及管治檢查清單。
- **第 6 課－Microsoft Toolbox** (`lesson-6-toolbox/`)：定義一次工具，並
  集中管理；另提供可執行的使用範例 (`toolbox_agent.py`) ，透過
  單一 MCP 端點連接 toolbox。
- **第 7 課－多代理與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  Agent-to-Agent (A2A) 協定 (`a2a_server.py`) 公開代理，並以對等方方式使用遠端代理
  (`a2a_client.py`)。已在實際環境中完成端到端驗證。
- <strong>任務推薦代理</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 遠端 MCP 伺服器作為工具，實作第 1 課情境 2。
- <strong>向量儲存區設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存區
  ，供員工搜尋代理使用 (此前曾提及但未提供).
- **CI 冒煙測試及靜態檢查關卡** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會執行
  `py_compile` 及 markdown-link-check，涵蓋每次 PR/推送；另一個 `smoke` 工作會針對已部署的託管代理執行 AI Smoke Test
  action (OIDC、 `workflow_dispatch`).
- <strong>先決條件及設定指引</strong> 已加入每一課及根目錄 README
  (Python 3.12+、 `az login`、模型指引、費用及清理).
- <strong>全新旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已在整個課程中更名。
- **SDK 遷移** 至目前的 Microsoft Agent Framework API 介面 — 範例現時使用
  `agent-framework` `1.2.0` 配合 `FoundryChatClient` 及 **Responses API**, ，取代
  以往的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>鎖定依賴套件版本</strong>: `requirements.txt` 現已鎖定 `agent-framework`, `agent-framework-foundry`
  及相關套件的版本，不再安裝未鎖定版本的預發行版，令範例可重現。
- <strong>環境變數</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 及
  `.env.example` 檔案之間統一。
- README 架構圖及代理/情境目錄已重寫，以符合已交付的程式碼。

### 修正
- 修正根目錄 README 中指向第 4 課的失效連結 (`lesson-4-agentdeployment`).
- 編寫此前空白的第 3 課 README (評估及可觀測性).
- 取代 `asyncio.get_event_loop().run_until_complete` 中已棄用的
  學習推薦代理模式。

### 已棄用 / 已移除
- 移除所有對已停用的 **GPT-4o / GPT-4.1** 模型的使用。聊天及評估範例現時使用
  **gpt-5.1**; ；程式編寫範例使用 **gpt-5-codex**.
- 已記錄 **GitHub Models** 即將停用 (2026 年 7 月 30 日)；本課程透過
  Microsoft Foundry 提供所有模型，不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->