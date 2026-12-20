# 第 9 課：使用 Agent Optimizer 最佳化代理程式 (預覽版)

在 [第 3 課](../lesson-3-agent-evals/README.md) 中，你已評估代理程式。現在讓 Microsoft
Foundry <strong>替你進行改進</strong>. 這個 <strong>代理程式最佳化工具</strong> 會使用一小組測試集執行代理程式，
為答案評分、提出更好的設定、為這些設定評分，並告訴你哪個設定勝出。
你可以檢視勝出的設定、套用並重新部署。

> **預覽版.** 代理程式最佳化工具和 `azd ai agent optimize` 命令都處於 <strong>預覽版</strong>
> (Microsoft Learn 於 2026 年 12 月 10 日查閱)。這表示命令、旗標和輸出可能會
> 隨版本變更，且
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用，你的訂用帳戶也可能需要加入允許清單 (Learn 列出 HTTP 400 錯誤，並指出
> `optimize` 「訂用帳戶不在允許清單中」)。在依賴任何旗標之前，請固定工具版本並重新閱讀
> `azd ai agent optimize --help` 。每次執行都會 **呼叫你的模型和
> 代理程式，**, 因此會產生費用。

> **此存放庫中已驗證的項目.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 實際執行：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 兩個模型都
> 使用 2 個候選項目), `status`, `status --candidate`, `list`, `download`, `apply`，以及
> 重新部署並叫用勝出項目，還有清除命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經實際執行驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，而且 `cancel` 針對執行中的作業
> (對已完成作業執行 cancel 會傳回錯誤)。離線測試會檢查命令、旗標和範例檔案。

## 學習目標

完成本課後，你將能夠：

- 說明代理程式最佳化工具會變更哪些內容 (指示、工具描述、模型) 以及哪些內容
  絕不會變更 (你的程式碼、工具邏輯、參數型別).
- 讓代管代理程式 <strong>符合最佳化條件</strong> 方法是加入 `load_config()` 以及 `.agent_configs/baseline/` 資料夾。
- 撰寫包含工作層級準則的小型評估資料集，並執行完整流程：基準、資料集、
  評估器、目標、候選項目、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表格，並判斷分數提升是否真實。
- 在下列選項中做出選擇： **最佳化、**, <strong>自行編輯指示</strong> 或 **執行第 3 課的評估**.

---

## 必要條件

1. [第 3 課](../lesson-3-agent-evals/README.md) (中的評估) 以及
   [第 4 課](../lesson-4-agentdeployment/README.md) (中，你已從原始碼部署代管代理程式).
