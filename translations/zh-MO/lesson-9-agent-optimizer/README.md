# 課程 9：使用 Agent Optimizer 最佳化你的代理程式 (預覽版)

在 [課程 3](../lesson-3-agent-evals/README.md) 中，你已評估了一個代理程式。現在讓 Microsoft
Foundry <strong>為你改進它</strong>. 此 <strong>代理程式最佳化工具</strong> 會使用一組小型測試集執行你的代理程式，
為答案評分、建議更佳的設定、為這些設定評分，並告訴你哪個設定勝出。
你檢視勝出的設定、套用它，然後重新部署。

> **預覽版.** 代理程式最佳化工具和 `azd ai agent optimize` 命令均處於 <strong>預覽版</strong>
> (Microsoft Learn 於 2026 年 12 月 10 日查閱)。這對你而言代表：命令、旗標和輸出可能會
> 在不同版本之間變更；而
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用，而且你的訂閱可能需要獲准使用此功能 (Learn 列出 HTTP 400 錯誤，並在
> `optimize` 顯示「訂閱不在允許清單中」)。在依賴任何旗標前，請固定工具版本並重新查閱
> `azd ai agent optimize --help` 。每次執行 **都會呼叫你的模型和
> 代理程式**, ，因此會產生費用。

> **此存放庫中已驗證的內容.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 進行即時執行驗證：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 適用於兩個
> 模型、2 個候選設定), `status`, `status --candidate`, `list`, `download`, `apply`，以及
> 重新部署並呼叫勝出的設定，還有清理命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經即時驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，而且 `cancel` 在執行中的工作上
> (對已完成的工作執行 cancel 會傳回錯誤)。離線測試會檢查命令、旗標和範例檔案。

## 學習目標

完成本課程後，你將能夠：

- 解釋代理程式最佳化工具會變更甚麼 (指示、工具說明、模型) 以及它
  永遠不會變更甚麼 (你的程式碼、工具邏輯、參數類型).
- 讓託管代理程式 <strong>符合最佳化條件</strong> 並使用 `load_config()` 和 `.agent_configs/baseline/` 資料夾。
- 撰寫一個精簡的評估資料集，加入工作層級準則，並執行整個流程：基準、資料集、
  評估器、目標、候選設定、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表格，並判斷分數提升是否確實有效。
- 在以下方式之間作出選擇： <strong>最佳化</strong>, <strong>自行編輯指示</strong> 以及 **執行課程 3 的評估**.

---

## 先決條件

1. [課程 3](../lesson-3-agent-evals/README.md) (的評估) 和
   [課程 4](../lesson-4-agentdeployment/README.md) (中，你已從原始碼部署託管代理程式).
