# AGENTS.md

AI 編碼代理指南 (及人類貢獻者) 在此儲存庫中工作。
如果你是在此作出變更的自動化代理，請先閱讀此檔案並遵循其中指引。

## 本儲存庫簡介

**從零到投入生產環境的 AI 代理** 是 Microsoft 的學習課程，教授開發人員
如何設計、建置、評估、部署及操作 AI 代理，並以 **Microsoft Foundry** 作為平台，使用
**Microsoft Agent Framework (MAF)**. 內容按課程順序編排，每課均附有
`README.md` 可執行的 Python 範例。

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

## 基本規則

1. **絕不提交機密資料.** 只有 `*.env.example` 檔案會納入版本控制；實際的 `.env` 檔案會
   由 git 忽略。切勿在範例或文件中硬編碼端點、金鑰、權杖或連接字串。
2. **切勿修改 `translations/` 或 `translated_images/`.** 這些檔案由
   翻譯 GitHub Action 自動產生。切勿手動編輯；只在頂層課程的
   檔案中修改來源內容。
3. **不使用已棄用的模型.** 使用 **`gpt-5.1`** 作聊天/評估及 **`gpt-5-codex`** 編碼。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`，亦不得使用任何已退役的模型，並且不得使用 *GitHub Models*
   (已於 2026 年 7 月 30 日退役) — 所有模型均透過 Microsoft Foundry 提供。模型會按
   [Learn 公布的時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 將於 2027 年 3 月 17 日退役，而 `gpt-5.1` 將於 2027 年 7 月 13 日退役。每週的
   `check_model_lifecycle.py` 執行會提前 180 天發出警告，並於提前 60 天時失敗。發生此情況時，請部署
   替代模型，並一併更新預設值、 `.env.example` 檔案、 `azure.yaml` 及文件，然後重新執行
   課程的即時檢查，再進行合併。
4. **使用目前的 SDK 介面.** 範例使用固定在 `requirements.txt`
   的 Agent Framework 元件套件，並使用 `FoundryChatClient` 及 **Responses API**. 切勿重新引入舊有的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新術語</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *在你自己的 AKS 叢集上代管的代理 (BYO AKS，預覽版)*.

## 設定

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

先決條件： **Python 3.12+**, 、 **Azure CLI**, ，以及可存取 **Microsoft Foundry** 專案的權限
專案須已部署 GPT-5 系列模型。每課的 README 均列出其先決條件及所需的環境變數
。 (請參閱課程層級的 `.env.example` （如有）).

## 執行範例

大多數第 2 課範例會啟動本機 **DevUI** ，並使用專用連接埠 (（例如 8090–8096）)；A2A
伺服器在第 7 課使用連接埠 9000。請查看各範例的文件字串/和 README，確認確切指令
及連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 和 `az login`.

## 驗證變更

使用 [README 中的驗證指令](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件 `requirements.txt`.

- **靜態檢查 (必須在提交前通過):** 對每個範例進行位元組碼編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI 使用 lychee 檢查所有來源 Markdown。以離線方式檢查本機錨點
  ，並使用 `.github/lychee.toml`.
- **離線合約測試:** `tests/test_repository_contracts.py` 若 azd
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile、讀取任何 README 或
  `.env.example` 未記錄的變數，或測試套件未列入 CI 矩陣，便會令建置失敗。它亦會掃描來源，檢查已退役模型、舊版用戶端、GitHub Models 端點，以及即時識別碼或機密資料。其
  訊息
  會指出檔案和規則，絕不顯示匹配的值。
- **azd 定義和文件所載指令:** 該 `manifests` CI 工作會安裝所列出的 azd 擴充功能
  在 `.github/azd-extensions.txt`，並在每個 `azd ai agent doctor --local-only` 上執行 `azure.yaml` 所找到的項目
  ，以及執行 `python .github/scripts/check_azd_docs.py`，以檢查 Markdown 範例和
  GitHub Actions `run:` 會封鎖 `azd` 未列於已安裝 CLI 的指令、子指令及旗標。
  Pull request 使用固定版本的 azd 及
  擴充功能；每週排程亦會執行最新版本 (`azd ext install
  microsoft.foundry`)，因此上游變更會在影響學員前先行顯現。若要豁免刻意展示的已退役指令範例，請在程式碼區塊前一行加入
  `docs-check: skip` 。
  在本機安裝相同的擴充功能，然後從儲存庫根目錄執行指令碼。
- **模型生命週期:** 在每週排程及手動執行時執行 (不會在 pull request 中執行，因為它會讀取
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` 掃描來源中使用的所有模型名稱，並與 Learn 的退役時間表作比較。模型退役前 180 天會發出警告，並於
  退役前 60 天或模型退役後失敗。課程禁止使用的模型會忽略。
  。
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 可呼叫現有的代管服務、
  預設提示，或受管理的測試工具部署 (`workflow_dispatch` 在 `main`，並使用 OIDC).
  Pull request 檢查無需 Azure 認證或部署。AKS 代管課程
  (第 8 課) 只會以離線方式驗證：單元測試及 `azd ai agent doctor --local-only`.

CI 會自動探索 `.py` 檔案和 `azure.yaml` 定義，因此新增範例無需修改
工作流程。新增測試套件時， (需在 `tests/` 資料夾（與某個 `requirements.txt`) 相鄰）中加入一項
`python-samples` 矩陣項目；在加入前，合約測試會失敗。切勿提交未能通過
`py_compile`.

## 提交慣例

- 提交內容應集中明確，並使用清晰的祈使句式訊息。
- 使用 AI 協助的提交須附上共同作者註記：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 切勿提交產生的快取、虛擬環境或 `.env` 檔案 (（這些檔案均由 git 忽略）。).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程內容 / 課程文字 | `lesson-*/README.md` (只修改來源內容 — 切勿修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依項目 | `requirements.txt` 檔案 (保持版本固定)。Dependabot 每週會開啟分組更新；只有在課程驗證工作流程通過後才合併 |
| 環境變數文件 | `.env.example`、課程層級的 `.env.example` |
| CI / 靜態檢查 | `.github/workflows/` |
| 供 AI 助理使用的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->