2. 位於支援
   [代管代理程式的區域中的 Microsoft Foundry 專案](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   凡是支援代管代理程式的區域皆提供代管代理程式最佳化功能，挪威東部除外。
3. 角色： **Foundry 使用者** 專案中的 (角色，用於部署、叫用及執行最佳化)。建立
   專案或模型部署則需要更多權限： (擁有者，或參與者加上角色指派角色).
4. 專案中的 **`gpt-5.1` 部署。** 本課會使用它作為代理程式的部署， <em>評估模型會</em>
   (為答案評分，) 而 <em>最佳化模型會</em> (撰寫候選項目。)三者都使用 `gpt-5.1` 。
   在規劃使用某個模型之前，請先查看 [模型退役時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 以上版本。
6. **費用.** 使用 8 個工作、1 個評估器和 2 個候選項目執行一次，會對代理程式進行以下評估：
   (1 個基準項目 + 2 個候選項目) 乘以 8 個資料列，且評審會為每個答案評分。Learn 的估算公式
   位於 [代理程式最佳化工具費用和 Token 使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站上的數字都不是支出上限。刪除你建立的資源 (請參閱
   [清除](#clean-up)).

> **安全第一.** 執行期間，最佳化工具會 **實際呼叫代理程式的工具，**, 並使用
> 代理程式的權限。絕不要最佳化其工具會在
> 實際系統中寫入、傳送或刪除任何內容的代理程式。本課中的工具只會讀取虛構的記憶體內資料。

---

## 1. 最佳化工具的功能 (與不會執行的操作)

你需要提供給最佳化工具 <strong>基準</strong> (也就是代理程式目前載入的設定)、一個 <strong>資料集</strong>
(（包含檢查條件的工作）、), <strong>評估器</strong> (（如何評分）) 以及一個 <strong>目標</strong>. 接著，它會進行循環：

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 會變更 | 不會變更 |
| --- | --- |
| <strong>指示</strong> (`instructions.md`) | 你的 Python 程式碼、架構或代管配接器 |
| <strong>工具描述</strong> 和參數描述 (`tools.json`) | 工具邏輯、參數型別、預設值和必要欄位 |
| <strong>技能</strong> (（僅代管代理程式使用的） `skills/` 資料夾；本課不會使用) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (只有在你提供其他可供搜尋的部署時才會變更 `--target-model`) | 資料集和評估器 |

你的代理程式會在啟動時 `load_config()` 呼叫。沒有執行中的工作時，它會傳回基準；在
執行期間，服務會將 <em>相同的程式碼</em> 指向候選設定，因此你不必編輯程式碼來嘗試候選設定。

### 要使用哪種代理程式類型？

Learn 概覽指出， <strong>提示代理程式</strong> 是在 Foundry 入口網站中進行最佳化， (而 <strong>最佳化</strong>
索引標籤) 則是用來處理 <strong>代管代理程式</strong> ，方法是使用 Azure Developer CLI。本課使用 CLI，因此目標是
一個小型的 <strong>代管代理程式</strong>. 提示代理程式不需要變更程式碼，而且入口網站會在你提交前顯示費用估算
稍後若要嘗試最佳化提示代理程式，這是個很好的理由
([快速入門：最佳化提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最佳化、手動編輯，還是評估？

| 情況 | 使用 |
| --- | --- |
| 你還不確定代理程式的表現如何 | 先進行 [第 3 課](../lesson-3-agent-evals/README.md) 的評估。沒有可信的基準就進行最佳化，只會浪費金錢。 |
| 一個明確的錯誤 (語氣不對、缺少規則) | 自行編輯指示。速度較快，而且免費。 |
| 多個工作都存在一些小缺點，或你想公平地嘗試多種改寫方式和模型 | 使用最佳化工具：它會在相同資料集上測試每個候選項目。 |
| 缺點出在工具程式碼、資料或擷取功能 | 修正程式碼或資料。最佳化工具只會變更模型讀取的內容。 |
| 代理程式的分數已接近最高 | 沒有可提升的空間：Learn 將低於 0.03 的提升視為「雜訊」。 |

---

## 2. 範例：刻意設計得較弱的入職引導代理程式

`onboarding-agent/` 是一個小型代管代理程式，服務對象是虛構公司 (Contoso)。它有三個
唯讀工具 (：尋找同事、尋找學習路徑、取得檢查清單)。它的基準在以下方面表現不佳，
因此最佳化工具有改進的空間：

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

由於基準指示要求「十個字以內」，代理程式無法列出檢查清單或
傳回可執行的程式碼，因此在各項工作的 `ground_truth` 完整性分數偏低。這就是最佳化工具要彌補的落差。

### 資料集

資料集是 **JSONL**: 檔案，每行一個工作，包含唯一的 `name`、一個 `query`以及可選的工作層級
`criteria` (（每項都是一個 `name` 加上明確且可測試的 `instruction`)）。你選擇的評估器會在每個
工作上執行；準則則會新增每項工作的檢查條件。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習時，請將資料集限制在 3 到 10 個工作。加入邊緣案例 (例如未知主題或超出範圍的
要求)，因為指示薄弱時，這類情況最容易出錯。

---

## 3. 動手操作

請從 `lesson-9-agent-optimizer`執行所有操作。使用 <strong>全新且唯一的代理程式名稱</strong>. 。Foundry 代理程式
在專案內以名稱識別，因此重複使用名稱會建立該代理程式的新版本。

### 步驟 1：建立 azd 專案並部署基準版本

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

*觀察結果：基準版本的回答簡短，不超過十個字.*

> 如果 `init` 指出你尚未登入，或嘗試從 GitHub 複製範本，請在
> Git 存放庫 (（也就是你複製的本課程存放庫）中執行，) 然後重試；使用 `--debug` 時，我們成功執行，
> 但直接呼叫時則沒有成功。這是我們環境中不穩定的登入問題，不是文件記載的行為。

### 步驟 2：執行最佳化工具

最簡單的形式是直接傳入資料集和評估器。 `builtin.task_adherence` 會評估
代理程式是否完成要求； `builtin.response_completeness` 則會將每個答案與
資料列中的 `ground_truth`內容進行比較，這就是如何找出基準版本回答過於簡短的問題。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 旗標 | 說明 |
| --- | --- |
| `--dataset` | 本機 JSONL 檔案，或已註冊的資料集，例如 `name:version`. |
| `--evaluator` | 內建或自訂評估器。重複使用此旗標即可新增更多評估器。 |
| `--eval-model` | 用來 <strong>評分</strong> 答案的模型。 |
| `--optimize-model` | 用來 <strong>撰寫</strong> 候選項目的模型 (`gpt-5.1` 。在本課程中)為必要項目。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選項目數量。Learn 指出：2 個候選項目約需 5 到 10 分鐘；預設值為 5。 |
| `--target-model` | 要搜尋的其他服務模型部署。搭配 `--goal reduce_cost`使用。若模型與代理程式目前使用的模型相同，便會捨棄該模型。 |
| `--no-wait` | 提交作業並傳回作業 ID，而不是等待作業完成。 |

> `azd` 在 1.40.2 中， `azure.ai.agents` 1.3.1 **會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到此項，請建立評估並使用 `azd ai eval init` (請參閱
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ，然後傳入 `--eval <name>`，或搭配最佳化要求檔案使用 `--config` 。

### 步驟 3：監看執行狀態

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

在 8 個工作上執行 2 個候選項目，大約需要 8 到 16 分鐘。如果搜尋在完成驗證前停滯，候選項目可能會顯示 `-`
；即使如此，執行仍會成功。

### 步驟 4：檢閱候選項目

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5：套用勝出項目、檢閱差異並重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選項目寫入 `.agent_configs/<candidate-id>/` ，並 `azd deploy` 部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會透過
API 直接建立版本，不會動到你的檔案。Learn 建議使用 `apply` ，接著再使用 `deploy` 進行任何超出快速
測試範圍的操作，因為如此一來就能檢閱變更，並將其納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6：比較基準版本和最佳化版本

再次叫用相同問題，並與步驟 1 的結果比較。

### 步驟 7：管理執行作業

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 只有在作業排入佇列或正在執行時才有效。 `download` 會擷取候選項目宣告的檔案，
例如 (追蹤分析報告)；請從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

來自驗證的實際執行結果 (8 個工作、2 個評估器、 `--max-candidates 2`約 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

解讀方式：

- 分數是 0.0 到 1.0 的綜合分數。Learn 將低於 0.03 的增益視為雜訊。這次增益
  (+0.28) 幅度很大，但僅來自 **8 項任務**, 因此應視為訊號，而非證明。
- <strong>每項任務的成本</strong> 也很重要。得勝者每項任務的成本約為基準的 2.7 倍。
- **部署前請檢閱差異.** 得勝指令從一行增加到約 66 行
  ，並引用了資料集中的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  請在最佳化工具未見過的任務上，重新測試套用後的代理程式 (例如保留檔案，或 Lesson 3 的
  評估) 再部署。
- 如果所有候選項目的分數都低於基準，請勿部署。這是合理的結果。
- 如果基準分數已是 1.0，工作就會提早停止 (「所有候選項目都已達到
  滿分」)。兩次驗證都顯示了這一點：基準已符合評審標準時
  ，最佳化工具便無從改進，因此請提高資料集難度，或略過最佳化。

驗證中的實務發現：

- `builtin.task_adherence` 單獨使用時，簡潔的基準就得了 1.0 分，因為代理程式確實遵循了自己的
  指示。加入 `builtin.response_completeness` 以及每列一個 `ground_truth` 後才
  顯露出弱點。請選擇能衡量你想改進之項目的評估器。
- 下載的逐項任務結果中，評審理由並未引用任務層級的
  `criteria`，因此不要只依賴這些理由；請使用 `ground_truth` 和評估器。
- 有一次執行中，僅使用工具的候選項目分數低於基準。候選項目可能更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、建立一個 `baseline_opt_<job>` 備份資料夾，並將
  `OPTIMIZATION_CANDIDATE_ID` 放在服務的 `env` 之下 `azure.yaml`，這正是
  `load_config()` 在候選項目中選取結果的方式。 `azd deploy <service-name>`.
- CLI 會以 `metadata.yaml` 重新撰寫 `tool_file` (（單數形式）).
- `azd ai agent init` 將專案端點寫入了 `azure.yaml`；請勿將該檔案納入原始碼控管。

---

## 清理

最佳化工具的執行會在專案中留下資源。完成後請將其刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是位於 `services:` 之下、在 `azure.yaml`,
中的索引鍵，可能與已部署代理程式的 `name:`不同。azd 不接受代理程式名稱不是同時也是
服務名稱的名稱。代理程式呼叫後請保留 `--force` ：若沒有它，服務可能會回覆
HTTP 409，因為工作階段會阻止刪除。

建立的項目不只有代理程式。每個作業也會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, 以及一個 `eval-data-<timestamp>`
每次評估執行各自的資料集。在本課程的驗證中，三個作業留下了 3 個評估和
43 個資料集 (（40 次評估執行）)。評估命令來自 `azure.ai.evaluations`
擴充功能，而資料集命令則來自另一個 `azure.ai.dataset` 擴充功能。兩者皆為
**Beta 版**, ，而且 `microsoft.foundry` 套件兩者皆未包含。請安裝這些擴充功能，然後從 azd 專案資料夾刪除
留下的項目：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行項目，但不會刪除資料集，因此請一併刪除兩者。 `eval-data-`
前綴也會用於其他 `azd ai eval` 工作流程留下的資料集，例如
[Lesson 13](../lesson-13-agent-cicd/README.md)，因此請先開啟資料集，檢查其中的資料列和建立
時間，再依前綴刪除。1.3.1 中沒有 `optimize delete` 命令，因此作業會留在
`optimize list` 歷程記錄中。

---

## 疑難排解

| 徵狀 | 可能原因 | 修正方式 |
| --- | --- | --- |
| `optimize` 傳回 HTTP 400 | 訂用帳戶未獲准使用預覽版 | 請向您的 Microsoft 聯絡人申請存取權 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理程式 `eval.yaml` 或具有頂層 `--config` 索引鍵的 `agent` 檔案 | 請使用旗標、 `--eval`或目前的最佳化要求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 請同時傳入兩者。 |
| `optimization_model ... required` | 沒有 `--optimize-model` | 請傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，並避免放入 `.agentignore`. |
| 作業卡住 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 然後重試。 |
| HTTP 429 | 共用模型配額 | 請稍後重試；減少資料列和候選項目的數量。 |

---

## 來源

- [什麼是代理程式最佳化工具？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [讓代理程式做好最佳化準備](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [最佳化代理程式指令、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理程式最佳化工具的成本和 Token 用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：最佳化託管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 後續步驟

- 返回 [Lesson 3：代理程式評估](../lesson-3-agent-evals/README.md) 以建立更強大的評估器。
- 接著前往 [Lesson 12：正式環境監控](../lesson-12-production-monitoring/README.md) 以監控正式環境中的最佳化代理程式。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->