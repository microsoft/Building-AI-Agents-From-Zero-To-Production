# AGENTS.md

AI 程式設計代理的指引 (與人類貢獻者) 在此儲存庫中工作。如果你是要在此處進行變更的
自動化代理，請先閱讀此檔案並遵循其中指示。

## 此儲存庫的內容

**從零到正式環境打造 AI 代理** 是 Microsoft 的學習課程，旨在教導開發人員
如何設計、建置、評估、部署及操作 AI 代理，並使用 **Microsoft Foundry** 搭配
**Microsoft Agent Framework (MAF)**. 課程內容以一系列課程編排，每個課程都包含
`README.md` 以及可執行的 Python 範例。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

根目錄文件： `README.md` (從這裡開始), `MIGRATION-GUIDE.md` (SDK 遷移詳細資訊), `CHANGELOG.md`.

## 重要規則

1. **絕不可提交密碼或金鑰等機密.** 只有 `*.env.example` 檔案會納入追蹤；實際的 `.env` 檔案會
   由 git 忽略。請勿在範例或文件中硬編碼端點、金鑰、權杖或連線字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動產生。絕不可手動編輯；請只在頂層課程
   檔案中修改來源內容。
3. **請勿使用已棄用的模型.** 使用 **`gpt-5.1`** 進行聊天/評估，以及 **`gpt-5-codex`** 進行程式碼撰寫。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`或任何已停用的模型，也請勿使用 *GitHub Models*
   (將於 2026 年 7 月 30 日停止服務) — 所有模型均透過 Microsoft Foundry 提供。
4. **使用目前的 SDK 介面.** 範例的目標版本為 `agent-framework` (中釘選的版本 `requirements.txt`)
   並使用 `FoundryChatClient` 以及 **Responses API**. 請勿重新引入舊版的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新的術語</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## 設定

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

需求： **Python 3.12+**, 、 **Azure CLI**, 以及下列項目的存取權： **Microsoft Foundry** 專案
且已部署 GPT-5 系列模型。每個課程的 README 都會列出該課程的必要條件及環境變數
需求 (請參閱課程層級的 `.env.example` （如有提供）).

## 執行範例

大多數 lesson-2 範例會在專用連接埠上啟動本機 **DevUI** ， (例如 8090–8096)；A2A
伺服器在 lesson 7 中會使用連接埠 9000。請查看每個範例的文件字串/和 README，以取得確切的指令
和連接埠。由於範例會呼叫線上的 Foundry 端點，因此需要有效的 `.env` 以及 `az login`.

## 驗證變更

此儲存庫沒有單元測試套件；驗證方式為靜態檢查與線上測試：

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例進行位元組編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI `static` 工作會執行 `markdown-link-check`
  (設定： `.github/workflows/markdown-link-check-config.json`)。請確認任何新增的外部連結
  可正常連線 (HTTP 200).
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 會執行 AI Smoke Test 動作
  以測試已部署的託管代理 (`workflow_dispatch`、OIDC)。執行線上代理需要 Azure 存取權限。

CI (`static` 工作) 會自動尋找 `.py` 檔案，因此新增範例時無須修改
工作流程。請勿提交無法通過 `py_compile`.

## 提交慣例

- 撰寫範圍明確、使用祈使語氣且清楚易懂的提交訊息。
- 使用代理協助的提交，請加入共同作者標記：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 請勿提交產生的快取、虛擬環境或 `.env` 檔案 (全部都由 git 忽略).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程敘述 / 課程文字 | `lesson-*/README.md` (僅限來源檔案 — 絕不可修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依性 | `requirements.txt` (請固定版本) |
| 環境變數文件 | `.env.example`，課程層級 `.env.example` |
| CI / 靜態檢查關卡 | `.github/workflows/` |
| 提供給 AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->