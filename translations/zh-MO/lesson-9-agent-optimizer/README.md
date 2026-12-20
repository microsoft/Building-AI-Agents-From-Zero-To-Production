# 課程 9：使用 Agent Optimizer 優化代理程式 (預覽版)

在 [課程 3](../lesson-3-agent-evals/README.md) 中，你評估了代理程式。現在，讓 Microsoft
Foundry <strong>替你改進它</strong>. 「 <strong>代理程式最佳化工具</strong> 會使用一小組測試資料執行你的代理程式，
為答案評分、建議更佳的設定、為這些設定評分，並告訴你哪個設定勝出。
你檢視勝出的設定、套用它，然後重新部署。

> **預覽版.** 代理程式最佳化工具和 `azd ai agent optimize` 命令均處於 <strong>預覽版</strong>
> (Microsoft Learn 資料經核實於 2026 年 12 月 10 日)。對你而言，這代表命令、旗標和輸出可能會
> 隨版本更新而變更；
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用，而且你的訂用帳戶可能需要獲准使用此功能 (Learn 列出 HTTP 400 錯誤，並顯示
> `optimize` 為「訂用帳戶不在允許清單中」)。在依賴任何旗標前，請固定工具版本並重新閱讀
> `azd ai agent optimize --help` 。每次執行 **都會呼叫你的模型和
> 代理程式**, ，因此會產生費用。

> **此儲存庫中已驗證的內容.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 實際執行驗證：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 兩個
> 模型、2 個候選項目), `status`, `status --candidate`, `list`, `download`, `apply`、
> 重新部署並呼叫勝出的候選項目，以及清理命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經實際執行驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，以及 `cancel` 在執行中的作業上
> (對已完成的作業執行 cancel 會傳回錯誤)。離線測試會檢查命令、旗標和範例檔案。

## 學習目標

完成本課程後，你將能夠：

- 說明代理程式最佳化工具會變更哪些內容 (指示、工具描述、模型) 以及哪些內容
  永遠不會變更 (你的程式碼、工具邏輯、參數類型).
- 讓託管代理程式 <strong>準備好供最佳化工具使用</strong> 並使用 `load_config()` 和 `.agent_configs/baseline/` 資料夾。
- 撰寫包含工作層級準則的小型評估資料集，並執行整個流程：基準、資料集、
  評估器、目標、候選項目、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表格，並判斷分數提升是否屬實。
- 選擇 <strong>最佳化</strong>, <strong>自行編輯指示</strong> 還是 **執行課程 3 評估**.

---

## 必要條件

1. [課程 3](../lesson-3-agent-evals/README.md) (評估) 以及
   [課程 4](../lesson-4-agentdeployment/README.md) (中，你已從原始碼部署託管代理程式).
