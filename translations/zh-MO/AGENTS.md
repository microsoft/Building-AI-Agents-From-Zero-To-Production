# AGENTS.md

AI 編碼代理程式指引 (及人類貢獻者) 在此儲存庫中工作。如果你是
在此進行變更的自動化代理程式，請先閱讀此檔案並遵循其中指引。

## 本儲存庫的內容

**由零開始建構 AI 代理程式並投入正式環境** 是 Microsoft 的學習課程，旨在教導開發人員
如何設計、建構、評估、部署及操作 AI 代理程式，並使用 **Microsoft Foundry** 及
**Microsoft Agent Framework (MAF)**. 內容按課程順序編排，每課均有一個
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

根目錄文件： `README.md` (由此開始), `MIGRATION-GUIDE.md` (SDK 遷移詳情), `CHANGELOG.md`.

## 基本規則

1. **絕不可提交秘密資料.** 只會追蹤 `*.env.example` 檔案；實際的 `.env` 檔案會
   由 git 忽略。請勿在範例或文件中硬編碼端點、金鑰、權杖或連接字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動產生。絕不可手動編輯；只可在頂層課程
   檔案中修改來源內容。
3. **不可使用已棄用的模型.** 使用 **`gpt-5.1`** 作聊天用途/作評估用途，並使用 **`gpt-5-codex`** 作編碼用途。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`，或任何已退役的模型，亦不要使用 *GitHub Models*
   (將於 2026 年 7 月 30 日退役) — 所有模型均透過 Microsoft Foundry 提供。
4. **使用目前的 SDK 介面.** 範例以 `agent-framework` (中固定的版本為目標 `requirements.txt`)
   並使用 `FoundryChatClient` 及 **Responses API**. 請勿重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>保持術語與時俱進</strong>: *Microsoft Foundry* (不要使用「Azure AI Foundry」), *Microsoft Agent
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

要求： **Python 3.12+**, 、 **Azure CLI**, 以及存取一個 **Microsoft Foundry** 專案
並已部署 GPT-5 系列模型。每課的 README 都會列出其所需的先決條件及環境變數
需求 (請參閱課程 `.env.example` （如有）).

## 執行範例

大部分第 2 課的範例會在本機啟動 **DevUI** ，並使用專用連接埠 (例如 8090–8096)；A2A
伺服器會在第 7 課的連接埠 9000 上監聽。請查看每個範例的文件字串/README，以取得確切指令
及連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 以及 `az login`.

## 驗證變更

目前沒有單元測試套件；驗證方式包括靜態檢查及即時測試：

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例進行位元組碼編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI `static` 工作會執行 `markdown-link-check`
  (設定： `.github/workflows/markdown-link-check-config.json`)。請確認任何新增的外部連結
  均可正常解析 (HTTP 200).
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 會執行 AI Smoke Test 動作
  以測試已部署的託管代理程式 (`workflow_dispatch`、OIDC)即時代理程式執行需要 Azure 存取權。

CI (`static` 工作) 會自動探索 `.py` 檔案，因此新增範例時無需編輯
工作流程。請勿提交無法通過 `py_compile`.

## 提交慣例

- 撰寫內容聚焦、清晰明確且使用祈使句的提交訊息。
- 代理程式協助完成的提交，請加入共同作者尾註：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 請勿提交產生的快取、虛擬環境或 `.env` 檔案 (（全部均已加入 git 忽略清單）。).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程內容 / 課程文字 | `lesson-*/README.md` (僅限來源內容 — 絕不可修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依項目 | `requirements.txt` (版本須固定) |
| 環境變數文件 | `.env.example`、課程層級 `.env.example` |
| CI / 靜態檢查關卡 | `.github/workflows/` |
| AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->