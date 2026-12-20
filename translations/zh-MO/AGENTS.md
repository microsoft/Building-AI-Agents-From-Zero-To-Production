# AGENTS.md

AI 編碼代理程式的指引 (及人類貢獻者) 在此存放庫中工作。如果你是
在此處進行變更的自動化代理程式，請先閱讀此檔案並遵循其中指引。

## 本存放庫的內容

**從零開始構建 AI 代理程式，直至投入生產** 是 Microsoft 的學習課程，旨在教導開發人員
設計、構建、評估、部署及操作 AI 代理程式，並透過 **Microsoft Foundry** 使用
**Microsoft Agent Framework (MAF)**. 內容按一系列課程編排，每節課均附有一個
`README.md` 以及可執行的 Python 範例。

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

根目錄文件： `README.md` (從這裡開始), `MIGRATION-GUIDE.md` (SDK 遷移詳情), `CHANGELOG.md`.

## 基本原則

1. **絕不提交機密資料.** 只有 `*.env.example` 檔案會納入版本控制；實際的 `.env` 檔案會
   被 git 忽略。不要在範例或文件中寫死端點、金鑰、權杖或連線字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動生成。絕不要手動編輯；只在頂層課程的
   檔案中修改來源內容。
3. **不可使用已棄用的模型.** 使用 **`gpt-5.1`** 作聊天之用/作評估之用，以及 **`gpt-5-codex`** 作編碼之用。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`或任何已停用的模型，也不要使用 *GitHub Models*
   (已於 2026 年 7 月 30 日停用) — 所有模型均透過 Microsoft Foundry 提供。模型會按照
   [Learn 公布的時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   於 2026 年 12 月 10 日為準 `gpt-5-codex` 於 2027 年 3 月 17 日停用，而 `gpt-5.1` 則於 2027 年 7 月 13 日停用。每週的
   `check_model_lifecycle.py` 執行會提前 180 日發出警告，並在提前 60 日時失敗。出現這種情況時，請部署
   替代模型，同時更新預設值、 `.env.example` 檔案 `azure.yaml` 及文件，並一併重複執行
   各課程的即時檢查，然後再合併。
4. **使用目前的 SDK 介面.** 範例使用在 `requirements.txt`
   中指定版本的 Agent Framework 元件套件，並配合 `FoundryChatClient` 及 **Responses API**. 不要重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>保持術語更新</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
   Framework<em>, </em>託管代理程式<em>, </em>功能主機<em>, </em>Microsoft Toolbox*, *MCP / 託管 MCP*, *A2A*,
   *在自己的 AKS 叢集上託管的代理程式 (自帶 AKS，預覽版)*.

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
並已部署 GPT-5 系列模型。每節課的 README 都會列出各自的先決條件及所需的環境變數
。 (如需相關內容，請參閱課程層級的 `.env.example` （如有）。).

## 執行範例

大部分第 2 課的範例會在本機啟動 **DevUI** 並使用專用連接埠 (例如 8090–8096)；第 7 課的 A2A
伺服器會在連接埠 9000 上監聽。請查看各範例的 docstring/README，以取得確切指令
及連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 及 `az login`.

## 驗證變更

使用 [README 中的驗證指令。](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件 `requirements.txt`.

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例執行位元組碼編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI 會使用 lychee 檢查所有來源 Markdown。在離線狀態下檢查本機錨點
  及公開連結，使用 `.github/lychee.toml`.
- **離線合約測試:** `tests/test_repository_contracts.py` 若 azd
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile，讀取任何 README 或
  `.env.example` 未有記錄的變數，或測試套件未列入 CI 矩陣，便會令建置失敗。測試亦會掃描來源，檢查
  已停用的模型、舊版用戶端、GitHub Models 端點，以及即時識別碼或機密資料。測試
  訊息會指出檔案及規則，但不會顯示相符的值。
- **azd 定義及文件中記錄的指令:** 該 `manifests` CI 工作會安裝列出的 azd 擴充功能
  於 `.github/azd-extensions.txt`，並在每個 `azd ai agent doctor --local-only` 中執行 `azure.yaml` 所找到的項目，並執行
  ，以檢查 Markdown 範例及 `python .github/scripts/check_azd_docs.py`。
  GitHub Actions `run:` 會檢查 `azd` 已安裝 CLI 中不存在的指令、子指令及旗標。提取要求會使用指定版本的 azd 及
  擴充功能；每週排程亦會執行最新版本
  。 (`azd ext install
  microsoft.foundry`)因此，上游變更會在影響學員之前先在此顯示。若要豁免刻意展示已停用指令的範例，請在程式碼區塊前一行加上
  `docs-check: skip` 。
  在本機安裝相同的擴充功能，然後從存放庫根目錄執行指令碼。
- **模型生命週期:** 會在每週排程及手動執行時執行 (而不會在提取要求時執行，因為它會讀取
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ，找出來源中使用的每個模型名稱
  ，並與 Learn 的停用時間表進行比對。它會在模型停用前 180 日發出警告，並在停用前
  60 日或模型停用後令檢查失敗。課程禁止使用的模型不會納入檢查。
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 可呼叫現有的託管
  預設提示或受管理的測試框架部署 (`workflow_dispatch` ，並使用 `main`OIDC).
  提取要求檢查不需要 Azure 認證或部署。AKS 託管課程
  (第 8 課) 只會以離線方式檢查：單元測試及 `azd ai agent doctor --local-only`.

CI 會自動搜尋 `.py` 檔案及 `azure.yaml` 定義，因此新增範例無須修改
工作流程。新增測試套件時， (其 `tests/` 旁邊的資料夾 `requirements.txt`) 必須在
`python-samples` 矩陣中列出一項；在加入前，合約測試會失敗。請勿提交會導致
`py_compile`.

## 提交慣例

- 提交內容應聚焦，並使用清晰、祈使式的訊息。
- 使用 AI 協助的提交時，請加入共同作者尾註：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 不要提交產生的快取、虛擬環境或 `.env` 檔案 (這些均已由 git 忽略).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程內容 / 課程文字 | `lesson-*/README.md` (只修改來源檔案 — 絕不修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依項目 | `requirements.txt` 檔案 (固定版本)。Dependabot 每週會提出分組更新；只有在課程驗證工作流程通過後才合併 |
| 環境變數文件 | `.env.example`、課程層級的 `.env.example` |
| CI / 靜態檢查關卡 | `.github/workflows/` |
| AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->