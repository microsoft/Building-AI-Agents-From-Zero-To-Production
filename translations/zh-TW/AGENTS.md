# AGENTS.md

提供給 AI 程式碼代理的指南 (以及人類貢獻者) 在此存放庫中工作的指南。若你是
在此處進行變更的自動化代理，請先閱讀本檔案並遵循其中指示。

## 此存放庫的內容

**從零到正式環境打造 AI 代理** 是 Microsoft 的學習課程，旨在教導開發人員
如何設計、建置、評估、部署及操作 AI 代理，並使用 **Microsoft Foundry** 搭配
**Microsoft Agent Framework (（MAF）)**. 課程內容依序排列成一系列課程，每堂課都包含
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

根目錄文件： `README.md` (從這裡開始), `MIGRATION-GUIDE.md` (SDK 遷移詳細資訊), `CHANGELOG.md`.

## 基本原則

1. **絕不提交密鑰.** 只有 `*.env.example` 檔案會納入版本追蹤；真正的 `.env` 檔案會
   由 git 忽略。請勿在範例或文件中硬編碼端點、金鑰、權杖或連接字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動產生。請勿手動編輯；只在最上層課程的
   檔案中進行來源變更。
3. **不得使用已淘汰的模型.** 使用 **`gpt-5.1`** 進行聊天/評估時使用 **`gpt-5-codex`** 進行程式碼生成。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`，也不得使用任何已停用的模型；此外，請勿使用 *GitHub Models*
   (已於 2026 年 7 月 30 日停用) — 所有模型都透過 Microsoft Foundry 提供服務。模型會依照
   [Learn 公布的時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 將於 2027 年 3 月 17 日停用，而 `gpt-5.1` 將於 2027 年 7 月 13 日停用。每週的
   `check_model_lifecycle.py` 執行會提前 180 天發出警告，並在提前 60 天時失敗。發生這種情況時，請部署
   替代方案、變更預設值、 `.env.example` 檔案， `azure.yaml` 以及文件，並一併重做
   課程的即時檢查，然後再合併。
4. **使用最新的 SDK 介面.** 範例使用固定版本的 Agent Framework 元件套件，版本列於 `requirements.txt`
   並採用 `FoundryChatClient` 和 **Responses API**. 請勿重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新術語</strong>: *Microsoft Foundry* (不要使用「Azure AI Foundry」), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *在自己的 AKS 叢集上託管的代理 (自備 AKS，預覽版)*.

## 設定

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

需求： **Python 3.12+**, 、 **Azure CLI**, 以及存取 **Microsoft Foundry** 專案的權限
且其中已部署 GPT-5 系列模型。每堂課的 README 都會列出各自的必要條件和所需環境變數
。 (請參閱課程層級的 `.env.example` （若有提供）).

## 執行範例

大多數第 2 課的範例會在本機啟動 **DevUI** 並使用專用連接埠 (例如 8090–8096)；第 7 課的 A2A
伺服器會在連接埠 9000 上接聽。請查看各範例的文件字串/README，以取得確切的命令
和連接埠。由於範例會呼叫即時的 Foundry 端點，因此需要有效的 `.env` 以及 `az login`.

## 驗證變更

使用 [README 中的驗證命令](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件 `requirements.txt`.

- **靜態檢查： (必須在提交前通過):** 對每個範例進行位元組碼編譯。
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
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile，讀取任何 README 或
  `.env.example` 未記錄的變數，或 CI 矩陣中缺少測試套件，就會讓建置失敗。它也會掃描來源，檢查是否有
  已停用的模型、舊版用戶端、GitHub Models 端點，以及即時識別資訊或密鑰。其
  訊息會指出檔案和規則，但不會顯示比對到的值。
- **azd 定義和文件中記載的命令:** ： `manifests` CI 工作會安裝列出的 azd 擴充功能
  於 `.github/azd-extensions.txt`中，每次都會執行 `azd ai agent doctor --local-only` 以及 `azure.yaml` ，並執行
  ，以檢查 Markdown 範例和 `python .github/scripts/check_azd_docs.py`中缺少的命令、子命令及旗標
  GitHub Actions `run:` 區塊。 `azd` CLI。提取要求會使用固定版本的 azd 和
  擴充功能；每週排程也會執行最新版本
  ，因此上游變更會先在此顯現，再影響學習者。請在程式碼區塊前一行放置 (`azd ext install
  microsoft.foundry`)，以略過刻意展示已停用命令的範例。
  `docs-check: skip` 在本機安裝相同的擴充功能，然後從存放庫根目錄執行指令碼。
  在本機，安裝相同的擴充功能，然後從存放庫根目錄執行指令碼。
- **模型生命週期:** 會在每週排程及手動執行時執行 (而不會在提取要求時執行，因為它會讀取
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` 找出來源中使用的每個模型名稱，
  並與 Learn 的停用時程進行比對。它會在模型停用前 180 天發出警告，並在停用前
  60 天或模型已停用時失敗。課程禁止使用的模型會略過。
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 可呼叫現有的託管
  預設提示，或受管理的測試框架部署 (`workflow_dispatch` 位於 `main`，以及 OIDC).
  提取要求檢查不需要 Azure 認證或部署。AKS 託管課程
  (第 8 課) 僅以離線方式涵蓋：單元測試和 `azd ai agent doctor --local-only`.

CI 會自動探索 `.py` 檔案及 `azure.yaml` 定義，因此新增範例無須修改
工作流程。新的測試套件 (在 `tests/` 資料夾旁邊的 `requirements.txt`) 需要在
`python-samples` 矩陣中加入一筆項目；在加入之前，合約測試會失敗。請勿提交會導致
`py_compile`.

## 提交慣例

- 撰寫範圍明確、語意清楚且使用祈使語氣的提交訊息。
- 由代理協助的提交需包含共同作者資訊：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 請勿提交產生的快取、虛擬環境或 `.env` 檔案 (這些檔案都由 git 忽略).

## 特定變更的位置

| 變更項目 | 位置 |
|--------|----------|
| 課程敘述 / 課程文字 | `lesson-*/README.md` (僅限來源 — 絕不可 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依性 | `requirements.txt` 檔案 (版本請維持固定)。Dependabot 每週會開啟分組更新；只有在課程驗證工作流程通過時才合併 |
| 環境變數文件 | `.env.example`、課程層級的 `.env.example` |
| CI / 靜態檢查 | `.github/workflows/` |
| AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->