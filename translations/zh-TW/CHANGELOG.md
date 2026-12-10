# 變更紀錄

所有重大變更 **從零打造 AI 代理程式到正式環境** 均記錄於此。

格式依據 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本課程是持續更新的課程內容，而非採用版本控管的軟體套件，因此各項目依
一組變更發布的日期分組，而非依語意版本號分組。

## 2026 年 7 月 13 日

### 新增
- <strong>適用於公開分享的儲存庫整潔措施</strong> — 強化了 `.gitignore` 並新增專用的
  Python / 筆記本 / 密鑰 / 作業系統區段 (（環境變數檔案變體， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)），同時保留所有 `*.env.example`
  追蹤中的檔案。新增本 `CHANGELOG.md`、一份 `AGENTS.md` 貢獻者/代理程式指南，以及課程技能
  檔案。

### 變更
- 為公開分享做好儲存庫準備：移除已發布文件中的個人及即時環境識別資訊
  (帳戶、專案、資源群組及身分識別名稱) 並將內部的
  現代化/差距分析報告移出儲存庫 (其面向學員的摘要刊載於本
  變更紀錄).

## [2026 Foundry modernisation]

全面更新技術、術語及課程內容，使課程與
**Microsoft Foundry 2026** 平台保持一致。請參閱 `MIGRATION-GUIDE.md` 程式碼層級的遷移詳細資訊。

### 新增
- **第 5 課－正式環境託管代理程式** (`lesson-5-hosted-agents-production/`)：託管代理程式與
  功能主機、自備 Cosmos DB / 儲存體 / AI Search、記憶體與對話串持續性、
  託管 MCP 核准工作流程，以及治理檢查清單。
- **第 6 課－Microsoft Toolbox** (`lesson-6-toolbox/`)：定義一次工具並集中管理
  另附可執行的使用範例 (`toolbox_agent.py`) 透過
  單一 MCP 端點連接工具箱。
- **第 7 課－多代理程式與 A2A** (`lesson-7-multi-agent-a2a/`)：透過開放的
  代理程式對代理程式 (A2A) 通訊協定 (`a2a_server.py`) 公開代理程式，並將遠端代理程式作為同儕使用
  (`a2a_client.py`)。已完成即時端對端驗證。
- <strong>任務推薦代理程式</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  實作第 1 課情境 2，並使用 GitHub 遠端 MCP 伺服器作為工具。
- <strong>向量儲存體設定指令碼</strong> (`setup_vector_store.py`)：建立並填入向量儲存體
  員工搜尋代理程式依賴此儲存體 (先前有提及但未提供).
- **CI 冒煙測試與靜態檢查關卡** (`.github/workflows/smoke-test-hosted-agent.yml`)：一個 `static` 工作會在每個 PR
  `py_compile` 及推送時執行 markdown-link-check；另一個/工作會執行 AI 冒煙測試 `smoke` 工作會執行
  動作，針對已部署的託管代理程式進行測試（ (OIDC、 `workflow_dispatch`).
- <strong>先決條件與設定指南</strong> 已新增至每一課及根目錄 README
  (Python 3.12 以上版本、 `az login`模型指南、成本與清理).
- <strong>全新旗艦文件</strong>: `MIGRATION-GUIDE.md`.

### 變更
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已套用至整個課程。
- **SDK 遷移** 至目前的 Microsoft Agent Framework 介面——範例現在使用
  `agent-framework` `1.2.0` 搭配 `FoundryChatClient` 以及 **Responses API**, 取代
  先前的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定相依項目版本</strong>: `requirements.txt` 現在會固定 `agent-framework`, `agent-framework-foundry`
  及相關套件的版本，而非安裝未固定版本的預先發行版，讓範例可重現。
- <strong>環境變數</strong> 已在以下項目間保持一致： `deploy.py`, `agent.yaml`, `main.py` 以及
  `.env.example` 檔案。
- README 架構圖及代理程式/情境目錄已重寫，以符合已發布的程式碼。

### 修正
- 修正根目錄 README 中失效的第 4 課連結 (`lesson-4-agentdeployment`).
- 撰寫先前內容空白的第 3 課 README (評估與可觀測性).
- 取代已棄用的 `asyncio.get_event_loop().run_until_complete` 模式，用於
  學習建議代理程式。

### 已棄用 / 已移除
- 移除所有對已停用 **GPT-4o / GPT-4.1** 模型的使用。聊天與評估範例現在使用
  **gpt-5.1**; 程式碼範例使用 **gpt-5-codex**.
- 已說明 **GitHub Models** 即將停用 (2026 年 7 月 30 日)；課程透過 Microsoft Foundry 提供所有模型
  且不依賴 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->