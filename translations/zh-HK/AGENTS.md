# AGENTS.md

AI 編碼代理的指引 (及人類貢獻者) 在此儲存庫工作。如果你是
在此作出修改的自動化代理，請先閱讀此檔案並遵循其中指引。

## 此儲存庫的內容

**由零開始打造生產級 AI 代理** 是 Microsoft 的學習課程，教開發人員
如何設計、建置、評估、部署及操作 AI 代理，並使用 **Microsoft Foundry** 及
**Microsoft Agent Framework (MAF)**. 課程內容以一系列課堂編排，每堂課都附有
`README.md` 及可執行的 Python 範例。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

根目錄文件： `README.md` (由此開始), `MIGRATION-GUIDE.md` (SDK 遷移詳情), `CHANGELOG.md`.

## 黃金法則

1. **切勿提交機密資料.** 只有 `*.env.example` 檔案會納入版本控制；實際的 `.env` 檔案會被
   git 忽略。請勿在範例或文件中硬編碼端點、金鑰、權杖或連線字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動產生。切勿手動編輯；只可修改最上層課堂中的來源
   檔案。
3. **不得使用已棄用的模型.** 聊天使用 **`gpt-5.1`** ；評估使用/，而程式編寫使用 **`gpt-5-codex`** 。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`或任何已停用的模型，也請勿使用 *GitHub Models*
   (已於 2026 年 7 月 30 日停用) — 所有模型均透過 Microsoft Foundry 提供。模型會按照
   [Learn 公布的時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 將於 2027 年 3 月 17 日停用，而 `gpt-5.1` 則將於 2027 年 7 月 13 日停用。每週的
   `check_model_lifecycle.py` 執行會提前 180 日發出警告，並於提前 60 日時失敗。遇到這種情況時，請部署
   替代模型，並一併更新預設值、 `.env.example` 檔案 `azure.yaml` 及文件，然後重新執行
   各課堂的即時檢查，再合併變更。
4. **使用目前的 SDK 介面.** 範例使用固定在 `requirements.txt`
   中的 Agent Framework 元件套件，並採用 `FoundryChatClient` 及 **Responses API**. 請勿重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新術語</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *在自有 AKS 叢集上託管的代理 (自備 AKS，預覽版)*.

## 設定

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

要求： **Python 3.12+**, 、 **Azure CLI**, ，以及存取一個 **Microsoft Foundry** 專案
，並在其中部署 GPT-5 系列模型。每份課堂 README 都會列出該課堂本身的先決條件及所需的環境變數
。 (如有提供，請參閱課堂層級的 `.env.example` 。).

## 執行範例

大部分 lesson-2 範例都會在本機啟動 **DevUI** ，並使用專用連接埠 (，例如 8090–8096)；lesson 7 的 A2A
伺服器會在連接埠 9000 上接聽。請查看每個範例的 docstring/README，以取得確切指令
及連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 及 `az login`.

## 驗證變更

請使用 [README 中的驗證指令。](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件 `requirements.txt`.

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例執行位元組編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI 會使用 lychee 檢查所有來源 Markdown。離線檢查本機錨點
  ，並使用 `.github/lychee.toml`.
- **離線合約測試:** `tests/test_repository_contracts.py` 若 azd
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile，讀取 README 或
  `.env.example` 未記錄的變數，或測試套件未列入 CI 矩陣，便會令建置失敗。它亦會掃描來源，檢查是否有
  已停用的模型、舊版用戶端、GitHub Models 端點，以及即時識別碼或機密資料。錯誤
  訊息會指出檔案及規則，但不會顯示符合項目的值。
- **azd 定義及已記錄的指令:** CI 作業會安裝 `manifests` 中列出的 azd 擴充功能，
  接著 `.github/azd-extensions.txt`在每個 `azd ai agent doctor --local-only` 上執行 `azure.yaml` 找到的項目，並執行
  ，以檢查 Markdown 範例及 `python .github/scripts/check_azd_docs.py`GitHub Actions
  中是否有 `run:` 指令、子指令及旗標未列於已安裝的 `azd` CLI。提取要求會使用固定版本的 azd 及
  擴充功能；每週排程亦會執行最新版本，
  因此上游變更會先在該處顯示，然後才會影響學員。在程式碼區塊前一行加入 (`azd ext install
  microsoft.foundry`)，即可略過刻意展示已停用指令的範例。
  `docs-check: skip` 在本機安裝相同的擴充功能，然後從儲存庫根目錄執行指令碼。
  。
- **模型生命週期:** 會按每週排程及手動執行 (進行，但不會在提取要求上執行，因為它會讀取
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ，找出來源中使用的每個模型名稱，並與 Learn 的停用時間表比較。它會在停用前 180 日發出警告，並在停用前
  60 日或模型已停用時令檢查失敗。課程禁止使用的模型會被忽略。
  。
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 可以呼叫現有的託管
  預設提示，或受管理的測試框架部署 (`workflow_dispatch` ； `main`使用 OIDC).
  。提取要求檢查不需要 Azure 認證或部署。AKS 託管課堂
  (第 8 課) 只會以離線方式檢查：單元測試及 `azd ai agent doctor --local-only`.

CI 會自動尋找 `.py` 檔案及 `azure.yaml` 定義，因此無須編輯工作流程便可涵蓋新範例。新增測試套件時，
工作流程 (中的 `tests/` 資料夾旁邊的 `requirements.txt`) 需要加入一個項目；在新增項目前，合約測試會失敗。切勿提交未能通過
`python-samples` 矩陣檢查的程式碼。
`py_compile`.

## 提交慣例

- 提交內容應聚焦，並使用清晰、祈使式的訊息。
- 由代理協助建立的提交，請加入共同作者尾註：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 請勿提交產生的快取、虛擬環境或 `.env` 檔案 (（這些檔案均已被 git 忽略）。).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程內容 / 課堂文字 | `lesson-*/README.md` (只修改來源內容 — 切勿修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依項目 | `requirements.txt` 檔案 (請固定版本)。Dependabot 每週會建立分組更新；只有在課程驗證工作流程通過後才合併 |
| 環境變數文件 | `.env.example`、課堂層級的 `.env.example` |
| CI / 靜態檢查關卡 | `.github/workflows/` |
| AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->