2. 一個位於
   [提供託管代理程式的區域中的 Microsoft Foundry 專案](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   凡提供託管代理程式的地區均可使用託管代理程式最佳化功能，挪威東部除外。
3. 角色： **Foundry User** 在該專案中 (用於部署、呼叫和執行最佳化)。建立
   專案或模型部署還需要更高權限 (Owner，或 Contributor 加上角色指派角色).
4. 一個 **`gpt-5.1` 部署** 位於專案中。本課程會將它用於代理程式、 <em>評估模型</em>
   (為答案評分) 和 <em>最佳化模型</em> (撰寫候選設定)。三者均使用 `gpt-5.1` 。
   在以某個模型作規劃之前，請先查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 或更新版本。
6. **費用.** 一次執行包含 8 項工作、1 個評估器和 2 個候選設定，會對代理程式進行以下評估：
   (1 個基準 + 2 個候選設定) × 8 個資料列，而評分器會為每個答案評分。Learn 的估算公式
   載於 [代理程式最佳化工具的費用和 Token 使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站顯示的金額都不是消費上限。請刪除你建立的資源 (詳見
   [清理](#clean-up)).

> **安全第一.** 執行期間，最佳化工具會 <strong>實際呼叫代理程式的工具</strong>, 並使用
> 代理程式的權限。切勿最佳化其工具會在
> 真實系統中寫入、傳送或刪除任何內容的代理程式。本課程中的工具只會讀取虛構的記憶體內資料。

---

## 1. 最佳化工具會做甚麼 (以及不會做甚麼)

你要提供給最佳化工具： <strong>基準設定</strong> (即代理程式目前載入的設定)、一個 <strong>資料集</strong>
(包含檢查項目的工作), <strong>評估器</strong> (用來評分的方式) 以及一個 <strong>目標</strong>. 接着它便會循環執行：

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 它會變更 | 它不會變更 |
| --- | --- |
| <strong>指示</strong> (`instructions.md`) | 你的 Python 程式碼、架構或託管配接器 |
| <strong>工具說明</strong> 和參數說明 (`tools.json`) | 工具邏輯、參數類型、預設值和必要欄位 |
| <strong>技能</strong> (一個 `skills/` 資料夾；僅適用於託管代理程式，本課程不會使用) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (僅限你提供其他部署供它搜尋時 `--target-model`) | 資料集和評估器 |

你的代理程式會在啟動時呼叫 `load_config()` 。沒有執行中的工作時，它會傳回基準設定；在
執行期間，服務會將 <em>相同的程式碼</em> 指向候選設定，因此你毋須編輯程式碼來試用候選設定。

### 要使用哪種代理程式類型？

Learn 概覽指出， <strong>提示代理程式</strong> 是在 Foundry 入口網站中進行最佳化 (使用 **Optimize**
索引標籤) ；而 <strong>託管代理程式</strong> 則透過 Azure Developer CLI 進行最佳化。本課程使用 CLI，因此目標是
一個小型 <strong>託管代理程式</strong>. 提示代理程式毋須變更程式碼，而且入口網站會在你提交前顯示費用估算
，因此日後可以嘗試在入口網站中最佳化提示代理程式
([快速入門：最佳化提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最佳化、手動編輯，還是評估？

| 情況 | 使用方式 |
| --- | --- |
| 你尚未確定代理程式是否表現良好 | 先進行 [課程 3](../lesson-3-agent-evals/README.md) 的評估。若沒有可信的基準便進行最佳化，只會浪費金錢。 |
| 一個明確的錯誤 (語氣不當、缺少規則) | 自行編輯指示。這樣更快，而且免費。 |
| 多項工作中存在許多小問題，或你想公平地測試多種改寫版本和模型 | 使用最佳化工具：它會在相同資料集上測試每個候選設定。 |
| 問題出在工具程式碼、資料或擷取功能 | 修正程式碼或資料。最佳化工具只會變更模型讀取的內容。 |
| 代理程式的分數已接近最高水平 | 沒有可提升的空間：Learn 將低於 0.03 的提升視為「雜訊」。 |

---

## 2. 範例：刻意設計得較弱的新員工入職代理程式

`onboarding-agent/` 是一個小型託管代理程式，服務對象為一家虛構公司 (Contoso)。它有三個
唯讀工具 (搜尋同事、搜尋學習路徑、取得檢查清單)。它的基準設定在以下方面表現不佳
，因此最佳化工具有改進的空間：

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` 是完整的整合內容：

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

由於基準指示寫着「十個字或更少」，代理程式無法列出檢查清單或
傳回可執行的程式碼，因此它對每項工作的 `ground_truth` 完整性都偏低。這正是最佳化工具要彌補的不足。

### 資料集

資料集是 **JSONL**: 每行一項工作，並包含唯一的 `name`、一個 `query`，以及可選的工作層級
`criteria` (，每項均為一個 `name` 加上具體、可測試的 `instruction`)。你選擇的評估器會在每項
工作上執行；準則則會新增每項工作的檢查項目。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習期間請將資料集限制在 3 至 10 項工作。加入邊界案例 (例如未知主題、不在範圍內的
要求)，因為弱指示往往會在這些情況下失效。

---

## 3. 實作練習

所有操作均從 `lesson-9-agent-optimizer`執行。使用一個 <strong>全新且唯一的代理程式名稱</strong>. Foundry 代理程式
在專案內以名稱區分，因此重用名稱會建立該代理程式的新版本。

### 步驟 1：建立 azd 專案並部署基準設定

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*實際觀察結果：基準設定的答案簡短，每個答案不超過十個字.*

> 如果 `init` 顯示你尚未登入，或嘗試從 GitHub 複製範本，請在
> Git 存放庫 (（即本課程的複本）) 中執行它，然後重試；使用 `--debug` 時，我們成功執行了命令，
> 而直接執行時則未能成功。這是我們環境中的登入不穩定情況，並非有文件記載的行為。

### 步驟 2：執行最佳化工具

最簡單的做法是直接傳入資料集和評估器。 `builtin.task_adherence` 會評判
代理程式是否完成要求； `builtin.response_completeness` 會將每個答案與
資料列的 `ground_truth`進行比較，以此揭示基準設定過於簡短的問題。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 旗標 | 含義 |
| --- | --- |
| `--dataset` | 本機 JSONL 檔案，或已註冊的資料集，例如 `name:version`. |
| `--evaluator` | 內建或自訂評估器。重複使用此旗標即可新增更多評估器。 |
| `--eval-model` | 用來 <strong>評分</strong> 答案的模型。 |
| `--optimize-model` | 用來 <strong>撰寫</strong> 候選設定的模型 (`gpt-5.1` （在本課程中）)。必要。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選設定數量。Learn：2 個候選設定約需 5 至 10 分鐘；預設值為 5。 |
| `--target-model` | 其他可用作服務模型的部署。與 `--goal reduce_cost`搭配使用。若模型與代理程式目前使用的模型相同，便會予以略過。 |
| `--no-wait` | 提交後傳回操作 ID，而不會等待操作完成。 |

> `azd` 1.40.2 搭配 `azure.ai.agents` 1.3.1 **會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到它，請使用以下項目建立評估： `azd ai eval init` (詳見
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ，並傳入 `--eval <name>`；或者使用 `--config` 搭配最佳化要求檔案。

### 步驟 3：監察執行狀態

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

在 8 項工作上執行 2 個候選設定，約需 8 至 16 分鐘。候選設定可能會顯示 `-`
，表示搜尋在完成驗證前停滯；但執行仍會成功。

### 步驟 4：檢視候選設定

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5：套用勝出設定、檢視差異，然後重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選設定寫入 `.agent_configs/<candidate-id>/` ，並透過 `azd deploy` 將其部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會直接透過
API 建立版本，不會觸及你的檔案。Learn 建議先使用 `apply` ，然後再 `deploy` 用於任何並非快速
測試的情況，因為如此一來便能檢視變更並將其納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6：比較基準和最佳化後的版本

再次呼叫相同問題，並與步驟 1 的結果比較。

### 步驟 7：管理執行

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 僅在工作排入佇列或正在執行時才有效。 `download` 會擷取候選設定宣告的檔案
例如 (追蹤分析報告)；請從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

驗證期間的實際執行結果 (8 項工作、2 個評估器、 `--max-candidates 2`，約需 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

閱讀方式：

- 分數是 0.0 至 1.0 的綜合分數。Learn 將低於 0.03 的增益視為雜訊。這項增益
  (+0.28) 幅度很大，但只涉及 **8 項任務**, 因此應視之為訊號，而非證明。
- <strong>每項任務的成本</strong> 也很重要。勝出者每項任務的成本約為基準的 2.7 倍。
- **部署前先檢查差異.** 勝出指示從一行增長至約 66 行
  並引用了取自資料集的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  請在最佳化工具從未見過的任務上，重新測試已套用的代理 (例如保留檔案，或 Lesson 3 的
  評估) 再將其發佈。
- 如果所有候選項的分數都低於基準，請勿部署。這是有效的結果。
- 當基準已取得 1.0 分時，工作會提早停止 (「所有候選項都已取得
  滿分」)。兩次驗證都證明了這一點：基準已符合評判標準
  時，最佳化工具便無從改進，因此應提高資料集的難度，或略過最佳化。

驗證中的實用發現：

- `builtin.task_adherence` 單獨使用時，為簡短的基準取得了 1.0 分，因為代理確實遵循了自己的
  指示。加入 `builtin.response_completeness` 以及每列一個 `ground_truth` 之後，才
  暴露出弱點。請選擇能衡量你想改進事項的評估器。
- 在下載的逐項任務結果中，評判理由並未引用任務層級的
  `criteria`，因此不要只依賴它們；請使用 `ground_truth` 和評估器。
- 有一次執行中，僅使用工具的候選項分數低於基準。候選項可能表現更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、一個 `baseline_opt_<job>` 備份資料夾，並將
  `OPTIMIZATION_CANDIDATE_ID` 設定在服務下的 `env` 中 `azure.yaml`，這正是
  `load_config()` 在之後選擇候選項的方式。 `azd deploy <service-name>`.
- CLI 會以 `metadata.yaml` 使用該鍵 `tool_file` (的單數形式).
- `azd ai agent init` 將專案端點寫入了 `azure.yaml`；請勿將該檔案納入原始碼版本控制。

---

## 清理

最佳化工具執行會在你的專案中留下資源。完成後請將其刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是位於 `services:` 之下的鍵 `azure.yaml`,
它可能與已部署代理的 `name:`不同。azd 會拒絕並非同時也是
的服務名稱的代理名稱。請在代理已被呼叫後保留 `--force` ：若沒有它，服務會回覆
HTTP 409，因為工作階段會阻止刪除。

建立的不止代理。每項工作還會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, 以及一個 `eval-data-<timestamp>`
資料集。在本課的驗證中，三項工作留下了 3 個評估和
43 個資料集 (40 次評估執行)。評估指令來自 `azure.ai.evaluations`
擴充功能，而資料集指令則來自另一個 `azure.ai.dataset` 擴充功能。兩者均為
**Beta 版**, ，而 `microsoft.foundry` 套件兩者都不包含。請先安裝，再從 azd 專案資料夾中刪除
剩餘項目：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行項目，但不會移除其資料集，因此兩者都要刪除。 `eval-data-`
前綴也會用於其他 `azd ai eval` 工作流程留下的資料集，例如在
[Lesson 13](../lesson-13-agent-cicd/README.md)中；因此請先開啟資料集，檢查其資料列和建立
時間，再按前綴刪除。目前 1.3.1 沒有 `optimize delete` 指令，因此工作會保留在
`optimize list` 記錄中。

---

## 疑難排解

| 症狀 | 可能原因 | 解決方法 |
| --- | --- | --- |
| `optimize` 傳回 HTTP 400 | 訂用帳戶未獲准使用預覽版 | 向你的 Microsoft 聯絡人申請存取權 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理 `eval.yaml` 或含有頂層 `--config` 鍵的 `agent` 檔案 | 使用旗標、 `--eval`或現行的最佳化要求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 請同時傳入兩者。 |
| `optimization_model ... required` | 沒有 `--optimize-model` | 傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，並且不要放進 `.agentignore`. |
| 工作卡住 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 然後重試。 |
| HTTP 429 | 共用模型配額 | 請稍候再重試；減少資料列和候選項的數量。 |

---

## 來源

- [甚麼是代理最佳化工具？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [讓你的代理做好最佳化準備](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [最佳化代理指示、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理最佳化工具的成本和權杖用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：最佳化託管代理](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 後續步驟

- 返回 [Lesson 3：代理評估](../lesson-3-agent-evals/README.md) 以建立更強大的評估器。
- 接着前往 [Lesson 12：正式環境監控](../lesson-12-production-monitoring/README.md) 以監察正式環境中的最佳化代理。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->