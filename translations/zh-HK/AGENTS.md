# AGENTS.md

供 AI 程式碼代理使用的指引 (以及人類貢獻者) 在此程式碼庫中工作。如果你是
在此作出變更的自動化代理，請先閱讀此檔案並遵循指示。

## 此程式碼庫的內容

**從零開始建構 AI 代理，直至正式投入生產** 是 Microsoft 的學習課程，教導開發人員
如何設計、建構、評估、部署及操作 AI 代理，並以 **Microsoft Foundry** 作為平台，使用
**Microsoft Agent Framework (MAF)**. 內容以一系列課程編排，每課均附有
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

根目錄文件： `README.md` (由此開始), `MIGRATION-GUIDE.md` (SDK 遷移詳情), `CHANGELOG.md`.

## 基本原則

1. **切勿提交秘密資料.** 只有 `*.env.example` 檔案會納入版本控制；實際的 `.env` 檔案會
   加入 git 忽略清單。請勿在範例或文件中硬編碼端點、金鑰、權杖或連線字串。
2. **請勿修改 `translations/` 或 `translated_images/`.** 這些內容會由
   翻譯 GitHub Action 自動產生。切勿手動編輯；只可修改最上層課程中的
   檔案。
3. **不可使用已棄用的模型.** 使用 **`gpt-5.1`** 作聊天用途/作評估用途，而 **`gpt-5-codex`** 作編碼用途。
   請 <strong>勿</strong> 引入 `gpt-4o`, `gpt-4.1`、或任何已退役的模型，亦請勿使用 *GitHub Models*
   (於 2026 年 7 月 30 日退役) — 所有模型均透過 Microsoft Foundry 提供。模型會按照
   [Learn 公布的時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 將於 2027 年 3 月 17 日退役，而 `gpt-5.1` 則於 2027 年 7 月 13 日退役。每週的
   `check_model_lifecycle.py` 執行會提前 180 日發出警告，並於提前 60 日時失敗。出現此情況時，請部署
   替代模型，並一併更新預設值、 `.env.example` 檔案 `azure.yaml` 及文件，然後在合併前重新執行
   各課程的即時檢查。
4. **使用目前的 SDK 介面.** 範例以釘選在 `requirements.txt`
   中的 Agent Framework 元件套件為目標，並使用 `FoundryChatClient` 及 **Responses API**. 請勿重新引入較舊的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新的術語</strong>: *Microsoft Foundry* (而非「Azure AI Foundry」), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *在自己的 AKS 叢集上託管的代理 (BYO AKS，預覽版)*.

## 設定

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

所需項目： **Python 3.12+**, 、 **Azure CLI**, 以及存取 **Microsoft Foundry** 專案
並已部署 GPT-5 系列模型。每課的 README 都會列出該課的先決條件及所需的環境變數
。 (請參閱課程層級的 `.env.example` （如有）。).

## 執行範例

大部分 lesson-2 範例會在專用連接埠上啟動本機 **DevUI** ，使用專用連接埠 (例如 8090–8096)；A2A
伺服器會在 lesson 7 使用連接埠 9000。請查看每個範例的 docstring/及 README，了解確切的指令
及連接埠。由於範例會呼叫即時 Foundry 端點，因此需要有效的 `.env` 及 `az login`.

## 驗證變更

請使用 [README 中的驗證指令](./README.md#validate-the-samples).
在各自的環境中執行每個 Python 合約測試套件。 `requirements.txt`.

- **靜態檢查關卡 (必須在提交前通過):** 對每個範例進行位元組碼編譯。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 連結:** CI 會使用 lychee 檢查所有來源 Markdown。請離線檢查本機錨點
  ，並使用 `.github/lychee.toml`.
- **離線合約測試:** `tests/test_repository_contracts.py` 若 azd
  `azure.yaml` 指向不存在的專案、進入點或 Dockerfile，讀取 README 或
  `.env.example` 未記錄的變數，或測試套件未列入 CI 矩陣，就會令建置失敗。它亦會掃描來源，檢查是否包含
  已退役模型、舊版用戶端、GitHub Models 端點，以及即時識別碼或秘密資料。測試的
  訊息只會指出檔案及規則，不會顯示比對到的值。
- **azd 定義及已記錄的指令:** 此 `manifests` CI 工作會安裝 azd 擴充功能清單中的項目
  ， `.github/azd-extensions.txt`並在每個 `azd ai agent doctor --local-only` 找到的項目上執行 `azure.yaml` ；亦會執行
  ，用以檢查 Markdown 範例及 `python .github/scripts/check_azd_docs.py`。
  GitHub Actions `run:` 會阻止使用 `azd` 已安裝 CLI 中不存在的指令、子指令及旗標。提取要求會使用已釘選的 azd 及
  擴充功能版本；每週排程亦會使用最新版本
  ，因此上游變更會在影響學員前先行顯現。請在程式碼區塊前一行加入 (`azd ext install
  microsoft.foundry`)，以豁免刻意展示已退役指令的範例。
  `docs-check: skip` 在本機安裝相同的擴充功能，然後從程式碼庫根目錄執行指令碼。
  。
- **模型生命週期:** 在每週排程及手動執行時 (不會在提取要求中執行，因為它會讀取
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ，找出來源中使用的每個模型名稱，並與 Learn 的退役時間表比對。它會在退役前 180 日發出警告，並在
  退役前 60 日或模型退役後令檢查失敗。課程禁止使用的模型會略過。
  。
- **冒煙測試:** `.github/workflows/smoke-test-hosted-agent.yml` 可呼叫現有的託管式、
  預設提示或受管理的測試框架部署 (`workflow_dispatch` 於 `main`，並使用 OIDC).
  。提取要求檢查不需要 Azure 認證或部署。AKS 託管課程
  (第 8 課) 只會以離線方式涵蓋：單元測試及 `azd ai agent doctor --local-only`.

CI 會自動探索 `.py` 檔案及 `azure.yaml` 定義，因此新增範例亦會自動涵蓋，無須修改
工作流程。新增測試套件時 (， `tests/` 資料夾旁邊的 `requirements.txt`) 需要在
`python-samples` 矩陣中加入一項；在加入前，合約測試會失敗。請勿提交會令
`py_compile`.

## 提交慣例

- 提交內容精簡、重點明確，並使用清晰的祈使句式訊息。
- 使用代理協助的提交，請加入共同作者尾註：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 請勿提交產生的快取、虛擬環境或 `.env` 檔案 (（這些均已加入 git 忽略清單）。).

## 特定變更的修改位置

| 變更項目 | 位置 |
|--------|----------|
| 課程敘述內容 / 課程文字 | `lesson-*/README.md` (只修改來源檔案，切勿修改 `translations/`) |
| 可執行程式碼 | `lesson-*/**.py`, `setup_vector_store.py` |
| 相依項目 | `requirements.txt` 檔案 (請將版本釘選)。Dependabot 每週會開啟分組更新；只有在課程驗證工作流程通過後才可合併 |
| 環境變數文件 | `.env.example`、課程層級的 `.env.example` |
| CI / 靜態檢查關卡 | `.github/workflows/` |
| AI 助理的課程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->