2. 位於可使用
   [託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   的區域中的 Microsoft Foundry 專案。除了 Norway East 以外，所有提供託管代理程式的區域均可使用託管代理程式最佳化功能。
3. 角色： **Foundry User** 專案上的 (角色，用於部署、呼叫和執行最佳化)。建立
   專案或模型部署需要更高權限 (Owner，或 Contributor 加上角色指派角色).
4. 專案中的一個 **`gpt-5.1` 部署** 。本課程會將它用於代理程式、 <em>評估模型</em>
   (為答案評分) 以及 <em>最佳化模型</em> (撰寫候選項目)。三者均使用 `gpt-5.1` 。
   在根據模型安排計劃前，請查看 [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 以上版本。
6. **費用.** 使用 8 項工作、1 個評估器和 2 個候選項目執行一次，會對代理程式進行以下評估：
   (1 個基準 + 2 個候選項目) × 8 列，而且評判模型會為每個答案評分。Learn 的估算公式
   載於 [代理程式最佳化工具費用和 Token 使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站顯示的數字都不是支出上限。請刪除你建立的資源 (請參閱
   [清理](#clean-up)).

> **安全第一.** 執行期間，最佳化工具會 <strong>實際呼叫代理程式的工具</strong>, 並使用
> 代理程式的權限。切勿最佳化其工具會在
> 真實系統中寫入、傳送或刪除內容的代理程式。本課程中的工具只會讀取虛構的記憶體內資料。

---

## 1. 最佳化工具的功能 (以及不會執行的操作)

你需要提供最佳化工具 <strong>基準</strong> (即代理程式目前載入的設定)、 <strong>資料集</strong>
(（包含檢查項目的工作）), <strong>評估器</strong> (（如何評分）) 以及 <strong>目標</strong>. 然後它會反覆執行以下流程：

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
| <strong>工具描述</strong> 和參數描述 (`tools.json`) | 工具邏輯、參數類型、預設值和必要欄位 |
| <strong>技能</strong> (（僅限託管代理程式的） `skills/` 資料夾；本課程不會使用) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (只有在你提供其他部署供它搜尋時才會變更 `--target-model`) | 資料集和評估器 |

你的代理程式會在啟動時 `load_config()` 呼叫。沒有執行中的作業時，它會傳回基準；執行
期間，服務會將 <em>相同的程式碼</em> 指向某個候選項目，因此你不必編輯程式碼來測試候選項目。

### 使用哪種類型的代理程式？

Learn 概覽指出， <strong>提示代理程式</strong> 是在 Foundry 入口網站中進行最佳化， (使用 **Optimize**
索引標籤；而) 則是 <strong>託管代理程式</strong> 透過 Azure Developer CLI 進行最佳化。本課程使用 CLI，因此目標是
一個小型 <strong>託管代理程式</strong>. 提示代理程式不需變更程式碼，而且入口網站會在提交前顯示費用估算
因此，日後嘗試透過入口網站最佳化提示代理程式是個不錯的選擇
([快速入門：最佳化提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最佳化、手動編輯，還是評估？

| 情況 | 採用方式 |
| --- | --- |
| 你尚未確定代理程式的表現是否良好 | 先進行 [課程 3](../lesson-3-agent-evals/README.md) 評估。沒有可信的基準就進行最佳化，只會浪費金錢。 |
| 只有一個明確的錯誤 (語氣不當、缺少規則) | 自行編輯指示。速度更快，而且免費。 |
| 多項工作上都有不少小問題，或你想公平地嘗試多種改寫和模型 | 使用最佳化工具：它會在相同資料集上測試每個候選項目。 |
| 問題出在工具程式碼、資料或擷取 | 修正程式碼或資料。最佳化工具只會變更模型讀取的內容。 |
| 代理程式的分數已接近最高 | 沒有可提升的空間：Learn 將低於 0.03 的提升稱為「雜訊」。 |

---

## 2. 範例：刻意設計得較弱的入職引導代理程式

`onboarding-agent/` 是一個小型託管代理程式，供虛構公司 (Contoso)使用。它有三個
唯讀工具 (：尋找同事、尋找學習路徑、取得檢查清單)。它的基準表現較弱，
因此最佳化工具有可改進之處：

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

`main.py` 就是整個整合內容：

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

由於基準指示要求「不超過十個字」，代理程式無法列出檢查清單或
傳回可運作的程式碼，因此在每項工作上的完整度 `ground_truth` 都偏低。這正是最佳化工具要彌補的差距。

### 資料集

資料集是 **JSONL**: 檔案，每行包含一項工作及其唯一的 `name`、一個 `query`，以及可選的工作層級
`criteria` (（每項都是一個 `name` 加上具體、可測試的 `instruction`)）。你選擇的評估器會用於每項
工作；準則則會加入每項工作的檢查項目。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習期間，請將資料集限制在 3 至 10 項工作。請加入邊界案例， (例如未知主題、超出範圍的
要求)，因為弱指示往往會在這些情況下失效。

---

## 3. 動手操作

請在 `lesson-9-agent-optimizer`中執行所有操作。使用 <strong>全新且唯一的代理程式名稱</strong>. Foundry 代理程式
在專案內的名稱必須唯一，因此重複使用名稱會建立該代理程式的新版本。

### 步驟 1. 建立 azd 專案並部署基準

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

*觀察結果：基準會以簡短答案作答，且不超過十個字.*

> 如果 `init` 顯示你尚未登入，或嘗試從 GitHub 複製範本，請在
> Git 存放庫 (（即你複製的本課程存放庫）中執行它) 並重試；使用 `--debug` 時，我們成功執行了命令，
> 而直接呼叫則未能成功。這是我們環境中的登入不穩定問題，並非文件記載的行為。

### 步驟 2. 執行最佳化工具

最簡單的形式是直接傳入資料集和評估器。 `builtin.task_adherence` 負責判斷
代理程式是否完成要求； `builtin.response_completeness` 則會
將每個答案與該列的 `ground_truth`進行比較，藉此找出基準答案過於簡短的問題。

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
| `--eval-model` | 負責為答案 <strong>評分</strong> 的模型。 |
| `--optimize-model` | 負責撰寫 <strong>候選項目</strong> 的模型 (`gpt-5.1` 在本課程中)為必要項目。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選項目數量。Learn：2 個約需 5 至 10 分鐘；預設值為 5。 |
| `--target-model` | 要作為服務模型搜尋範圍的其他部署。請與 `--goal reduce_cost`搭配使用。若模型與代理程式目前使用的模型相同，則會予以排除。 |
| `--no-wait` | 提交作業並傳回作業 ID，而不等待作業完成。 |

> `azd` 1.40.2 搭配 `azure.ai.agents` 1.3.1 **會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到它，請建立評估並使用 `azd ai eval init` (請參閱
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ，然後傳入 `--eval <name>`，或使用 `--config` 搭配最佳化要求檔案。

### 步驟 3. 監看執行狀態

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

使用 8 項工作和 2 個候選項目，執行約需 8 至 16 分鐘。如果搜尋在完成驗證前停滯，候選項目可能會顯示 `-`
；即使如此，執行仍會成功。

### 步驟 4. 檢視候選項目

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5. 套用勝出項目、檢視差異並重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選項目寫入 `.agent_configs/<candidate-id>/` 並 `azd deploy` 部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會直接透過 API 建立版本，不會修改你的檔案。Learn 建議先
，再 `apply` 使用 `deploy` ，適用於任何超出快速
測試範圍的情況，因為這樣變更便可供檢視並納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6. 比較基準與最佳化結果

再次呼叫相同問題，並與步驟 1 的結果比較。

### 步驟 7. 管理執行作業

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 只適用於已排入佇列或正在進行的作業。 `download` 會擷取候選項目所
宣告的檔案 (（例如追蹤分析報告）)；請從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

驗證期間的實際執行結果 (8 項工作、2 個評估器、 `--max-candidates 2`約 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

如何閱讀結果：

- 分數是介乎 0.0 至 1.0 的綜合分數。Learn 將低於 0.03 的提升視為雜訊。這次提升
  (+0.28) 幅度很大，但只涉及 **8 項任務**, 因此應視為一個訊號，而非證明。
- <strong>每項任務的成本</strong> 亦很重要。得勝方案每項任務的成本約為基準的 2.7 倍。
- **部署前請檢查差異.** 得勝方案的指示由一行增至約 66
  ，並引用從資料集取出的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  在發佈前，請在最佳化器從未見過的任務上重新測試已套用的代理程式 (一個保留檔案，或 Lesson 3 的
  評估) 然後才發佈。
- 如果所有候選方案的分數都低於基準，請勿部署。這也是有效的結果。
- 當基準的分數已是 1.0 時，工作會提早停止 (「所有候選方案都已取得
  滿分」)。兩次驗證都顯示了這一點：基準已符合評判器的要求
  ，因此最佳化器沒有可改進之處；請改用較難的資料集，或略過最佳化。

驗證所得的實用心得：

- `builtin.task_adherence` 單獨使用時，便令簡潔的基準取得 1.0 分，因為代理程式確實遵循了自己的
  指示。加入 `builtin.response_completeness` 再加上 `ground_truth` 每一列一項，才
  揭示了弱點。請選用能衡量你想改善之事的評估器。
- 在下載的逐項任務結果中，評判器的理由沒有引用任務層級的
  `criteria`，因此不要單靠這些理由；請使用 `ground_truth` 及評估器。
- 其中一次執行的純工具候選方案得分低於基準。候選方案可能更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、一個 `baseline_opt_<job>` 備份資料夾，並在服務下設定
  `OPTIMIZATION_CANDIDATE_ID` 於服務 `env` 之下 `azure.yaml`，這就是
  `load_config()` 選出最佳候選方案的方式 `azd deploy <service-name>`.
- CLI 會改寫 `metadata.yaml` ，並使用 `tool_file` (單數形式的鍵).
- `azd ai agent init` 將你專案的端點寫入 `azure.yaml`；請勿將該檔案納入原始碼控制。

---

## 清理

最佳化器執行會在你的專案中留下資源。完成後請將其刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是 `services:` 之下的鍵，位於 `azure.yaml`,
中；這可能與已部署代理程式的 `name:`不同。azd 會拒絕並非同時也是
服務名稱的代理程式名稱。請保留 `--force` ，直到代理程式已被呼叫為止：若沒有它，服務會因工作階段阻止刪除而回覆
HTTP 409。

建立的不只有代理程式。每項工作亦會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, ，以及一個 `eval-data-<timestamp>`
供每次評估執行使用的資料集。在本課程的驗證中，三項工作留下了 3 個評估和
43 個資料集 (40 次評估執行)。評估指令來自 `azure.ai.evaluations`
擴充功能，而資料集指令則來自另一個 `azure.ai.dataset` 擴充功能。兩者均為
**Beta**, ，而該 `microsoft.foundry` 套件兩者皆不包含。請先安裝，再刪除
azd 專案資料夾中留下的資源：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行記錄，但不會移除其資料集，因此兩者都要刪除。 `eval-data-`
前綴亦會用於其他 `azd ai eval` 工作流程留下的資料集，例如
[Lesson 13](../lesson-13-agent-cicd/README.md)；因此，按前綴刪除前，請開啟資料集並檢查其資料列和建立
時間。1.3.1 沒有 `optimize delete` 指令，因此工作會保留在
`optimize list` 歷程記錄中。

---

## 疑難排解

| 症狀 | 可能原因 | 解決方法 |
| --- | --- | --- |
| `optimize` 傳回 HTTP 400 | 訂用帳戶未獲准使用預覽版 | 請向你的 Microsoft 聯絡人申請存取權 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理程式 `eval.yaml` 或一個 `--config` 頂層含有 `agent` 鍵的檔案 | 使用旗標、 `--eval`或目前版本的最佳化要求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 請同時傳入兩者。 |
| `optimization_model ... required` | 沒有 `--optimize-model` | 請傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，並避免放入 `.agentignore`. |
| 工作停滯 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 然後重試。 |
| HTTP 429 | 共用模型配額 | 請稍候再試；減少資料列和候選方案的數量。 |

---

## 來源

- [甚麼是代理程式最佳化器？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [讓你的代理程式做好最佳化準備](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [最佳化代理程式指示、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理程式最佳化器的成本和 Token 用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：最佳化代管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 下一步

- 返回 [Lesson 3：代理程式評估](../lesson-3-agent-evals/README.md) 以建立更強大的評估器。
- 繼續前往 [Lesson 12：生產環境監控](../lesson-12-production-monitoring/README.md) 以監察生產環境中的最佳化代理程式。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->