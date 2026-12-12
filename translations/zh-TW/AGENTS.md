# AGENTS.md

提供 AI 程式碼代理與 (人類貢獻者的指引) 在此儲存庫中工作時適用。如果你是
在此進行變更的自動化代理，請先閱讀此檔案並遵循其中指示。

## 此儲存庫的內容

**從零開始打造可投入正式環境的 AI 代理** 是 Microsoft 的學習課程，旨在教導開發人員
如何設計、建置、評估、部署及操作 AI 代理，並使用 **Microsoft Foundry** 搭配
**Microsoft Agent Framework (MAF)**. 課程內容依序分成多個單元，每個單元都包含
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

## 基本規則

1. **絕不可提交機密資料.** 只有 `*.env.example` 檔案會納入追蹤；真正的 `.env` 檔案則會
   由 git 忽略。請勿在範例或文件中硬編碼端點、金鑰、權杖或連線字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些檔案會由
   翻譯 GitHub Action 自動產生。絕不可手動編輯；只在最上層單元
   檔案中修改來源內容。
3. **不得使用已棄用的模型.** 使用 **`gpt-5.1`** 進行聊天/進行評估，並使用 **`gpt-5-codex`** 進行程式碼撰寫。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`，也不要使用任何已退役的模型，並且不要使用 *GitHub Models*
   (已於 2026 年 7 月 30 日退役) — 所有模型都透過 Microsoft Foundry 提供服務。模型會依照
   [Learn 公布的時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 將於 2027 年 3 月 17 日退役，而 `gpt-5.1` 則將於 2027 年 7 月 13 日退役。每週
   `check_model_lifecycle.py` 執行會提前 180 天發出警告，並在提前 60 天時失敗。發生這種情況時，請部署
   替代模型、變更預設值， `.env.example` 檔案 `azure.yaml` 與文件，並一併更新，然後在合併前重新執行
   各單元的即時檢查。
4. **使用目前的 SDK 介面.** 範例使用固定版本的 Agent Framework 元件套件，並將其指定在 `requirements.txt`
   中，同時使用 `FoundryChatClient` 以及 **Responses API**. 請勿重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>採用目前的術語</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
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

需求： **Python 3.12+**, 、 **Azure CLI**, 以及可存取 **Microsoft Foundry** 專案的權限
並且該專案已部署 GPT&#45;5 系列模型。每個單元的 README 都會列出其各自的先決條件與所需的環境變數
。 (請參閱單元層級的 `.env.example` （若有提供）。).

## 執行範例

大多數 lesson&#45;2 範例會在本機啟動 **DevUI** 並使用專用連接埠 (例如 8090–8096)；lesson 7 的 A2A
伺服器會在連接埠 9000 上接聽。請查看每個範例的 docstring/README，以確認確切的命令
與連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 以及 `az login`.

## 驗證變更

使用 [README 中的驗證命令](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件 `requirements.txt`.

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例進行位元組碼編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI 會使用 lychee 檢查所有來源 Markdown。請離線檢查本機錨點
  並使用 `.github/lychee.toml`.
- **離線合約測試:** `tests/test_repository_contracts.py` 若 azd
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile，讀取 README 或
  `.env.example` 未記載的變數，或測試套件未列入 CI 矩陣，就會使建置失敗。它也會掃描來源，檢查
  已退役的模型、舊版用戶端、GitHub Models 端點，以及即時識別碼或機密資料。其
  訊息會指出檔案和規則，絕不會顯示符合條件的值。
- **azd 定義與文件記載的命令:** 該 `manifests` CI 工作會安裝列於
  中的 azd 擴充功能， `.github/azd-extensions.txt`並在每個 `azd ai agent doctor --local-only` 找到的項目上執行 `azure.yaml` ，以及執行
  ，以檢查 Markdown 範例和 `python .github/scripts/check_azd_docs.py`GitHub Actions
  區塊中的 `run:` 命令、子命令與旗標是否存在於已安裝的 `azd` CLI 中。提取要求會使用固定版本的 azd 和
  擴充功能；每週排程也會執行最新版本
  ，因此上游變更會在影響學員之前先顯示於此。請在程式碼區塊前一行加入 (`azd ext install
  microsoft.foundry`)，以排除刻意展示已退役命令的範例。
  `docs-check: skip` 在本機安裝相同的擴充功能，接著從儲存庫根目錄執行指令碼。
  模型生命週期
- **在每週排程和手動執行時:** 而非提取要求，因為它會讀取 (Microsoft Learn
  找出來源中使用的所有模型名稱，並與 Learn 的退役時程進行比對。它會在模型退役前 180 天發出警告，並在退役前), `python .github/scripts/check_model_lifecycle.py` 60 天時，或模型退役後使檢查失敗。課程禁止使用的模型會予以忽略。
  煙霧測試
  可以呼叫現有的託管部署，例如
- **預設提示或受管理的測試工具部署:** `.github/workflows/smoke-test-hosted-agent.yml` 位於
  ；OIDC (`workflow_dispatch` 不需要 Azure 認證或部署即可執行提取要求檢查。AKS 託管單元 `main`（第 8 單元）).
  僅以離線方式涵蓋：單元測試與
  (CI 會自動探索) 檔案與 `azd ai agent doctor --local-only`.

定義，因此新增範例也會納入檢查，無須修改 `.py` 工作流程。新增的測試套件 `azure.yaml` 若其
資料夾位於某個 (旁邊，則需要在 `tests/` 矩陣中新增一個項目；在新增之前，合約測試會失敗。請勿提交無法通過 `requirements.txt`) 提交慣例
`python-samples` 撰寫精簡且明確、使用祈使語氣的提交訊息。
`py_compile`.

## 代理協助產生的提交中，請加入共同作者尾註：

- &#45; 請勿提交產生的快取、虛擬環境或
- 檔案
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
這些都會由 git 忽略 `.env` 在何處進行特定變更 (變更項目).

## 位置

| 課程內容 | 單元文字 |
|--------|----------|
| 僅限來源檔案 — 絕不可 / 可執行程式碼 | `lesson-*/README.md` (相依性 `translations/`) |
| 檔案 | `lesson-*/**.py`, `setup_vector_store.py` |
| 版本必須固定 | `requirements.txt` 。Dependabot 每週會建立分組更新；只有在課程驗證工作流程通過時才合併 (環境變數文件)、單元層級 |
| CI | `.env.example`靜態檢查關卡 `.env.example` |
| AI 助理的課程技能 / 課程中供 AI 助理使用的技能 | `.github/workflows/` |
| 課程技能（適用於 AI 助理） | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->